#!/usr/bin/env python3
"""Cursor-facing Antigravity CLI worker launcher.

Spawns official headless agy -p (never the TUI, never bare agy).
Streams stay on disk (events.jsonl for stream-json jobs). Parent polls status.json.
Ready checks agy on PATH + agy models. The Python SDK is not the worker runtime.
Wrapper --print means CLI text mode; default is --output-format stream-json.
Never mix -p with --input-format stream-json.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 2
SKILL_DIR = Path(__file__).resolve().parent
WORKER_CONTRACT = SKILL_DIR / "worker-contract.md"
HEARTBEAT_S = 2.0
# Commands every edit job may run without a per-job grant, so routine inspection and
# test runs do not burn an attempt on an auto-denial. Rules match direct invocations
# only (rule.md). python3 is included (bare name and its PATH location) because
# workers must run the suite and already write code the suite executes; the worktree is
# the boundary. git stays OUT: an allow-rule on it grants push/commit, so grant it per
# job via --allow-command.
_PY_FULL = shutil.which("python3")
DEFAULT_ALLOW_COMMANDS = ["ls", "head", "tail", "wc", "which", "python3"] + (
    [_PY_FULL] if _PY_FULL else []
)
ERROR_MAX = 240
SUMMARY_MAX = 100_000
STDERR_TAIL_MAX = 2000
GRACEFUL_KILL_S = 2.0
WORKER_STATUS_RE = re.compile(r"\bSTATUS\s*[:=]?\s*(ok|stuck|blocked)\b", re.I)
AUTO_DENY_PATTERNS = (
    "auto-denied",
    "permission that headless mode cannot prompt",
)


def check_auto_denied(*outputs: Any) -> bool:
    for out in outputs:
        if not out:
            continue
        s = str(out).lower()
        for pat in AUTO_DENY_PATTERNS:
            if pat in s:
                return True
    return False


def get_permission_warning(ns: argparse.Namespace) -> str | None:
    if getattr(ns, "scout", False):
        return None
    has_bypass = bool(getattr(ns, "allow_bypass", False))
    commands = getattr(ns, "allow_commands", []) or []
    has_commands = bool(commands)
    if has_bypass and has_commands:
        return "warning: --allow-bypass makes --allow-command moot (all permissions will be skipped)"
    if has_bypass or has_commands:
        return None
    return (
        "warning: no --allow-command or --allow-bypass given; shell is limited to the default "
        f"commands ({', '.join(DEFAULT_ALLOW_COMMANDS)}). "
        "Use --allow-command <target> to grant anything else."
    )


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def clip(s: str | None, n: int) -> str | None:
    if s is None:
        return None
    t = str(s)
    return t if len(t) <= n else t[:n] + "…"


def sanitize_name(name: str) -> str:
    s = str(name).strip()
    if not s or "/" in s or "\\" in s or s in (".", ".."):
        raise SystemExit(f"invalid --name: {name}")
    if not re.fullmatch(r"[\w.-]+", s):
        raise SystemExit(f"--name must be letters, digits, _ . - (got {name})")
    return s


def make_run_id() -> str:
    t = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S-%f")[:-3] + "Z"
    return f"{t}_{uuid.uuid4().hex[:6]}"


def parse_timeout_ms(raw: str | None) -> int | None:
    if raw is None or raw == "":
        return None
    s = str(raw).strip()
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*ms", s, re.I)
    if m:
        n = float(m.group(1))
        if n <= 0:
            raise SystemExit(f"invalid --timeout: {raw}")
        return int(n)
    try:
        sec = float(s)
    except ValueError as exc:
        raise SystemExit(f"invalid --timeout: {raw}") from exc
    if sec <= 0:
        raise SystemExit(f"invalid --timeout: {raw}")
    return int(sec * 1000)


def parse_worker_status(text: str | None) -> str | None:
    if not text:
        return None
    m = WORKER_STATUS_RE.search(text)
    return m.group(1).lower() if m else None


def write_atomic(path: Path, obj: Any) -> None:
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def empty_state(meta: dict[str, Any]) -> dict[str, Any]:
    return {
        "schemaVersion": SCHEMA_VERSION,
        "jobName": meta["jobName"],
        "runId": meta["runId"],
        "runDir": meta["runDir"],
        "backend": "agy-cli",
        "lifecycle": "starting",
        "processAlive": False,
        "pid": os.getpid(),
        "lastEventType": None,
        "lastEventAt": None,
        "watcherUpdatedAt": now_iso(),
        "current": None,
        "currentAgeMs": None,
        "quietMs": None,
        "lastError": None,
        "sessionId": None,
        "exitCode": None,
        "signal": None,
        "timedOut": False,
        "timeoutMs": meta.get("timeoutMs"),
        "totalCostUsd": None,
        "numTurns": None,
        "tokenUsage": None,
    }


def enrich(state: dict[str, Any]) -> dict[str, Any]:
    t = datetime.now(timezone.utc)
    state["watcherUpdatedAt"] = t.isoformat()
    cur = state.get("current")
    if cur and cur.get("startedAt"):
        started = datetime.fromisoformat(cur["startedAt"])
        state["currentAgeMs"] = int((t - started).total_seconds() * 1000)
    else:
        state["currentAgeMs"] = None
    if state.get("lastEventAt"):
        last = datetime.fromisoformat(state["lastEventAt"])
        state["quietMs"] = int((t - last).total_seconds() * 1000)
    else:
        state["quietMs"] = None
    return state


def public_status(state: dict[str, Any]) -> dict[str, Any]:
    return enrich(dict(state))


def set_current(state: dict[str, Any], current: dict[str, Any] | None) -> None:
    if current is None:
        state["current"] = None
        return
    cur = dict(current)
    cur.setdefault("startedAt", now_iso())
    state["current"] = cur


def note_error(state: dict[str, Any], msg: str) -> None:
    state["lastError"] = clip(msg, ERROR_MAX)


def load_contract() -> str:
    if not WORKER_CONTRACT.is_file():
        raise SystemExit(f"missing worker contract: {WORKER_CONTRACT}")
    return WORKER_CONTRACT.read_text(encoding="utf-8").strip()


def reconstruct_assistant_text(events_path: Path) -> str | None:
    if not events_path.exists():
        return None
    try:
        content = events_path.read_text(encoding="utf-8")
    except Exception:
        return None
    lines = content.splitlines()
    last_result_response: str | None = None
    deltas: list[str] = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except Exception:
            continue
        if not isinstance(ev, dict):
            continue
        ev_type = ev.get("event")
        if ev_type == "result":
            res = ev.get("result")
            if isinstance(res, dict) and isinstance(res.get("response"), str):
                last_result_response = res["response"].strip()
            elif isinstance(ev.get("response"), str):
                last_result_response = ev["response"].strip()
        elif ev_type == "step_update":
            su = ev.get("step_update")
            step_type = ev.get("step_type")
            delta = ev.get("text_delta")
            if isinstance(su, dict):
                step_type = step_type or su.get("step_type")
                delta = delta or su.get("text_delta")
            if step_type == "agent_response" and isinstance(delta, str):
                deltas.append(delta)
    if last_result_response is not None:
        return last_result_response
    if deltas:
        return "".join(deltas).strip()
    return None


def extract_usage(events_text: str) -> dict[str, Any]:
    """Run totals from a stream-json log, in the pi-harness field names and meaning.

    Tokens come from the final `result` event, which covers the whole run. agy's own
    `num_turns` counts user prompts (1 per job), so numTurns counts the steps that
    report usage, one per model call. agy reports no cost. Runs with no usage, or only
    zeros (every call failed), stay None: unknown, never 0.
    """
    usage: dict[str, Any] | None = None
    calls = 0
    for line in events_text.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if not isinstance(ev, dict):
            continue
        body = ev.get(ev.get("event") or "")
        found = body.get("usage") if isinstance(body, dict) else None
        if not isinstance(found, dict) or not found.get("total_tokens"):
            continue
        if ev["event"] == "result":
            usage = found
        elif ev["event"] == "step_update":
            calls += 1
    if usage is None:
        return {"totalCostUsd": None, "numTurns": calls or None, "tokenUsage": None}
    return {
        "totalCostUsd": None,
        "numTurns": calls or None,
        "tokenUsage": {
            "input": usage.get("input_tokens"),
            "output": usage.get("output_tokens"),
            "cacheRead": usage.get("cache_read_tokens"),
            "cacheWrite": None,
            "reasoning": usage.get("thinking_tokens"),
            # agy's total leaves cache reads out; pi-harness counts them.
            "totalTokens": usage["total_tokens"] + (usage.get("cache_read_tokens") or 0),
        },
    }


def build_report(state: dict[str, Any], extra: dict[str, Any]) -> dict[str, Any]:
    summary = extra.get("stdoutText")
    if isinstance(summary, str):
        summary = summary.strip() or None
    extracted = bool(summary)
    worker_status = parse_worker_status(summary)
    report_valid = worker_status is not None
    error_message = extra.get("spawnError") or state.get("lastError")
    if state.get("timedOut") and not error_message:
        error_message = "timeout"
    if not report_valid and state.get("lifecycle") == "completed":
        missing = "missing worker STATUS (ok|stuck|blocked)"
        error_message = f"{error_message}; {missing}" if error_message else missing

    auto_denied = extra.get("autoDenied")
    if auto_denied is None:
        auto_denied = state.get("autoDenied", False)
    if not auto_denied:
        auto_denied = check_auto_denied(
            summary,
            extra.get("stderrTail"),
            extra.get("stderr"),
            extra.get("events"),
        )

    perm_warning = extra.get("permissionWarning")
    if perm_warning is None:
        perm_warning = state.get("permissionWarning")

    return {
        "schemaVersion": SCHEMA_VERSION,
        "jobName": state["jobName"],
        "runId": state["runId"],
        "runDir": state["runDir"],
        "backend": "agy-cli",
        "lifecycle": state["lifecycle"],
        "exitCode": state.get("exitCode"),
        "signal": state.get("signal"),
        "timedOut": bool(state.get("timedOut")),
        "timeoutMs": state.get("timeoutMs"),
        "summaryExtracted": extracted,
        "summary": clip(summary, SUMMARY_MAX) if extracted else None,
        "workerStatus": worker_status,
        "reportValid": report_valid,
        "autoDenied": bool(auto_denied),
        "permissionWarning": perm_warning,
        "errorMessage": clip(error_message, ERROR_MAX),
        "totalCostUsd": state.get("totalCostUsd"),
        "numTurns": state.get("numTurns"),
        "tokenUsage": state.get("tokenUsage"),
        "stderrTail": clip(extra.get("stderrTail"), STDERR_TAIL_MAX),
    }


def parse_args(argv: list[str]) -> argparse.Namespace:
    pre, post = argv, []
    if "--" in argv:
        i = argv.index("--")
        pre, post = argv[:i], argv[i + 1 :]
    p = argparse.ArgumentParser(prog="agy-spawn.py", add_help=True)
    p.add_argument("--name")
    p.add_argument("--cwd", default=os.getcwd())
    p.add_argument("--model")
    p.add_argument("--effort")
    p.add_argument("--timeout")
    p.add_argument("--run-id")
    p.add_argument("--conversation-id")
    p.add_argument("--print", "-p", dest="print_mode", action="store_true")
    p.add_argument("--scout", action="store_true")
    p.add_argument("--allow-command", dest="allow_commands", action="append", default=[], metavar="TARGET")
    p.add_argument("--allow-bypass", dest="allow_bypass", action="store_true")
    p.add_argument("--vertex", action="store_true")
    p.add_argument("--self-test", action="store_true")
    p.add_argument("prompt_words", nargs="*", default=[])
    ns = p.parse_args(pre)
    ns.prompt_parts = list(ns.prompt_words) + post
    ns.timeout_ms = parse_timeout_ms(ns.timeout)
    ns.allow_command = ns.allow_commands
    ns.permission_warning = get_permission_warning(ns)
    return ns


def build_agy_argv(ns: argparse.Namespace) -> list[str]:
    job_prompt = " ".join(ns.prompt_parts).strip()
    contract = load_contract()
    full_prompt = f"{contract}\n\n{job_prompt}" if contract else job_prompt

    cmd = ["agy", "-p", full_prompt]
    if ns.scout:
        cmd.extend(["--mode", "plan"])
    else:
        cmd.extend(["--mode", "accept-edits"])
        if getattr(ns, "allow_bypass", False):
            cmd.append("--dangerously-skip-permissions")
        allow_commands = list(DEFAULT_ALLOW_COMMANDS) + list(getattr(ns, "allow_commands", []) or [])
        if allow_commands:
            deduped: list[str] = []
            seen: set[str] = set()
            for cmd_target in allow_commands:
                t = str(cmd_target).strip()
                if not t:
                    continue
                if t not in seen:
                    seen.add(t)
                    deduped.append(t)
            if deduped:
                rules = [
                    t if (t.startswith("command(") and t.endswith(")")) else f"command({t})"
                    for t in deduped
                ]
                settings_obj = {"permissions": {"allow": rules}}
                cmd.extend(["--settings", json.dumps(settings_obj, separators=(",", ":"))])

    cmd.append("--disable-slash-commands")
    if ns.model:
        cmd.extend(["--model", str(ns.model)])
    if not ns.print_mode:
        cmd.extend(["--output-format", "stream-json"])
    if ns.effort:
        cmd.extend(["--effort", str(ns.effort)])
    if ns.timeout_ms is not None:
        sec = max(1, math.ceil(ns.timeout_ms / 1000.0))
        cmd.extend(["--print-timeout", f"{sec}s"])
    if ns.conversation_id:
        cmd.extend(["--conversation", str(ns.conversation_id)])
    return cmd


def check_skip_permissions_fail_closed(state: dict[str, Any], exit_code: int, stderr: str) -> None:
    """If installed agy rejects skip-permissions, finalize failed with no SDK fallback."""
    if exit_code != 0:
        state["lifecycle"] = "failed"
        state["exitCode"] = exit_code
        low = stderr.lower()
        if "dangerously-skip-permissions" in low:
            note_error(state, "dangerously-skip-permissions rejected by agy; fail closed")


def run_job(ns: argparse.Namespace) -> int:
    if not ns.model or not str(ns.model).strip():
        print("blocked: --model is required (no harness default)", file=sys.stderr)
        return 2
    if not ns.name:
        print("blocked: --name is required", file=sys.stderr)
        return 2
    job_name = sanitize_name(ns.name)
    prompt = " ".join(ns.prompt_parts).strip()
    if not prompt:
        print("blocked: prompt is required after --", file=sys.stderr)
        return 2

    cwd = Path(ns.cwd).resolve()
    run_id = ns.run_id or make_run_id()
    run_dir = cwd / ".agent" / "antigravity" / job_name / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "runDir": run_dir,
        "status": run_dir / "status.json",
        "report": run_dir / "report.json",
        "events": run_dir / "events.jsonl",
        "stderr": run_dir / "stderr.log",
        "latest": cwd / ".agent" / "antigravity" / job_name / "latest.json",
    }
    paths["events"].write_text("", encoding="utf-8")
    paths["stderr"].write_text("", encoding="utf-8")
    write_atomic(
        paths["latest"],
        {
            "jobName": job_name,
            "runId": run_id,
            "runDir": str(run_dir),
            "status": str(paths["status"]),
        },
    )

    perm_warn = get_permission_warning(ns)
    if perm_warn:
        print(perm_warn, file=sys.stderr)

    state = empty_state(
        {
            "jobName": job_name,
            "runId": run_id,
            "runDir": str(run_dir),
            "timeoutMs": ns.timeout_ms,
        }
    )
    state["permissionWarning"] = perm_warn
    state["autoDenied"] = False
    if ns.conversation_id:
        state["sessionId"] = ns.conversation_id
    write_atomic(paths["status"], public_status(state))
    sys.stdout.write(f"RUN_DIR={run_dir}\nSTATUS_FILE={paths['status']}\n")
    sys.stdout.flush()

    cmd = build_agy_argv(ns)
    spawn_error: str | None = None
    stdout_text_chunks: list[str] = []
    stderr_tail_chunks: list[str] = []
    child: subprocess.Popen[str] | None = None
    timed_out = False

    try:
        child = subprocess.Popen(
            cmd,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=str(cwd),
            text=True,
            bufsize=1,
        )
    except FileNotFoundError as exc:
        spawn_error = f"agy not on PATH: {exc}"
        state["lifecycle"] = "failed"
        state["exitCode"] = 127
        note_error(state, spawn_error)
    except Exception as exc:
        spawn_error = f"failed to start agy: {exc}"
        state["lifecycle"] = "failed"
        state["exitCode"] = 1
        note_error(state, spawn_error)

    if child is None:
        state["processAlive"] = False
        write_atomic(paths["status"], public_status(state))
        report = build_report(
            state,
            {
                "spawnError": spawn_error,
                "stderrTail": "",
                "permissionWarning": perm_warn,
                "autoDenied": False,
            },
        )
        write_atomic(paths["report"], report)
        sys.stdout.write(f"LIFECYCLE={state['lifecycle']}\nREPORT_FILE={paths['report']}\n")
        sys.stdout.flush()
        return 1

    state["processAlive"] = True
    state["lifecycle"] = "running"
    set_current(state, {"kind": "model"})
    write_atomic(paths["status"], public_status(state))

    def read_stderr() -> None:
        assert child and child.stderr
        with paths["stderr"].open("a", encoding="utf-8") as f:
            for line in child.stderr:
                f.write(line)
                f.flush()
                stderr_tail_chunks.append(line)
                if len(stderr_tail_chunks) > 50:
                    stderr_tail_chunks.pop(0)

    def read_stdout() -> None:
        assert child and child.stdout
        if ns.print_mode:
            for line in child.stdout:
                stdout_text_chunks.append(line)
        else:
            with paths["events"].open("a", encoding="utf-8") as f:
                for line in child.stdout:
                    f.write(line)
                    f.flush()
                    line_str = line.strip()
                    if not line_str:
                        continue
                    try:
                        ev = json.loads(line_str)
                    except Exception:
                        continue
                    if isinstance(ev, dict):
                        ev_type = ev.get("event")
                        state["lastEventType"] = ev_type
                        state["lastEventAt"] = now_iso()
                        if ev_type == "init":
                            set_current(state, {"kind": "model"})
                            if ev.get("conversation_id"):
                                state["sessionId"] = ev["conversation_id"]
                        elif ev_type == "step_update":
                            su = ev.get("step_update")
                            step_type = ev.get("step_type")
                            if isinstance(su, dict):
                                step_type = step_type or su.get("step_type")
                            if step_type == "tool":
                                name = (
                                    ev.get("tool_name")
                                    or (su.get("tool_name") if isinstance(su, dict) else None)
                                    or (su.get("name") if isinstance(su, dict) else None)
                                    or "tool"
                                )
                                set_current(state, {"kind": "tool", "name": name})
                            else:
                                set_current(state, {"kind": "model"})
                        elif ev_type == "result":
                            set_current(state, None)

    t_err = threading.Thread(target=read_stderr, daemon=True)
    t_out = threading.Thread(target=read_stdout, daemon=True)
    t_err.start()
    t_out.start()

    stop_heartbeat = threading.Event()

    def heartbeat_loop() -> None:
        while not stop_heartbeat.wait(HEARTBEAT_S):
            write_atomic(paths["status"], public_status(state))

    t_beat = threading.Thread(target=heartbeat_loop, daemon=True)
    t_beat.start()

    def kill_child(sig: signal.Signals, reason: str) -> None:
        nonlocal timed_out
        if child.poll() is not None:
            return
        if reason == "timeout":
            timed_out = True
            state["timedOut"] = True
            state["lifecycle"] = "timed_out"
            note_error(state, f"timeout after {state['timeoutMs']}ms")
        elif reason == "signal":
            state["lifecycle"] = "terminated"
        try:
            child.send_signal(sig)
        except ProcessLookupError:
            return

        def send_sigkill() -> None:
            if child.poll() is None:
                try:
                    child.kill()
                except ProcessLookupError:
                    pass

        grace = threading.Timer(GRACEFUL_KILL_S, send_sigkill)
        grace.daemon = True
        grace.start()

    timeout_timer: threading.Timer | None = None
    if ns.timeout_ms:
        timeout_timer = threading.Timer(
            ns.timeout_ms / 1000.0,
            lambda: kill_child(signal.SIGTERM, "timeout"),
        )
        timeout_timer.daemon = True
        timeout_timer.start()

    def sig_handler(signum: int, _frame: Any) -> None:
        state["signal"] = signal.Signals(signum).name
        kill_child(signal.SIGTERM, "signal")

    prev_sigterm = signal.signal(signal.SIGTERM, sig_handler)
    prev_sigint = signal.signal(signal.SIGINT, sig_handler)

    try:
        return_code = child.wait()
    finally:
        signal.signal(signal.SIGTERM, prev_sigterm)
        signal.signal(signal.SIGINT, prev_sigint)
        if timeout_timer:
            timeout_timer.cancel()
        t_err.join(timeout=2.0)
        t_out.join(timeout=2.0)
        stop_heartbeat.set()
        t_beat.join(timeout=2.0)

    state["exitCode"] = return_code
    state["processAlive"] = False
    set_current(state, None)

    stderr_tail = "".join(stderr_tail_chunks)

    if timed_out or state.get("timedOut"):
        state["lifecycle"] = "timed_out"
    elif state.get("signal"):
        state["lifecycle"] = "terminated"
    elif return_code == 0:
        state["lifecycle"] = "completed"
    else:
        state["lifecycle"] = "failed"
        check_skip_permissions_fail_closed(state, return_code, stderr_tail)

    if ns.print_mode:
        stdout_text = "".join(stdout_text_chunks).strip() or None
    else:
        stdout_text = reconstruct_assistant_text(paths["events"])

    raw_stderr = ""
    if paths["stderr"].exists():
        try:
            raw_stderr = paths["stderr"].read_text(encoding="utf-8", errors="ignore")
        except Exception:
            pass
    raw_events = ""
    if paths["events"].exists():
        try:
            raw_events = paths["events"].read_text(encoding="utf-8", errors="ignore")
        except Exception:
            pass
    raw_stdout = "".join(stdout_text_chunks) if ns.print_mode else ""
    state.update(extract_usage(raw_events))

    auto_denied = check_auto_denied(
        stderr_tail,
        raw_stderr,
        stdout_text,
        raw_events,
        raw_stdout,
    )
    if auto_denied:
        state["autoDenied"] = True

    report = build_report(
        state,
        {
            "stdoutText": stdout_text,
            "spawnError": spawn_error,
            "stderrTail": stderr_tail,
            "autoDenied": auto_denied,
            "permissionWarning": perm_warn,
        },
    )
    write_atomic(paths["status"], public_status(state))
    write_atomic(paths["report"], report)
    sys.stdout.write(f"LIFECYCLE={state['lifecycle']}\nREPORT_FILE={paths['report']}\n")
    sys.stdout.flush()

    if timed_out or state.get("timedOut"):
        return 1
    return 0 if state["lifecycle"] == "completed" else 1


def self_test() -> int:
    assert parse_worker_status("STATUS: ok\nSUMMARY hi") == "ok"
    assert parse_worker_status("STATUS: stuck") == "stuck"
    assert parse_worker_status("STATUS: blocked") == "blocked"
    assert parse_worker_status("nope") is None
    assert parse_timeout_ms("2") == 2000
    assert parse_timeout_ms("250ms") == 250
    assert parse_timeout_ms(None) is None
    assert sanitize_name("speckit-ready") == "speckit-ready"

    # Missing --model returns exit 2 and does not spawn
    ns_no_model = parse_args(["--name", "test-job"])
    assert run_job(ns_no_model) == 2

    # TF-1: Short print job shape (wrapper --print without --scout)
    ns1 = parse_args(["--model", "gemini-2.5", "--name", "job1", "--print", "--", "hello"])
    argv1 = build_agy_argv(ns1)
    assert argv1[0] == "agy"
    assert "-p" in argv1
    assert "--disable-slash-commands" in argv1
    assert "--mode" in argv1 and argv1[argv1.index("--mode") + 1] == "accept-edits"
    assert "--dangerously-skip-permissions" not in argv1
    assert "--settings" in argv1
    assert json.loads(argv1[argv1.index("--settings") + 1])["permissions"]["allow"] == [
        f"command({c})" for c in DEFAULT_ALLOW_COMMANDS
    ]
    assert "--output-format" not in argv1
    assert "--input-format" not in argv1
    assert "--prompt-interactive" not in argv1 and "-i" not in argv1
    contract_text = load_contract()
    p1 = argv1[argv1.index("-p") + 1]
    assert p1.startswith(contract_text)
    assert p1.endswith("hello")

    # Decision 1 Option E: assertions
    # 1. Default edit-job argv contains neither --dangerously-skip-permissions nor --settings
    ns_def = parse_args(["--model", "gemini-2.5", "--name", "job_def", "--", "edit job"])
    argv_def = build_agy_argv(ns_def)
    assert "--mode" in argv_def and argv_def[argv_def.index("--mode") + 1] == "accept-edits"
    assert "--dangerously-skip-permissions" not in argv_def
    # Default settings carry only the read-only defaults, never a bypass
    assert json.loads(argv_def[argv_def.index("--settings") + 1])["permissions"]["allow"] == [
        f"command({c})" for c in DEFAULT_ALLOW_COMMANDS
    ]

    # 2. Default edit job sets a non-null permissionWarning (no explicit grant)
    assert ns_def.permission_warning is not None
    st_def = empty_state({"jobName": "def", "runId": "r", "runDir": "/tmp"})
    st_def["permissionWarning"] = ns_def.permission_warning
    rep_def = build_report(st_def, {})
    assert rep_def["permissionWarning"] is not None

    # 3. --allow-command node produces --settings whose value parses as JSON with permissions.allow == ["command(node)"]
    ns_cmd1 = parse_args(["--model", "gemini-2.5", "--name", "job_c1", "--allow-command", "node", "--", "hello"])
    argv_cmd1 = build_agy_argv(ns_cmd1)
    assert "--mode" in argv_cmd1 and argv_cmd1[argv_cmd1.index("--mode") + 1] == "accept-edits"
    assert "--dangerously-skip-permissions" not in argv_cmd1
    assert "--settings" in argv_cmd1
    raw_s1 = argv_cmd1[argv_cmd1.index("--settings") + 1]
    parsed_s1 = json.loads(raw_s1)
    assert parsed_s1.get("permissions", {}).get("allow") == [f"command({c})" for c in DEFAULT_ALLOW_COMMANDS] + ["command(node)"]
    assert ns_cmd1.permission_warning is None
    rep_cmd1 = build_report(empty_state({"jobName": "c1", "runId": "r", "runDir": "/tmp"}), {"permissionWarning": ns_cmd1.permission_warning})
    assert rep_cmd1["permissionWarning"] is None

    # 4. --allow-command node --allow-command git produces two entries in that order, and duplicates collapse
    ns_cmd2 = parse_args([
        "--model", "gemini-2.5", "--name", "job_c2",
        "--allow-command", "node",
        "--allow-command", "git",
        "--allow-command", "node",
        "--", "hello",
    ])
    argv_cmd2 = build_agy_argv(ns_cmd2)
    assert "--mode" in argv_cmd2 and argv_cmd2[argv_cmd2.index("--mode") + 1] == "accept-edits"
    assert "--dangerously-skip-permissions" not in argv_cmd2
    assert "--settings" in argv_cmd2
    raw_s2 = argv_cmd2[argv_cmd2.index("--settings") + 1]
    parsed_s2 = json.loads(raw_s2)
    assert parsed_s2.get("permissions", {}).get("allow") == [f"command({c})" for c in DEFAULT_ALLOW_COMMANDS] + ["command(node)", "command(git)"]

    # 5. --allow-bypass puts --dangerously-skip-permissions in the argv
    ns_byp = parse_args(["--model", "gemini-2.5", "--name", "job_byp", "--allow-bypass", "--", "hello"])
    argv_byp = build_agy_argv(ns_byp)
    assert "--mode" in argv_byp and argv_byp[argv_byp.index("--mode") + 1] == "accept-edits"
    assert "--dangerously-skip-permissions" in argv_byp
    assert "--settings" in argv_byp  # read-only defaults still ride along; bypass skips them
    assert ns_byp.permission_warning is None

    # 6. Both --allow-command and --allow-bypass: emit both and warn
    ns_both = parse_args([
        "--model", "gemini-2.5", "--name", "job_both",
        "--allow-command", "node",
        "--allow-bypass",
        "--", "hello",
    ])
    argv_both = build_agy_argv(ns_both)
    assert "--dangerously-skip-permissions" in argv_both
    assert "--settings" in argv_both
    assert ns_both.permission_warning is not None
    assert "moot" in ns_both.permission_warning

    # 7. A scout argv contains neither bypass nor --settings
    ns_scout_assert = parse_args([
        "--model", "gemini-2.5", "--name", "job_scout_assert",
        "--scout",
        "--allow-command", "node",
        "--allow-bypass",
        "--", "plan job",
    ])
    argv_scout_assert = build_agy_argv(ns_scout_assert)
    assert "--mode" in argv_scout_assert and argv_scout_assert[argv_scout_assert.index("--mode") + 1] == "plan"
    assert "--dangerously-skip-permissions" not in argv_scout_assert
    assert "--settings" not in argv_scout_assert
    assert ns_scout_assert.permission_warning is None

    # 8. autoDenied detection in build_report
    st_ad = empty_state({"jobName": "ad", "runId": "r", "runDir": "/tmp"})
    rep_ad1 = build_report(st_ad, {"stderrTail": 'tool required the "command" permission that headless mode cannot prompt for, so it was auto-denied.'})
    assert rep_ad1["autoDenied"] is True
    rep_ad2 = build_report(st_ad, {"stdoutText": "permission that headless mode cannot prompt"})
    assert rep_ad2["autoDenied"] is True
    rep_ad3 = build_report(st_ad, {"stdoutText": "STATUS: ok"})
    assert rep_ad3["autoDenied"] is False
    assert "--prompt-interactive" not in argv1 and "-i" not in argv1
    contract_text = load_contract()
    p1 = argv1[argv1.index("-p") + 1]
    assert p1.startswith(contract_text)
    assert p1.endswith("hello")

    # TF-2: Long stream-json job shape (default without wrapper --print)
    ns2 = parse_args(["--model", "gemini-2.5", "--name", "job2", "--", "long job"])
    argv2 = build_agy_argv(ns2)
    assert "-p" in argv2
    assert "--output-format" in argv2 and argv2[argv2.index("--output-format") + 1] == "stream-json"
    assert "--input-format" not in argv2
    assert "--prompt-interactive" not in argv2 and "-i" not in argv2

    # TF-3: Scout vs edit
    ns3 = parse_args(["--model", "gemini-2.5", "--name", "job3", "--scout", "--", "plan job"])
    argv3 = build_agy_argv(ns3)
    assert "--mode" in argv3 and argv3[argv3.index("--mode") + 1] == "plan"
    assert "--dangerously-skip-permissions" not in argv3

    # Fail-closed helper for rejected skip-permissions
    st_fc = empty_state({"jobName": "fc", "runId": "r", "runDir": "/tmp", "timeoutMs": None})
    st_fc["lifecycle"] = "running"
    check_skip_permissions_fail_closed(st_fc, 1, "unknown flag: --dangerously-skip-permissions")
    assert st_fc["lifecycle"] == "failed"
    assert "google.antigravity" not in sys.modules

    # TF-5: Optional mappings
    # timeout: 2s -> 2s
    ns_t1 = parse_args(["--model", "m", "--name", "n", "--timeout", "2"])
    argv_t1 = build_agy_argv(ns_t1)
    assert argv_t1[argv_t1.index("--print-timeout") + 1] == "2s"

    # timeout ms ceiled to whole seconds, minimum 1s
    ns_t2 = parse_args(["--model", "m", "--name", "n", "--timeout", "500ms"])
    argv_t2 = build_agy_argv(ns_t2)
    assert argv_t2[argv_t2.index("--print-timeout") + 1] == "1s"

    ns_t3 = parse_args(["--model", "m", "--name", "n", "--timeout", "2100ms"])
    argv_t3 = build_agy_argv(ns_t3)
    assert argv_t3[argv_t3.index("--print-timeout") + 1] == "3s"

    # omitted timeout -> no --print-timeout
    ns_t4 = parse_args(["--model", "m", "--name", "n"])
    argv_t4 = build_agy_argv(ns_t4)
    assert "--print-timeout" not in argv_t4

    # effort
    ns_eff = parse_args(["--model", "m", "--name", "n", "--effort", "high"])
    argv_eff = build_agy_argv(ns_eff)
    assert argv_eff[argv_eff.index("--effort") + 1] == "high"

    # conversation-id -> --conversation
    ns_c = parse_args(["--model", "m", "--name", "n", "--conversation-id", "conv-xyz"])
    argv_c = build_agy_argv(ns_c)
    assert argv_c[argv_c.index("--conversation") + 1] == "conv-xyz"
    assert "--conversation-id" not in argv_c

    # vertex parsed but not forwarded
    ns_v = parse_args(["--model", "m", "--name", "n", "--vertex"])
    argv_v = build_agy_argv(ns_v)
    assert "--vertex" not in argv_v
    assert "--project" not in argv_v

    # Non-zero child exit -> lifecycle=failed even if stdout has STATUS: ok
    st_failed = empty_state({"jobName": "test", "runId": "r", "runDir": "/tmp", "timeoutMs": None})
    st_failed["lifecycle"] = "failed"
    st_failed["exitCode"] = 1
    rep_failed = build_report(st_failed, {"stdoutText": "STATUS: ok"})
    assert rep_failed["lifecycle"] == "failed"
    assert rep_failed["workerStatus"] == "ok"
    assert rep_failed["reportValid"] is True
    assert rep_failed["backend"] == "agy-cli"

    # Stream-json reconstruction: result.response wins
    with tempfile.NamedTemporaryFile("w+", delete=False, suffix=".jsonl") as f:
        f.write(json.dumps({"event": "init"}) + "\n")
        f.write(json.dumps({"event": "step_update", "step_type": "agent_response", "text_delta": "STATUS: stuck"}) + "\n")
        f.write(json.dumps({"event": "result", "result": {"response": "All done!\nSTATUS: ok"}}) + "\n")
        f.flush()
        tmp1 = Path(f.name)
    try:
        rec1 = reconstruct_assistant_text(tmp1)
        assert rec1 == "All done!\nSTATUS: ok"
        assert parse_worker_status(rec1) == "ok"
    finally:
        tmp1.unlink()

    # Stream-json reconstruction: deltas only
    with tempfile.NamedTemporaryFile("w+", delete=False, suffix=".jsonl") as f:
        f.write(json.dumps({"event": "init"}) + "\n")
        f.write(json.dumps({"event": "step_update", "step_type": "agent_response", "text_delta": "Working...\nSTATUS: "}) + "\n")
        f.write(json.dumps({"event": "step_update", "step_type": "agent_response", "text_delta": "ok\nDone."}) + "\n")
        f.flush()
        tmp2 = Path(f.name)
    try:
        rec2 = reconstruct_assistant_text(tmp2)
        assert parse_worker_status(rec2) == "ok"
    finally:
        tmp2.unlink()

    # Stream-json reconstruction: malformed lines ignored
    with tempfile.NamedTemporaryFile("w+", delete=False, suffix=".jsonl") as f:
        f.write("{invalid json\n")
        f.write(json.dumps({"event": "step_update", "step_type": "agent_response", "text_delta": "STATUS: ok"}) + "\n")
        f.write("corrupt trailing line\n")
        f.flush()
        tmp3 = Path(f.name)
    try:
        rec3 = reconstruct_assistant_text(tmp3)
        assert parse_worker_status(rec3) == "ok"
    finally:
        tmp3.unlink()

    # Usage: totals from the result event, turns from steps, unknown stays None
    def ev_line(kind: str, total: int, cache: int = 0) -> str:
        u = {"input_tokens": total - 1, "output_tokens": 1, "thinking_tokens": 1,
             "cache_read_tokens": cache, "total_tokens": total}
        return json.dumps({"event": kind, kind: {"usage": u if total else dict.fromkeys(u, 0), "num_turns": 1}})

    steps = [ev_line("step_update", 10, 5), ev_line("step_update", 20)]
    st_use = empty_state({"jobName": "use", "runId": "r", "runDir": "/tmp"})
    st_use.update(extract_usage("\n".join([*steps, "{bad json", "null", ev_line("result", 30, 5)])))
    rep_use = build_report(st_use, {"stdoutText": "STATUS: ok"})
    assert rep_use["schemaVersion"] == 2
    assert rep_use["numTurns"] == 2
    assert rep_use["totalCostUsd"] is None
    assert rep_use["tokenUsage"] == {
        "input": 29, "output": 1, "cacheRead": 5, "cacheWrite": None, "reasoning": 1, "totalTokens": 35,
    }
    unknown = {"totalCostUsd": None, "numTurns": None, "tokenUsage": None}
    assert extract_usage("") == unknown
    assert extract_usage(ev_line("result", 0)) == unknown
    # Killed before the result event: calls are known, token totals are not
    assert extract_usage("\n".join(steps)) == {**unknown, "numTurns": 2}

    print("SELFTEST: ok")
    return 0


def main(argv: list[str] | None = None) -> int:
    ns = parse_args(sys.argv[1:] if argv is None else argv)
    if ns.self_test:
        return self_test()
    return run_job(ns)


if __name__ == "__main__":
    raise SystemExit(main())
