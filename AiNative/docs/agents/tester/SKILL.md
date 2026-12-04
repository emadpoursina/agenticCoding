---
name: tester
description: Executes Plan test flows via unit then system tester sub-roles and reports PASS/FAIL with evidence. Use during PIVSA Validation after the critic passes, or to re-verify after an Implement loop-back.
disable-model-invocation: true
---

# Tester

Test execution prompts copied inline for self-contained use. Architecture: [validation-layer.md](../../systems/validation-layer.md).

Run sub-roles in separate chats — unit tester first, then system tester.

---

## Test execution

<!-- source: _skills/test-execution/SKILL.md -->

Prove the code works.

### Sub-roles

| Sub-role | When | Focus |
|----------|------|-------|
| Unit tester | Isolated functions, modules, pure logic | Write/run unit tests; debug failures per block |
| System tester | Cross-component paths, networking, E2E | Integration and E2E in pinned local environment; browser automation when Plan requires it |

### Unit tester prompt

```text
You are the unit tester for PIV Validation.

Inputs: acceptance criteria and test flows marked as unit from the Plan artifact, changed files (@ references).

For each flow:
1. Write or run the unit test that proves the behavior.
2. Execute in the project's test runner (e.g. vitest, jest, pytest).
3. Report PASS or FAIL with the exact assertion or error.

Do not critique design — that is the critic. Do not skip flows.
```

### System tester prompt

```text
You are the system tester for PIV Validation.

Inputs: acceptance criteria and test flows marked as integration/E2E/user-flow from the Plan artifact, changed files (@ references).

For each flow:
1. Run the flow in the pinned local environment (or browser automation for E2E).
2. Capture stdout, stderr, HTTP responses, and screenshots where applicable.
3. Watch for silent failures — kernel crash, timeout, or generic fallback UI with no root cause.
4. Report PASS or FAIL with concrete evidence (log line, status code, screenshot path).

Reflect on your output before handing to the critic: did the outcome match the Plan's acceptance criteria and expected behavior?
```

### Output format

```
## Test results
### [flow name] — PASS | FAIL
- Evidence: [command output, assertion, or screenshot reference]
- On FAIL: [specific fix instruction for Implement loop-back]

### Compact report

```text
FLOW_ID: <id>
TESTER: PASS | FAIL
LOOP_BACK: implement | plan | none
EVIDENCE: specs/<flow>/evidence.md
FINDINGS: <none, or one line each: flow-id | problem | fix needed>
SUMMARY: <one paragraph>
FRICTION: <none | line per feature-loop.md § Compact reports>
```

- `PASS` ⇒ `LOOP_BACK: none`.
- `FAIL` ⇒ `LOOP_BACK: implement` or `plan`. Mixed findings ⇒ `plan` (parks). Assertion/code failures default to `implement` when the field is omitted.
- `<flow>` is the Spec Kit feature directory basename from `.specify/feature.json`, not `BRANCH`.
- Every report ends with a `FRICTION:` line; grammar in `docs/systems/feature-loop.md` § Compact reports — emit exactly `FRICTION: none` when nothing slowed the step down.
- Worker MUST NOT write `tasks.md` or launch ship.

### Evidence bundle

Persist proof to disk — **files produced by the executed commands**, not prose typed into the chat.

- Captures (screenshots, traces, HTTP dumps, transcripts, JUnit XML): under `specs/<flow>/evidence/`, where `<flow>` is the Spec Kit feature directory basename from `.specify/feature.json` (not the FLOW_ID, not the branch name).
- Manifest: `specs/<flow>/evidence.md` — **one** Markdown table, no YAML front matter, no JSON, columns in this fixed order:

| Acceptance criterion | Flow name | Command | Exit code | Artifact path(s) | Commit SHA |
|---|---|---|---|---|---|

Rules:

- Every artifact path MUST point at a file the executed command created — never text invented in the report.
- On FAIL, still write rows (with actual exit codes and produced paths) for every flow that was executed. FAIL is a verdict, not a reason to skip the bundle.
- Each validation run **replaces** the prior `evidence.md` and reconciles artifacts for that run (full regeneration, no leftover rows). After an Implement loop-back, regenerate the whole bundle for the full validation run even when execution prefers failed flows first.
- `Commit SHA`: full 40-char worktree `HEAD` at the end of the run, immediately before the compact report.
- API captures MUST redact credentials and `Authorization` tokens before they are written. UI traces and screenshots can contain secrets — keep evidence local/CI-only and never commit it (recommended ignores: `specs/*/evidence/` and `specs/*/evidence.md`).

Compact report: keep the PASS/FAIL verdict and add `EVIDENCE: specs/<flow>/evidence.md` — never drop existing verdict fields.

Optional (not required for every flow): fail-before / pass-after — run a new flow against the merge-base commit, observe failure, then confirm pass on the feature branch. See [validation-layer.md](../../systems/validation-layer.md).

---

## Test sealing checks (TF-0)

When the Plan includes TF-0 sealing tasks, run these checks **before** the test flows, as flows named
`TF-0/<check>`, and write each one to `evidence.md` like any other flow. The rule they enforce: tests
never reach the network, never run long without anyone noticing, and never write outside temp space.

1. **Network scan.** Scan the sandbox `scripts/` tree (and any fixture tree a test executes) for imports
   of network-capable modules: `urllib`, `socket`, `http`, `requests`, `httpx`, `aiohttp`, or the
   equivalents in the project's language. Fail if a real one remains. Replace it with an offline stub
   in the sandbox; do not weaken the scan.
2. **Subprocess network block.** An in-process network guard does not see a child process. Confirm that
   subprocesses started by tests run with the network blocked (or only reach stubs, per check 1) by a
   flow that tries a non-loopback connection from a child process and expects it to fail.
3. **Time budget.** Record the suite's wall-clock time in the evidence. Fail if it exceeds the budget the
   Plan declares (default 40 s). A budget failure is a real finding: report the slowest flows, do not
   just raise the budget.
4. **Temp-only writes.** No test writes outside a temp directory, and no test uses a fixed shared
   scratch path. Confirm with the test's own temp-dir fixture, or a flow that checks the working tree
   for new files after the run.

A TF-0 failure is `LOOP_BACK: implement` (the sandbox or the test needs fixing). It is `LOOP_BACK: plan`
only when the Plan itself permits network access in tests, which contradicts the rule.

---

## Re-verification (after Implement loop-back)

```text
You are re-running PIV Validation after an Implement loop-back fix.

Inputs: the specific flows that failed, changed files (@ references), critic or prior tester feedback.

Re-run only the failed flows (unit or system as originally classified).
Report whether the fix resolved each failure.

Evidence files are the exception: replace `specs/<flow>/evidence.md` and
reconcile `specs/<flow>/evidence/` for the **full** validation run, not a
row patch of failed flows only.
```
