---
name: speckit-orchestrate
description: >-
  Runs ready, routes the task (feature, change, or job), then runs that path
  when the user invokes /speckit-orchestrate or asks to “run the full speckit
  flow”.
disable-model-invocation: true
---

# Spec Kit orchestrator

This skill owns the control flow: ready, route, then one of three paths. It is
standalone and must not assume any project-specific workflow beyond the
project's Spec Kit skills and the global skills it names.

```text
ready → route-work ─┬─ feature → specify … converge → critic → tester → ship* → pr-review → UAT → merge → adjust
                    ├─ change  → change → tester → ship* → pr-review → UAT → merge → adjust
                    └─ job     → named skill → ship* (no pr-review, no UAT) → human merge
```

Graph string: `ready → route → specify → clarify → plan → tasks → [analyze] → implement ↔ converge → critic → tester → ship → pr-review → uat → adjust`

\* `ship` is automatic once validation passes; `keep-local` (alias `no-ship`) opts out. Merge is a
parent step taken after the operator's UAT pass on the open PR (feature and change paths).
The job path skips pr-review and UAT only, not merge: the human merges the job PR, and the
parent then verifies `MERGED`, syncs the base, removes the worktree and branches, and only then
completes.

Only **feature** uses the heavy Spec Kit machinery. **change** and **job** are
thin.

## Keywords

Treat these as command keywords when they appear in the user's `/speckit-orchestrate`
arguments or in a later reply during specify or clarify. Match case-insensitively.

- **skip** — A lone word `skip` counts; so do `skip questions` and
  `skip specify`. The user does not want to answer specify/clarify questions.
  Do not present the clarification question loop. Tell the specify and clarify
  workers not to ask; they document assumptions or pick recommended options and
  write those into the spec. After clarify, show the worker's **choice report**
  (what was chosen and why), then continue to plan. Do not treat `skip` as
  permission to skip plan, tasks, implement, or converge. `skip` has no effect
  on ship: ship is automatic after validation passes (see **Ship / UAT**).
- **keep-local** — A lone word `keep-local` (alias `no-ship`) opts this run out
  of shipping. After validation passes the parent leaves the work uncommitted
  in `WORKTREE`, emits `SHIP: declined`, and skips automatic pr-review and UAT.
  It is the only way to suppress the automatic ship; the default is to ship.
  Committing the work locally afterward is the operator's job.
- **path: feature|change|job** — the user chose the path. Pass it to route-work
  as `REQUESTED_PATH`; route-work must honor it.
- **skill: <name>** — the skill a job must use. Pass it to route-work as
  `REQUESTED_SKILL`.
- **phase: <plan-path>#<N>** — this run is Phase N of a phased PRD (e.g.
  `phase: PRD.phases.md#2`; see
  [feature-loop.md § Phased PRD](../../systems/feature-loop.md#phased-prd)).
  Keep `PHASE_REF=<plan-path>#<N>` (`none` when absent) and pass it to ready
  and specify. A phase run is always `feature`: pass `REQUESTED_PATH=feature`
  to route-work. If the user also named a different path, stop and ask.
- **worker: <pi-model>** — per-profile override for the Worker profile only
  (`implement`, `converge`, `change`, `job`). Accepts `provider/model`,
  `provider/model:thinking`, or full Pi flags (`--provider <p> --model <m>
  [--thinking <t>]`). Example: `worker: my-provider/my-exec-model`.
  Validated by launching Pi; never applied to Reasoning or Validation
  stages.
- **reasoning: <task-slug>** — per-profile override for the Reasoning profile
  only (`ready`, `route`, `specify`, `clarify`, `plan`, `tasks`, `analyze`;
  plan-reviewer when used = Reasoning, same model as plan). Must be a slug
  from the runtime's allowed Task model list. Example:
  `reasoning: my-reviewer-slug`. Never applied to Worker or Validation
  stages.
- **validation: <task-slug>** — per-profile override for the Validation profile
  only (`critic`, `tester`, `pr-reviewer`, `adjust`). Must be a slug from the runtime's allowed Task
  model list. Example: `validation: my-validator-slug`. Never applied to
  Worker or Reasoning stages.

## Parent vs worker (hard)

While this skill is running it outranks `pi-handoff`, `plan-orchestrator`, and
changelog/version bootstrap. Do not leave this pipeline to spawn Pi except for
worker stages (those stages are Pi-first). Do not run plan-orchestrator, or add
versioning the spec/tasks did not ask for. `pi-harness` has no default model —
worker stages MUST pass explicit `--provider` / `--model` / `--thinking`
resolved per run from **Model resolution** below (never a skill-pinned value).

The parent is a dispatcher. It MUST NOT execute ready, route, specify, clarify,
plan, tasks, analyze, implement, converge, change, critic, tester, pr-reviewer, adjust,
or a job skill itself: not by following those skills in this session, not by
writing their artifacts, not by running `ready-check.sh`, not by editing code
in-place because context is already loaded.

Never omit `model`. Never pass `inherit` on Task launches. Ban
`inherit` for every reasoning- or validation-stage Task in this pipeline.

For reasoning stages the parent MUST launch a foreground `generalPurpose` Task
(`run_in_background: false`) with the **resolved** reasoning model from
**Model resolution** below (user override else runtime default — never a
skill-pinned slug, never `inherit`). Validation stages use the same host Task
launch with the **resolved** validation model, in a fresh session. For worker
stages the
parent MUST spawn the resolved worker backend (`pi-harness`,
`antigravity-harness`, `claude-harness`, or `cursor-harness`) with the resolved worker model flags; do not launch a
Task for those stages.

## flow_id

Before launching ready, mint an opaque `FLOW_ID` of the form
`flow_<timestamp>_<short-rand>`. Inject `FLOW_ID` into every worker prompt
(ready and all later stages). Every compact report MUST include a `FLOW_ID:`
line; parse it. This is prompt-scaffold only — do not edit project speckit
skills to teach them `flow_id`.

## Skill path resolution (AiNative-first)

`<AINATIVE>` is the AiNative repo root. Canonical source is always
`<AINATIVE>/docs/agents/<name>/SKILL.md`. Resolve hosts as:

| Host | Path (same file) |
| --- | --- |
| AiNative canonical | `<AINATIVE>/docs/agents/<name>/SKILL.md` |
| Cursor host | `~/.cursor/skills/<name>/SKILL.md` → canonical (symlink) |
| OpenCode host | `~/.config/opencode/skill/<name>/SKILL.md` → canonical (symlink) |
| Claude Code host | `~/.claude/skills/<name>/SKILL.md` → canonical (symlink) |
| Hermes worker | `/opt/data/mnt/AiNative/docs/agents/<name>/SKILL.md` (read-only mount) |

AiNative-owned skills below are named by their canonical `<AINATIVE>` path;
never assume the host `~/.cursor/...` spelling inside a worker prompt — pass
the canonical path and let the runtime resolve its symlink/mount. Spec Kit
project prompts are different: they live in the target repo at
`REPO_ROOT/.pi/prompts/speckit.<step>.md` (canonical), with
`REPO_ROOT/.cursor/skills/speckit-<step>/SKILL.md` as legacy fallback only.
`pr-generate/template.md` is the one exception: Cursor-only
(`~/.cursor/skills/pr-generate/`), not an AiNative agent — see Ship / UAT.

## Model resolution (runtime-owned, no pinned values)

This skill pins no provider, model, or thinking flag. Concrete values are
resolved per run from the runtime, per
`docs/systems/agentic-system.md` §2 Model: the active harness's Model Selection Config owns provider
and model selection; card profiles name execution profiles, not providers. Do
not put provider names or credentials in cards or in this skill.

Profiles (stage kinds, not model IDs):

| Profile | Stages |
| --- | --- |
| Reasoning | `ready`, `route`, `specify`, `clarify`, `plan`, `tasks`, `analyze` (host Task: Cursor `generalPurpose` Task, OpenCode subagent equivalent, or Hermes worker session). plan-reviewer when used = Reasoning, same model as plan. |
| Worker | `implement`, `converge`, `change`, `job` (Pi via `pi-harness`, Antigravity via `antigravity-harness`, Claude via `claude-harness`, or Cursor SDK via `cursor-harness`) |
| Validation | `critic`, `tester`, `pr-reviewer`, `adjust` (host Task or equivalent, fresh session, validation model — distinct from plan/implement) |

Which profile fits which job is the authority of `docs/systems/agentic-system.md`
§2 Model; this skill only resolves concrete values per profile.

### Active harness

Resolve which editor/control-plane host is running **before** reading model
defaults:

1. `SPECKIT_HARNESS` (`cursor` | `opencode` | `claude` | `hermes`) when set.
2. Otherwise infer from the host (Cursor session → `cursor`; OpenCode →
   `opencode`; Claude Code → `claude`; Hermes parent → `hermes`).
3. If still unknown, use the `default` section of the harness-models file
   (editors) — do not invent a harness name.

### Harness models file (editor hosts)

Path: `$SPECKIT_HARNESS_MODELS` if set, else
`~/.config/ainative/harness-models.yaml`.

Sections: `default`, `cursor`, `opencode`, `claude`. Each section maps the
three profiles to `primary` (required) and optional `fallback`, each with
`executionMode` (`HOST`|`SDK`), `provider`, and `modelId`. Hermes does **not**
use this file (see runtime default below). Do not put concrete model IDs in
this skill — read them from the file or Hermes.

Resolution order for each profile, per run (each keyword/env affects only its own
profile — `worker:` never affects Reasoning or Validation stages, `reasoning:`
and `validation:` never affect Worker stages):

1. **Invocation keywords** — `worker: <pi-model>` sets the Worker profile
   only; `reasoning: <task-slug>` sets the Reasoning profile only;
   `validation: <task-slug>` sets the Validation profile only. Validate before
   use (Pi must launch; Task slug must be in the runtime's allowed list).
   Invalid value for that profile → STOP for that profile, say what was rejected
   and list what the runtime allows. Do not guess, do not cross-apply.
2. **Env override** — `SPECKIT_WORKER_MODEL` (Pi flags or `provider/model[:thinking]`,
   worker only), `SPECKIT_REASONING_MODEL` (Task slug, reasoning only),
   `SPECKIT_VALIDATION_MODEL` (Task slug, validation only). Same validation
   as keywords. Env beats file/Hermes defaults but loses to invocation keywords.
   Use env for one-off runs only — do not export these in shell rc; persist in
   the harness-models file (editors) or Hermes profiles instead.
3. **Harness Model Selection Config** — otherwise use the configured default
   **per profile** for the active harness:
   - **Hermes** (`SPECKIT_HARNESS=hermes` or Hermes parent): per-profile
     `config.yaml` model + card profile (`hermes kanban set-model`, `default`
     profile fallback). Keys live in Hermes (`$HERMES_DATA_ROOT/state` /
     `profiles/{reasoning,validation,worker}/config.yaml`); this skill never
     invents them — read what `hermes config get model.*` /
     `hermes profile list` reports. Skip the editor harness-models file.
   - **Editor hosts** (`cursor` / `opencode` / `claude`): read
     `harness-models.yaml` → section named by the active harness → that
     profile's `primary` (`modelId`, and for Worker also `provider` as the
     SDK backend). If the harness section or profile is missing, use the
     file's `default` section for that profile only. Optional `fallback` on
     the same profile follows the primary/fallback policy in
     `docs/systems/agentic-system.md` §2 Model.
   Pass `--thinking` / `--effort` only when that profile's resolved source
   specifies it; never invent it.
4. **Unresolved** — if a profile has no usable value from 1–3, STOP before
   launching that profile and ask the operator for that profile's value only. Never
   invent a nearby slug, never reuse another profile's model.

## Worker SDK (Pi, Antigravity, Claude, or Cursor)

Worker stages run in an external coding agent. The backend is the Worker
execution's `provider` (`SDK pi`, `SDK antigravity`, `SDK claude`, or `SDK cursor`) — not a separate
decision. Resolve **one** provider per run (do not require all to be
installed). For Cursor / OpenCode / Claude Code that provider value lives in:

1. `SPECKIT_WORKER` (`pi`, `antigravity`, `claude`, or `cursor`; aliases `agy`, `google-antigravity`, `claude-code`, `anthropic`, `cursor-sdk`, `cursor-agent`, `cursor-cli`).
2. `git config speckit.worker` in the target repo.
3. `harness-models.yaml` → active harness → `worker.primary.provider`, else
   `default.worker.primary.provider`.
4. Hard default `antigravity` only when the file is missing or has no worker
   provider.

Ready already reports `WORKER:` and `worker-runtime` as the echo of the
resolved provider. Honor that value for every later Worker-profile stage in
the same run.

- **pi** — follow `pi-harness`. Pass resolved `--provider` / `--model` /
  `--thinking`. `--cwd` is `WORKTREE` after ready.
- **antigravity** — follow `antigravity-harness` (`agy-spawn.py` wrapping official
  headless `agy -p`). Pass `--model` (required). Spawn only via `agy-spawn.py`;
  never exec `agy -p` directly, do not launch `agy` TUI, do not use npm `antigravity-sdk`.
  `--cwd` is `WORKTREE` after ready.
- **claude** — follow `claude-harness` (`claude-spawn.mjs` wrapping official
  headless `claude -p`). Pass `--model` (required). Spawn only via `claude-spawn.mjs`;
  never exec `claude -p` directly, do not launch `claude` TUI, do not import or require
  `@anthropic-ai/claude-agent-sdk` / `claude-agent-sdk`.
  `--cwd` is `WORKTREE` after ready.
- **cursor** — follow `cursor-harness` (`cursor-spawn.mjs` wrapping official
  `@cursor/sdk` local `Agent.create`). Pass `--model` (required). Spawn only via
  `cursor-spawn.mjs`; never import `@cursor/sdk` in the parent, do not launch the
  `agent` TUI, do not use `@cursor/agent-sdk` (bots-as-code).
  `--cwd` is `WORKTREE` after ready.

Do not swap backends mid-run because spawn failed. Same fallback rules as
the model: retry once only if the runtime defines a distinct fallback.

## Model access and fallback

The resolved value is always the first choice. Never invent nearby slugs.

**Worker stages** (`implement`, `converge`, `change`, `job`): spawn via the
resolved **Worker backend** (`pi-harness`, `antigravity-harness`, `claude-harness`, or `cursor-harness`). You stay in control; that agent is the worker. Give
it the same worker prompt this skill
would have given a Task (repo root, skill path, skip, report format,
`FLOW_ID`, `BRANCH` and `WORKTREE` when known); for any stage after ready, run
the worker with `--cwd` set to `WORKTREE`. Pass the resolved `--model` (and
Pi `--provider` / `--thinking` when the backend is Pi). Then continue from
the worker's compact report.

If the resolved worker launch cannot be used — binary missing, provider/auth
failure, spawn reject, or the launch fails because of the model — do not
improvise another backend or model. Retry once only if the runtime defines a
distinct fallback value for that profile. The fallback may use a different
executionMode: if it specifies HOST, run the stage as a host Task (or host
equivalent) with the fallback model, using the same worker prompt and report
contract. If the primary partially executed the
stage before becoming unavailable, do not blindly rerun through the fallback:
inspect artifacts and side effects first and retry only when safe; otherwise stop
and report execution status and remaining work. If there is no runtime fallback, or
that fallback also fails, STOP (this is not a stuck retry of the primary).
Wait for the user to fix it.

**Reasoning stages** (`ready`, `route`, `specify`, `clarify`, `plan`, `tasks`,
`analyze`): launch a Task with the resolved Reasoning-profile model. Check the session's allowed Task model list
before launch. If the resolved value is missing from the list, Task rejects it, or the
launch fails because of the model, do not invent another slug: launch once
more only if the runtime defines a distinct fallback model. If there is no
runtime fallback, or the fallback also cannot be used, STOP
immediately. Do not continue to the next stage and do not count this as a
stuck retry. Wait for the user to fix it.

**Validation stages** (`critic`, `tester`, `pr-reviewer`, `adjust`): launch a fresh foreground host
Task with the resolved validation model — never continue a plan or implement
session. Same rules as reasoning stages: check the allowed Task model list,
never invent a slug, retry only a runtime-defined distinct fallback, and STOP
(that profile, not a stuck retry) if both the resolved value and the fallback
fail. Wait for the user to fix it.

Then tell the user, in plain language:

- which stage stopped
- which model slug or Pi flags were required
- what failed (no access, could not open, rejected slug, or worker report)
- the available slugs, if known

Do **not**: run any stage in the parent; pass or omit `inherit` on Tasks;
switch to Auto, Composer, Fast, or any nearby slug; retry the same
exact-slug or same Pi flags after a model-access failure; or keep a
reasoning- or validation-stage pipeline going so the user never sees the problem. The
worker runtime for worker stages is the resolved backend (Pi via `pi-harness`, Antigravity
via `antigravity-harness`, Claude via `claude-harness`, or Cursor SDK via `cursor-harness`). Reasoning and validation stages
stay on the host Task mechanism (never worker harnesses, never in-parent).

The parent MAY only: mint `FLOW_ID`, check prerequisites, dispatch workers,
parse reports, honor the keywords, relay a worker's queued questions to the
user one at a time (relay only; do not score or write the answer into files),
show the clarify choice report, run the pre-push guards, execute the automatic
ship (commit, push, PR) once validation passes unless the operator passed
`keep-local`, park feature/change runs for UAT, merge after a UAT pass, keep a job run
open until the human merges its PR, enforce stuck policy, append `## Metrics`, dispatch adjust, ship adjust outputs, and write
the finish report. Ship and UAT are parent-only
operations; workers remain ship-dumb on every path. It MAY read
worker reports, `git diff --stat`, and `quickstart.md` for that report. It MUST NOT read the
stage skills (AiNative `<AINATIVE>/docs/agents/...` or project Spec Kit prompts
`REPO_ROOT/.pi/prompts/speckit.*.md`, legacy `REPO_ROOT/.cursor/skills/speckit-{specify,clarify,plan,tasks,analyze,implement,converge}/SKILL.md`)
in order to perform those stages.

## Prerequisites

Before launching a worker, verify (AiNative-first; hosts resolve via symlink/mount per **Skill path resolution** above):

- Canonical AiNative skills (source of truth):
  - `<AINATIVE>/docs/agents/speckit-ready/SKILL.md`
  - `<AINATIVE>/docs/agents/speckit-ready/scripts/ready-check.sh`
    (Hermes: `/opt/data/mnt/AiNative/docs/agents/speckit-ready/scripts/ready-check.sh`)
  - `<AINATIVE>/docs/agents/route-work/SKILL.md`
  - `<AINATIVE>/docs/agents/change/SKILL.md` (covers `STEP: change` and `STEP: tester`)
  - `<AINATIVE>/docs/agents/adjust/SKILL.md`
  - `<AINATIVE>/docs/agents/pi-harness/SKILL.md` (Pi worker backend)
  - `<AINATIVE>/docs/agents/antigravity-harness/SKILL.md` (Antigravity SDK worker backend; required when `WORKER: antigravity`)
  - `<AINATIVE>/docs/agents/claude-harness/SKILL.md` (Claude SDK worker backend; required when `WORKER: claude`)
  - `<AINATIVE>/docs/agents/cursor-harness/SKILL.md` (Cursor SDK worker backend; required when `WORKER: cursor`)
- The target repository contains `.specify/`
- `REPO_ROOT/.pi/prompts/speckit.specify.md` (Pi enrollment, canonical)
- the sibling project prompts needed for clarify, plan, tasks, analyze, implement, and
  converge (legacy fallback: `REPO_ROOT/.cursor/skills/speckit-*/SKILL.md`)

If a global skill/script is missing, or the repository is not a Spec Kit
project, stop and tell the user what is missing. Do not create the missing
project structure. Do not require a project-local `speckit-ready`.

## Pipeline

> Path resolution: AiNative skills resolve per **Skill path resolution**
> above (canonical `<AINATIVE>/docs/agents/<name>/SKILL.md`). Project Spec
> Kit prompts resolve to `REPO_ROOT/.pi/prompts/speckit.<step>.md`
> (canonical), with `REPO_ROOT/.cursor/skills/speckit-<step>/SKILL.md` as
> legacy fallback. Every bare `speckit-<step>` path below means the project
> Pi prompt first, Cursor legacy second — never an AiNative path (Spec Kit
> stages are not AiNative agents).

```mermaid
flowchart TD
  ready[ready] -->|READY blocked| haltReady[halt with FIXES]
  ready --> route[route-work]
  route -->|feature| specify[specify]
  route -->|change| change[change]
  route -->|job| job[named skill]

  specify --> clarify[clarify]
  clarify -->|questions relayed, answers encoded| plan[plan]
  clarify -->|skip: choice report shown| plan
  plan --> tasks[tasks]
  tasks --> analyze{analyze?}
  analyze -->|yes| analyzeRun[analyze]
  analyze -->|no| impl[implement]
  analyzeRun --> impl
  impl --> conv[converge]
  conv -->|tasks_appended| impl
  conv -->|converged| critic[critic]
  critic -->|PASS| tester[tester]
  critic -->|FAIL: LOOP_BACK implement| conv
  critic -->|FAIL: LOOP_BACK plan| haltCritic[park: plan misunderstanding]
  tester -->|PASS| featureShip[ship: commit, push, PR]
  tester -->|FAIL: LOOP_BACK implement| conv
  tester -->|FAIL: LOOP_BACK plan| haltTester[park: plan misunderstanding]
  featureShip -->|ok| featureReview[pr-reviewer]
  featureShip -->|keep-local / declined| featureDone[finish report]
  featureShip -->|blocked| featureShipHalt[halt: ship blocked]
  featureReview -->|APPROVE / zero Criticals| featureUat[UAT park]
  featureReview -->|REQUEST CHANGES: Criticals| conv
  featureReview -->|BLOCKED| haltReview[park: Phase 1.5 blocked]
  featureUat -->|pass| featureAdjust[merge + metrics + adjust] --> featureDone
  featureUat -->|fail: record findings, ROUND+1| conv

  change -->|SCOPE feature| haltScope[stop: needs feature path]
  change --> changeTester[tester]
  changeTester -->|FAIL| change
  changeTester -->|PASS| changeShip[ship: commit, push, PR]
  changeShip -->|ok| changeReview[pr-reviewer]
  changeShip -->|keep-local / declined| changeDone[finish report]
  changeShip -->|blocked| changeShipHalt[halt: ship blocked]
  changeReview -->|APPROVE / zero Criticals| changeUat[UAT park]
  changeReview -->|REQUEST CHANGES: Criticals| change
  changeReview -->|BLOCKED| haltChangeReview[park: Phase 1.5 blocked]
  changeUat -->|pass| changeAdjust[merge + metrics + adjust] --> changeDone
  changeUat -->|fail: record findings, ROUND+1| change

  job -->|questions| job
  job --> publish[ship: commit, push, PR]
  publish -->|ok| jobMerge[await human merge]
  jobMerge -->|MERGED: verify, sync base, remove worktree + branches| jobDone[job report]
  publish -->|keep-local / declined| jobDone
  publish -->|blocked| jobShipHalt[halt: ship blocked]
```

### Shared start

1. **Ready** — launch a `generalPurpose` worker with the resolved Reasoning-profile
   model. Tell it to follow the AiNative
   `<AINATIVE>/docs/agents/speckit-ready/SKILL.md` (not a project copy). Pass
   `REPO_ROOT`, `FLOW_ID`, `FEATURE_DESCRIPTION` (user args verbatim), and
   `PHASE_REF` (`none` when absent). For a phase run, ready blocks until the
   previous phase is merged into the base branch (`phase-order`).
   Ready runs against the original `REPO_ROOT` and never checks out the
   feature branch in the current worktree. Instead, it creates or reuses a
   dedicated git worktree for the feature branch (or reuses the current
   checkout when it is already on the feature branch). Nothing after ready
   runs unless the report says `READY: ok`. On `READY: blocked`, halt and
   show `CHECKS` + `FIXES`. If `READY: ok`, keep `BRANCH` **and** `WORKTREE`
   from the report; `WORKTREE` is the absolute path of the feature worktree
   (or `REPO_ROOT` itself when the checkout was already on the feature
   branch). A `READY: ok` report without a `WORKTREE:` line is unparseable —
   treat it under the stuck policy.

   From here on, every later stage (route, specify, …, change, job) must
   receive `WORKTREE` as its `REPO_ROOT`. If `WORKTREE` differs from the
   original `REPO_ROOT`, the parent MUST call cursor-app-control
   `move_agent_to_root` with that path **before** route and all later
   stages; skip the move when the two paths are the same.
2. **Route** — launch a `generalPurpose` worker with the resolved reasoning
   model. Tell it to follow
   `<AINATIVE>/docs/agents/route-work/SKILL.md`. Pass `REPO_ROOT` (the feature
   `WORKTREE` from ready), `FLOW_ID`,
   `TASK_DESCRIPTION` (user args verbatim), `REQUESTED_PATH`, and
   `REQUESTED_SKILL` (`none` when absent). Tell the user the route and `WHY`
   in one line, then take that path. For `ROUTE: job`, if `SKILL` is `none` or
   `SKILL_PATH` does not exist, stop and tell the user which skill is missing.

### Feature path

3. **Specify** — launch a `generalPurpose` worker with the resolved Reasoning-profile
   model. Tell it to follow the project's
   `REPO_ROOT/.pi/prompts/speckit.specify.md` exactly (legacy fallback:
   `REPO_ROOT/.cursor/skills/speckit-specify/SKILL.md`). Include `FLOW_ID`,
   `BRANCH`, and `WORKTREE` from ready, and pass `WORKTREE` as the
   worker's `REPO_ROOT`. When this prompt includes `FLOW_ID` + `BRANCH` +
   `WORKTREE`, **that instruction outranks the specify skill's
   `before_specify` hook for branch/worktree creation only**. Do not invoke
   git-extension branch create/switch: ready already created or reused the
   branch and its worktree. Still create the spec dir, `spec.md`, and
   `feature.json` as the skill says.
   Downstream stages use `FEATURE_DIR` / `feature.json` from specify; never
   infer the spec directory from `BRANCH`. It must make and document
   reasonable assumptions instead of waiting for its own clarification table;
   clarification happens in the clarify stage. If **skip** is active, tell the
   worker not to ask the user anything and to record assumptions in the spec.
   If the specify worker still presents questions, the parent MUST NOT wait on
   the user for those: answer them as assumptions and tell the worker to
   finish. The parent MUST NOT write `spec.md`.

   **Phase run** (`PHASE_REF` is not `none`): also pass `PHASE_REF` and tell
   the worker to:
   - read the phase plan, its `## Phase <N>` section, and the PRD items that
     section names, and spec **only** Phase N's scope. Later phases and
     Deferred items go under out of scope; phases with a filled `**Spec:**`
     line are existing behavior (read their `spec.md` for context);
   - turn Phase N's exit criteria into acceptance scenarios in `spec.md`;
   - after creating `FEATURE_DIR`, set Phase N's `**Spec:**` line in the plan
     to `FEATURE_DIR` as a repo-relative path (e.g. `specs/004-dashboard`) and
     change nothing else in the plan or the PRD. That edit ships in the
     phase's own PR and is what lets the next phase start once it merges.
4. **Clarify** — launch a `generalPurpose` worker with the resolved Reasoning-profile
   model, same rules as specify. Tell it to follow the
   project's `REPO_ROOT/.pi/prompts/speckit.clarify.md` exactly (legacy fallback:
   `REPO_ROOT/.cursor/skills/speckit-clarify/SKILL.md`). The parent
   MUST NOT write `spec.md`.

   **Default:** the worker must not wait inside the Task for answers. It
   returns the question queue (max 5) with `STATUS: blocked`. The parent asks
   the user those questions one at a time (relay only). After the last answer,
   resume or relaunch the worker with the answers so it encodes them into the
   spec.

   **If skip is active** (user said `skip` in arguments, during specify, or
   as the reply when questions would start): tell the worker not to ask. It
   builds the same question queue the skill would have asked (max 5), picks
   the recommended option using the skill's own recommendation rules, and
   writes those answers into the spec. The worker includes this in `SUMMARY`;
   the parent only displays it:

   ```text
   ## Choices I made (skip)

   For each question:
   - Q: <the question>
   - Chose: <option letter or short answer>
   - Why: <one or two sentences>
   ```

   **When clarify completes, go straight to plan.** Do not ask the user to
   confirm, do not wait for "continue", and do not pause after the choice
   report. There is no continuation gate in this run.
5. **Plan** — launch a `generalPurpose` worker with the resolved Reasoning-profile
   model (spawn like route; plan is a Reasoning-profile stage, not a Pi worker stage).
   It follows `REPO_ROOT/.pi/prompts/speckit.plan.md`
   (legacy fallback: `REPO_ROOT/.cursor/skills/speckit-plan/SKILL.md`)
   and returns the plan artifacts plus `ANALYZE: yes|no` and a one-line
   reason. Use `yes` for cross-cutting contracts, constitution tension, or
   many unknowns; use `no` for a small, local change. The parent MUST NOT
   write plan artifacts.
6. **Tasks** — launch a `generalPurpose` worker with the resolved Reasoning-profile
   model to follow `REPO_ROOT/.pi/prompts/speckit.tasks.md`
   (legacy fallback: `REPO_ROOT/.cursor/skills/speckit-tasks/SKILL.md`).
   The parent MUST NOT write `tasks.md`.
7. **Analyze** — only when plan returned `ANALYZE: yes`, launch a
   `generalPurpose` worker with the resolved reasoning model to follow
   `REPO_ROOT/.pi/prompts/speckit.analyze.md` (legacy fallback:
   `REPO_ROOT/.cursor/skills/speckit-analyze/SKILL.md`). This is read-only. Treat a
   critical finding as stuck and stop to ask the user; do not edit artifacts
   automatically. The parent MUST NOT perform the analysis.
8. **Implement ↔ converge** — start the loop with the resolved worker backend (`pi-harness`, `antigravity-harness`, `claude-harness`, or `cursor-harness`, resolved Worker-profile
   flags) for both implement and converge. Never launch these two workers in
   parallel. Continue until converge returns `CONVERGE_OUTCOME: converged`.
   `tasks_appended` with genuinely new tasks starts another implementation
   pass. Do not request user confirmation. The parent MUST NOT implement
   application code or append converge tasks itself.
9. **Critic** — after `CONVERGE_OUTCOME: converged`, launch a fresh host Task with
   the resolved Validation-profile model in a fresh session. Follow
   `<AINATIVE>/docs/agents/critic/SKILL.md`. Critic performs adversarial review
   of spec/plan/implementation before tests run. Critic implementation review is
   required.
   - `CRITIC: PASS` (`LOOP_BACK: none`) → proceed to tester.
   - `CRITIC: FAIL` with `LOOP_BACK: implement` → launch converge with `$ARGUMENTS`
     containing `VALIDATOR_CRITICALS` (the critic Criticals; parent MUST NOT feed
     validator Criticals directly to implement). Converge appends tasks to
     `tasks.md`, then parent loops `implement ↔ converge`, then relaunches critic.
   - `CRITIC: FAIL` with `LOOP_BACK: plan` (or mixed implement+plan) → park. Do not
     re-run critic/tester/pr-review until a human unparks.
   - Missing `LOOP_BACK` on FAIL: treat assertion/code failures as `implement`,
     explicit spec/plan contradictions as `plan`, else park.
   - If converge returns `CONVERGE_OUTCOME: converged` while a validator FAIL is
     still open → park (do not treat as validation PASS; do not re-run
     critic/tester/pr-review).
   Worker MUST NOT write `tasks.md` or launch tester/ship.
   - **Pass cap.** At most **3 critic passes per run** (one invocation or one UAT round; the parent tells the critic `n`, and the critic reports `CRITIC_PASS: n/3`).
     After pass 3, a FAIL parks the run for a human decision. Never launch a fourth critic pass.
   - **Classes.** Each critic finding carries a `CLASS`. Count reopens per class under the
     **Stuck policy** (per-class rule), not per finding ID.
   - `WARNINGS` from the critic (variants written to `follow-ups.md`) do not block. Route as PASS.
10. **Tester** — after `CRITIC: PASS`, launch a fresh host Task with the resolved
    Validation-profile model in a fresh session. Follow
    `<AINATIVE>/docs/agents/tester/SKILL.md`. Tester executes test flows and
    persists the evidence bundle at `specs/<flow>/evidence.md` (where `<flow>` is
    the Spec Kit feature directory basename from `.specify/feature.json`, never
    `BRANCH`).
    - `TESTER: PASS` (`LOOP_BACK: none`) → proceed to Ship (or if `keep-local` /
      `no-ship` is active, emit `SHIP: declined`, skip ship, automatic pr-review,
      and UAT, and finish).
    - `TESTER: FAIL` with `LOOP_BACK: implement` → launch converge with `$ARGUMENTS`
      = `VALIDATOR_CRITICALS`. Converge appends tasks, parent loops
      `implement ↔ converge`, then runs critic → tester.
    - `TESTER: FAIL` with `LOOP_BACK: plan` (or mixed) → park.
    - Missing `LOOP_BACK` on FAIL: defaults to `implement` for assertion/code failures.
    Worker MUST NOT write `tasks.md` or launch ship.
11. **Ship** — after tester PASS:
    - If `keep-local` (alias `no-ship`) is active: emit `SHIP: declined`, skip ship,
      skip automatic pr-review, skip UAT, and finish.
    - Otherwise, execute the automatic ship procedure below (commit, push `BRANCH`, PR).
    - On `SHIP: blocked`, halt with the blocker; do not launch pr-reviewer; MUST NOT
      infer `keep-local` from blocked ship.
    - On `SHIP: ok`, proceed automatically to PR review.
12. **PR review** — after `SHIP: ok`, launch `pr-reviewer` automatically as a loop
    state (host Task, Validation-profile model, fresh session). Follow
    `<AINATIVE>/docs/agents/pr-reviewer/SKILL.md`. `pr-reviewer` evaluates
    architecture, risk, and evidence on the opened PR (automatic loop state on this
    path, not on-demand).
    Parent routes on the compact header:
    - `VERDICT: APPROVE`, or `VERDICT: REQUEST CHANGES` with `CRITICAL_COUNT: 0` →
      route as APPROVE for the loop; park for operator UAT pass/fail (does not
      complete the run; merge follows a UAT pass).
    - `VERDICT: REQUEST CHANGES` with `CRITICAL_COUNT ≥ 1` → parent feeds Criticals
      to converge as `$ARGUMENTS = VALIDATOR_CRITICALS` (parent MUST NOT feed validator
      Criticals directly to implement). Converge appends tasks →
      `implement ↔ converge` loop → `critic` → `tester` → same-PR ship →
      `pr-reviewer` re-review with `--extra @<previous-review>.md`.
    - `VERDICT: BLOCKED` (Phase 1.5 architecture block) → park (not a REQUEST CHANGES retry).
    Worker MUST NOT ship, merge, write `tasks.md`, or dispatch converge/implement.
13. **UAT** — after PR review APPROVE (or zero Criticals), park for operator UAT
    (reply channel, park message, and grammar: **UAT park and reply** below).
    - UAT pass: the parent runs the merge step (see **Merge**); the run completes only when the PR is merged.
    - UAT fail: record the findings and loop back on the same `WORKTREE`, `BRANCH`, and PR:
      feed the findings to converge as `$ARGUMENTS` with the next `ROUND` → `implement ↔ converge`
      → `critic` → `tester` → same-PR ship → `pr-reviewer` → UAT again (see **Ship / UAT**).
14. **Adjust** — at any terminal stop (see § Adjust), append `## Metrics` then run `## Adjust (parent only)` below.

### Change path

3. **Change** — spawn the resolved worker backend (`pi-harness`, `antigravity-harness`, `claude-harness`, or `cursor-harness`) with the resolved worker
   flags. Tell it to follow `<AINATIVE>/docs/agents/change/SKILL.md`
   with `STEP: change`. Pass `REPO_ROOT` (the feature `WORKTREE` from
   ready), `FLOW_ID`, `BRANCH`, `TASK_DESCRIPTION`, and `ATTEMPT`. On
   `SCOPE: feature`, stop and tell the user the task needs the feature path
   (re-run with `path: feature`). Do not switch paths on your own.
4. **Tester** — launch a fresh `generalPurpose` worker with the
   resolved validation model (fresh session; never the change worker's model). Tell it to follow the same skill with
   `STEP: tester` (no critic, no `LOOP_BACK`), and pass the change report. On `TESTER: FAIL`, launch a new
   change worker with the `FINDINGS` and the next `ATTEMPT`, then test again.
   This counts toward the change step's 3-attempt stuck limit (never converge, never `tasks.md`).
5. **Ship** — after `TESTER: PASS`, run the shared **Ship / UAT**
   procedure below automatically (no confirmation prompt).
   - If `keep-local` (alias `no-ship`) was passed: emit `SHIP: declined`, skip ship and pr-review, and finish.
   - On `SHIP: blocked`, halt with the blocker; do not launch pr-reviewer; MUST NOT infer `keep-local` from blocked ship.
   - On `SHIP: ok`, proceed automatically to PR review.
6. **PR review** — launch `pr-reviewer` automatically as a loop state (host Task, Validation profile, fresh session).
   - `VERDICT: APPROVE` or `REQUEST CHANGES` with `CRITICAL_COUNT: 0` → UAT park.
   - `REQUEST CHANGES` with `CRITICAL_COUNT ≥ 1` → retry change worker with FINDINGS (no `tasks.md`, no converge) → tester → same-PR ship → re-review.
   - `BLOCKED` → park.
7. **UAT** — operator exercises the PR through the reply channel in **UAT park and reply** (below): UAT pass triggers the parent merge step (see **Merge**); UAT failure records the findings and loops back on the same `WORKTREE`, `BRANCH`, and PR — a new change worker gets the findings and the next `ROUND` (no `tasks.md`, no converge) → tester → same-PR ship → re-review → UAT again (see **Ship / UAT**). The run completes only after the PR is merged.
8. **Adjust** — at any terminal stop (see § Adjust), append `## Metrics` then run `## Adjust (parent only)` below.

### Job path

3. **Job** — spawn the resolved worker backend (`pi-harness`, `antigravity-harness`, `claude-harness`, or `cursor-harness`) with the resolved worker
   flags. Tell it to read `SKILL_PATH` from route-work and
   follow it exactly, with the user args verbatim as the task input, and
   pass `REPO_ROOT` (the feature `WORKTREE` from ready). Tell it to write
   outputs inside `REPO_ROOT` and not to commit, push, or open a pull
   request. If the skill needs answers from the user, the worker returns
   `STATUS: blocked` with a question queue; relay the questions one at a time
   and resume or relaunch the worker with the answers. If the worker reports
   the task is really a code change, stop and tell the user; do not switch
   paths on your own.

   **Learn job** (`SKILL: learn`, a card with `## Mode: learn: spike|demo`;
   [scoping.md](../../systems/scoping.md)). Two worker launches, not one:

   - **Before the first launch**, mint once and reuse for both steps:
     `DEADLINE` = now (UTC) + the card's `## Appetite` time, as ISO 8601;
     `FINDING_SLUG` = `<today YYYY-MM-DD>-<kebab slug of the card title, ≤ 5 words>`.
     If `## Appetite` has no readable time, stop and ask the user; never
     invent a budget.
   - **`STEP: build`** — pass `STEP`, `DEADLINE`, `FINDING_SLUG`, `REPO_ROOT`,
     `FLOW_ID`, `BRANCH`, and the card as `TASK_DESCRIPTION`. Enforce the
     appetite with the backend's own limits (see **Learn limits** below). It
     returns `STATUS: blocked` with `NEEDS_HUMAN`: show that text to the user
     as-is and wait. The decision (go / rework / kill) is the user's; `skip`
     does not apply to it, and never answer it yourself. A backend timeout
     at `DEADLINE` is the circuit breaker, not a failure: tell the user the
     appetite ran out and ask for the decision on what exists.
   - **`STEP: finding`** — a **new** worker launch with the same inputs, plus
     the build report (or, after a timeout, `BREAKER: tripped` and the
     backend's lifecycle line) and the user's answers verbatim. Short job: no
     appetite limit, a 15-minute timeout.
   - **Guard before ship**: `git -C <WORKTREE> status --porcelain` lists
     exactly `docs/learn/<FINDING_SLUG>.md` and `docs/learn/<FINDING_SLUG>.patch`.
     Anything else → `SHIP: blocked`, report the stray paths; do not clean
     them yourself.
   - Learn returns its own report ([learn § Report](../learn/SKILL.md#report)),
     not the generic job report. Ship commit:
     `docs(learn): record <spike|demo> finding for <card title>`.
     The PR `## Walkthrough` is: read the finding; the decision is already in it.

   **Learn limits** per worker backend, for `STEP: build` only. Seconds to
   `DEADLINE` = `DEADLINE` − now, recomputed at launch.

   | Backend | Time | Cost cap (only when `## Appetite` names one) |
   |---|---|---|
   | `claude-harness` | `--timeout <seconds to DEADLINE>` | `--max-budget-usd <n>` |
   | `cursor-harness` | `--timeout <seconds to DEADLINE>` | none; tell the user the cap is not enforced (`totalCostUsd` is observed only) |
   | other backends | their timeout flag, if any; otherwise the worker's own `DEADLINE` check | none; tell the user the cap is not enforced |

4. **Ship** — after named skill `STATUS: ok`, run the shared **Ship / UAT** procedure
   below automatically (no confirmation prompt), unless the operator passed
   `keep-local` (alias `no-ship`). For jobs, after named skill `STATUS: ok` → ship
   (or declined); MUST NOT run pr-reviewer; UAT is not a job-path stage.
   Job PRs (including learn) keep today's walkthrough — the original wording in
   **Ship action (First ship vs same-PR ship)** below: no UAT block and no reply grammar. The job
   path skips **pr-review and UAT only, not merge**: after `SHIP: ok` it parks at
   the open PR.
5. **Complete** — report the skill used, the artifacts, and the PR URL when
   published. A job run does not complete at an open PR: park there, and once the
   human merges it, verify `MERGED` (`gh pr view <PR> --json state`), sync the
   base (see **Merge**), remove the worktree and its branches (for feature/change paths, only after Adjust returns — see § Adjust), and only then
   report the run complete. Cards with `parents=[job card]` release on that
   completion — never on an open PR. At terminal state, append `## Metrics`; the
   job path has no per-card Adjust (the orchestrator only routes an explicit
   `STEP: rollup` job card to `<AINATIVE>/docs/agents/adjust/SKILL.md` —
   scheduling belongs to the operator or a harness adapter).

## Ship / UAT (parent only; job skips UAT)

Feature enters this procedure after `TESTER: PASS` (following `CRITIC: PASS`); change
enters after `TESTER: PASS`; job enters after `STATUS: ok`.

**Ship is automatic and asks no confirmation.** Once the path's validation
gate passes, the parent commits, pushes, and opens a PR. The PR *is* the
review surface: the operator reviews the concrete diff and walkthrough, not the
intent beforehand. Merge is a parent step, taken after the operator's UAT pass
on the open PR (feature and change paths). The UAT pass is the single human
merge approval; there is no separate merge gate. The job path skips pr-review
and UAT only: the human merges the job PR, and the parent then verifies
`MERGED`, syncs the base, and removes the worktree and branches before
completing. Workers never merge.

Opt out with the `keep-local` keyword (alias `no-ship`, see **Keywords**): when present, skip
ship, emit `SHIP: declined`, skip automatic pr-review and UAT, and finish.

**Pre-push guards — all must hold before pushing; otherwise `SHIP: blocked`:**

- Path validation passed (feature: critic PASS then tester PASS; change:
  `TESTER: PASS`; job: `STATUS: ok`).
- `BRANCH` is a topic branch, never a protected base branch (`main`, `master`,
  `develop`, `development`, or another protected name).
- The remote is the project's expected `origin`.
- No obvious secret material is staged (`.env`, credential files, keys). If
  found, stop and report rather than push.

**Ship action (First ship vs same-PR ship):**

1. **First ship of the run:**
   - Commit and push from `WORKTREE` on `BRANCH` using Conventional Commits. Run Git as `git -C <WORKTREE>`.
   - Never commit to or push the protected base branch.
   - Restamp the local tester manifest (`specs/<flow>/evidence.md`) with the pushed commit SHA (`git rev-parse HEAD`), re-running any HEAD-sensitive validation commands (such as section 1 touch list) on the pushed SHA so captures match that head, leaving the restamp uncommitted per validation-layer evidence hygiene (`specs/*/evidence.md` and `specs/*/evidence/` in `.gitignore`).
   - Create a PR with `gh pr create`. Do not invent a second PR.
   - The PR body must follow the host PR template when present (Cursor-only:
     `~/.cursor/skills/pr-generate/template.md`, not an AiNative agent) and always
     include a mandatory `## Walkthrough` section. On the feature and change
     paths that section is the fixed shape defined in **UAT block (feature and
     change paths only)** below — placement, template, the seven content rules,
     and the same-PR refresh rule. Job PRs (including learn) keep the original
     walkthrough wording: step-by-step human instructions sourced from plan test
     flows, `quickstart.md`, and the implement summary. Once a PR exists, the
     walkthrough is required, not optional — it is what the operator reviews.
   - The PR body must also include a mandatory `## Evidence` section alongside
     `## Walkthrough` in the shape defined in **Evidence shape** below: sourced
     from the tester manifest `specs/<flow>/evidence.md`
     (where `<flow>` is the Spec Kit feature directory basename from `.specify/feature.json`), with that acceptance-criterion table restamped to the
     pushed commit SHA without making a SHA-only follow-up commit, and bulky
     captures (traces, videos) referenced by the documented CI workflow artifact
     name (or the URL when CI has already produced it). Do not
     wait for CI to finish before opening the PR. With no usable manifest
     (missing, empty, or invalid), still include `## Walkthrough` and report
     `EVIDENCE: none`. Evidence never replaces the walkthrough.
   - Emit `SHIP: ok` with `PR: <url>`.

2. **Reuse (same-PR ship):**
   When `PR` is already set for this run (or `gh pr view --head <BRANCH>` shows an open PR created by this run):
   - Commit pending work on `BRANCH` in `WORKTREE` using Conventional Commits (same secret and pre-push guards).
   - Push `BRANCH` via `git -C <WORKTREE> push origin <BRANCH>` (normal push; do not force-push unless existing ship policy already requires it).
   - Restamp the local tester manifest (`specs/<flow>/evidence.md`) with the pushed commit SHA (`git rev-parse HEAD`), re-running any HEAD-sensitive validation commands (such as section 1 touch list) on the pushed SHA so captures match that head, leaving the restamp uncommitted per validation-layer evidence hygiene.
   - Refresh the existing PR body: keep the same PR URL and publish `## Evidence` per **Evidence shape**. Update `## Walkthrough` per the **Same-PR refresh** rule in **UAT block (feature and change paths only)** on the feature and change paths only; job PRs refresh their original walkthrough wording instead (see **Ship action (First ship vs same-PR ship)** above), never the UAT block. All of it without making a SHA-only follow-up commit.
   - Do **not** call `gh pr create` (MUST NOT open a second PR; do not invent a second PR).
   - Emit `SHIP: ok` with the **same** `PR:` URL.
   - Re-review after reuse: launch `pr-reviewer` against that PR URL with `--extra @<previous-review>.md` pointing at the previous review report artifact (`REPORT` from the prior compact header).

After the parent completes the ship action, emit:

```text
SHIP: ok | blocked | declined
PR: <PR URL, or none>
WALKTHROUGH: <included | none | blocked>
EVIDENCE: <included | none>
SUMMARY: <what shipped, why it was kept local, or what blocked>
```

`EVIDENCE: included` means the PR body carries a usable `## Evidence` from
the manifest (allowed even when the tester verdict was FAIL); `EVIDENCE: none`
means no usable manifest (missing, empty, or invalid). It is added — the
existing `SHIP`, `PR`, `WALKTHROUGH`, and `SUMMARY` fields stay.

### UAT block (feature and change paths only)

Scope: feature and change PRs only. Job PRs (including learn) keep today's walkthrough (the original wording in **Ship action (First ship vs same-PR ship)** above) and get no UAT block and no reply grammar.

**Placement.** `## Walkthrough` is the first section of the PR body and `## Evidence` is the last; host-template sections follow in between. When the host template has `## Test plan → Manual`, fill it with `See ## Walkthrough.` and do not repeat the steps. Both `## Walkthrough` and `## Evidence` are mandatory headings with unchanged names; Evidence never replaces the walkthrough.

Template (the only copy — link here, never restate it):

```markdown
## Walkthrough

### UAT — round <ROUND>

**What changed for you:** <one plain sentence>

**Must check (<k>):**
1. **<plain-word outcome>** — [<file § section>](https://github.com/<org>/<repo>/blob/<head-sha>/<path>?plain=1#L<n>)
   - You should see: <expected observation>
   - Fail if: <concrete failing observation>

**Also needs your judgment (<m>):**
k+1. **<plain-word outcome>** — [<file § section>](https://github.com/<org>/<repo>/blob/<head-sha>/<path>?plain=1#L<n>)
   - You should see: <expected observation>
   - Fail if: <concrete failing observation>
k+2. …

**Optional dig:** <links to items already proven by an Evidence row; may be empty>

**How to answer:** reply to the UAT park message, never on this PR:
- `UAT PASS`
- `UAT FAIL <check#>[,<check#>] — <note>`

<!-- include the next line only when EVIDENCE: included -->
Machine checks are already proven in [Evidence](#evidence) — no need to re-run them.
<!-- when EVIDENCE: none, write this line instead -->
No evidence manifest is attached to this PR.
```

Include `**Also needs your judgment (<m>):**` only when more than three human-judgment items exist (`m > 0`); never omit those items and never call them “Optional”. Extras are numbered continuing from the must-checks (`k+1` … `k+m`), and `<check#>` in `UAT FAIL <check#>[,<check#>] — <note>` covers both lists. Omit `**Changed since round <n-1>:**` and the `Earlier rounds` history when `ROUND` is 1; when `ROUND > 1` add them per **Same-PR refresh** below. The template's last line is conditional: write `Machine checks are already proven in [Evidence](#evidence) — no need to re-run them.` only when `EVIDENCE: included`; when `EVIDENCE: none` write one plain line instead — `No evidence manifest is attached to this PR.`

Seven content rules:

1. **A must-check is a human judgment** — behavior, wording, scope, or risk acceptance. Mechanical facts (grep results, exit codes, link validity) are Evidence rows and are never re-asked.
2. **Sources only** — spec.md user-story acceptance scenarios (`Then` becomes “You should see”; its negation becomes “Fail if”), plan test flows, `quickstart.md`, implement summary (on change PRs the implement summary means the change report and the task description), or tester manifest. Never invent checks, expectations, or time estimates.
3. **Cap and extras** — aim for at most 3 must-checks (`k ≤ 3`). Every other human-judgment item appears under `**Also needs your judgment (<m>):**` whenever more than three human-judgment items exist (`m > 0`), numbered continuing from the must-checks (`k+1` … `k+m`) so `<check#>` can name any item in either list; never omit them and never call them “Optional”. When more than 3 items exist, say so in the ship `SUMMARY` as a splitting signal; do not re-split at ship time. `**Optional dig:**` holds only items already proven by an Evidence row and may be empty.
4. **Links** — deep links use `/blob/<head-sha>/<path>?plain=1#L<n>` and point at the current head SHA; regenerate every link on each ship, the same way the manifest SHA is restamped.
5. **Plain language** — no internal IDs (`FR-*`, `SC-*`, `TF-*`, `US*`, `U*`), no shell commands, no “open file X and check A, B, C” reading lists.
6. **UI/app changes** — include the preview URL, seeded test account, and expected screen in plain words; inline small screenshots only where validation-layer allows it.
7. **No task-list checkboxes** — no task-list checkboxes in the PR body; body refreshes would wipe them, and the human's state is their reply.

**Same-PR refresh.** Rewrite the block for the new head: the heading carries the **current** `ROUND` — it increments only on a UAT fail, so a refresh after pr-review stays in the same round — and every `/blob/<head-sha>/…` link is regenerated on every refresh; never open a second PR. When `ROUND > 1`, insert `**Changed since round <n-1>:** <1–2 lines>` as the first line inside `### UAT — round <ROUND>`, directly under the heading and before `What changed for you`, and put earlier rounds' findings, each with its resolution, in one collapsed `<details><summary>Earlier rounds</summary>…</details>` at the end of `## Walkthrough`; when `ROUND` is 1, include neither.

### Evidence shape

`## Evidence` is mandatory, keeps its exact heading name, and stays the last section of the PR body. Shape:

```markdown
## Evidence

**<N> flows at `<short-sha>` · tester <PASS|FAIL> · failed rows: <none | criterion names>**
<any inline screenshots allowed by `validation-layer.md`, directly under the summary line>

<details><summary>Full evidence table (<N> rows)</summary>

| Acceptance criterion | Flow name | Command | Exit code | Artifact path(s) | Commit SHA |
|---|---|---|---|---|---|
| … |

</details>

Bulky captures: CI artifact `<name>` (or URL).
```

Rules:

- The summary line uses only what the manifest and the tester verdict already contain: row count (`<N> flows`), the short SHA, the tester verdict (`PASS` or `FAIL`), and the rows with a non-zero exit code listed by criterion text (`failed rows: none` when there are none). It claims no per-row PASS/FAIL beyond that.
- The manifest table content and columns are unchanged and sit inside `<details><summary>Full evidence table (<N> rows)</summary>`. Resolved decision: the table stays inside `<details>`; pr-reviewer's evidence audit cites the manifest row or the PR `## Evidence` table row (`AiNative/docs/agents/pr-reviewer/prompts.md:173`, `AiNative/docs/agents/pr-reviewer/SKILL.md:99`).
- Inline small screenshots only where validation-layer allows it, directly under the summary line and above the collapsed table.
- With a missing, empty, or invalid manifest, behavior is unchanged: still include `## Walkthrough` and `## Evidence`, report `EVIDENCE: none`, and fabricate no summary. Under `## Evidence` write one plain line saying that no evidence manifest is attached — no summary line and no table.
- Keep the existing Ship compact-report fields (`SHIP`, `PR`, `WALKTHROUGH`, `EVIDENCE: included|none`, `SUMMARY`) unchanged. `## Walkthrough` and `## Evidence` both stay mandatory with unchanged heading names; Evidence never replaces the walkthrough.

### UAT park and reply

- The only accepted UAT answer channel is the operator's reply to the parent's UAT park message. PR comments are not read as UAT answers.
- The park message repeats PR URL, `ROUND`, “What changed for you”, the must-check titles and the titles of any **Also needs your judgment** extras (so the operator can name any check in `UAT FAIL <check#>`), and the reply grammar: `UAT PASS` / `UAT FAIL <check#>[,<check#>] — <note>`.
- `UAT PASS` runs the existing **Merge** procedure unchanged (see **Merge** below); `UAT FAIL …` runs the existing loop-back with findings and `ROUND + 1` unchanged. Any other reply gets one request from the parent for a pass/fail answer; the parent never guesses.
- Feature-path step 13 and change-path step 7 point here for the reply channel and grammar; they do not duplicate the template.

After `SHIP: ok`, for feature and change paths, the parent launches `pr-reviewer`
automatically as a loop state. After PR review completes with APPROVE
(or zero Criticals), the parent parks for operator UAT:

- **A — UAT pass:** run the **Merge** procedure below; the run completes once the PR is merged.
- **B — UAT fail:** record the operator's findings and loop back on the same
  `WORKTREE`, `BRANCH`, and PR (never a new worktree, branch, or PR). Feature
  runs return to converge (findings as `$ARGUMENTS`); change runs return to a new
  change worker (findings as `FINDINGS`). The work then re-runs validation, ships
  to the same PR, goes through `pr-reviewer` re-review, and returns to UAT.
  Each UAT round is numbered with a `ROUND` field: the first UAT is `ROUND: 1`,
  and each UAT fail increments it. The parent passes `ROUND` to the loop-back
  worker and records it with the findings, so every round's findings stay
  traceable on the PR.

Do not run UAT or pr-reviewer after a job ship, nor after `SHIP: blocked` or `SHIP: declined`.
A job ship parks at the open PR; the run completes only after the human merges and the
parent verifies `MERGED`.
A ship failure is `SHIP: blocked`, not an implicit keep-local decision; report
the blocker and stop (MUST NOT infer `keep-local` from blocked ship). `SHIP: declined` means only the `keep-local` (alias `no-ship`) opt-out.
Workers do not commit, push, create PRs, write walkthroughs, or perform UAT on
any path.

## Merge (parent only; feature and change paths)

Runs only after the operator's UAT pass on the open PR. The UAT pass is the
single merge approval. The job path never reaches the merge itself: the human
merges the job PR directly, and the parent then runs the shared post-merge
follow-up (verify `MERGED`, sync the base, remove the worktree and branches — on feature/change paths, only after Adjust returns per § Adjust)
before completing the run.

Before merging, the parent verifies, and halts with the blocker if any check fails:

- the PR is open and mergeable (`gh pr view <PR> --json state,mergeable,mergeStateStatus`)
- required checks are green on the PR head
- the PR head SHA equals the validated head (the SHA the tester evidence and pr-reviewer ran against)

Then it merges with a merge commit (not squash or rebase), pinned to the validated head:

```text
gh pr merge <PR> --merge --match-head-commit <validated-sha>
```

After the merge, the parent syncs the base (`git -C <REPO_ROOT> fetch origin`,
then fast-forward the base branch) and releases any successor cards that depend
on this parent. A parent is done only when its PR is merged. Never mark a parent
complete at fan-out.

## Adjust (parent only)

Links (never restate here): [feature-loop.md](../../systems/feature-loop.md#per-card-metrics) owns the `## Metrics` schema and `FRICTION` grammar; [adjust/rule.md](../adjust/rule.md) owns the recurrence threshold and merge-target rule.

- **Terminal stop.** A **terminal stop** is a stop after which the run does not continue without a new operator command — `merged`, or a `blocked` / `parked` / `killed` / `abandoned` final status. The UAT park (feature step 13, change step 7) is NOT a terminal stop; Adjust never fires while a PR awaits UAT. A stuck or reopen park IS terminal; if the operator later resumes the run, the next terminal stop gets its own Adjust and the `closed_at` guard prevents double-logging.
- **Non-blocking & job scope.** Adjust never gates or delays merge and never changes the run's final status; a failed, parked (3 attempts under the stuck policy — record the park as a follow-up item on the completed card), skipped, or unavailable Adjust leaves the merge result and card status untouched and holds no dependent card. Run **exactly one** Adjust per terminal stop (record the `closed_at` timestamp). On the `job` path there is **no** per-card Adjust; the orchestrator only routes a `STEP: rollup` job card to `<AINATIVE>/docs/agents/adjust/SKILL.md` (scheduling belongs to the operator or a harness adapter).
- **Order per terminal stop (`feature` and `change`):**
  1. At the terminal stop (after merge: after the base sync; otherwise from the current synced base), the parent creates the `adjust/<card>` branch from the synced base in a fresh worktree (the adjust worktree).
  2. The parent appends `## Metrics` to the card **before** dispatching Adjust; on an editor host with no board card it writes the stand-in `specs/<flow>/metrics.md` inside the adjust worktree (so it persists for the roll-up).
  3. The parent dispatches Adjust as a fresh foreground host Task (or equivalent) under the **Validation** profile using `<AINATIVE>/docs/agents/adjust/SKILL.md`, with `cwd` = the adjust worktree and the feature `WORKTREE` path as read-only input for reports and drill-down. On a `merged` stop, the existing post-merge cleanup (feature worktree and branches) runs only after Adjust returns; on a non-merge stop (`blocked`, `parked`, `killed`, `abandoned`) the feature `WORKTREE` and `BRANCH` are kept so the run can resume.
  4. The parent ships per the Adjust outcome (below). On `ADJUST: no-findings` no PR is opened and no Change card is filed, except that an editor-host Metrics stand-in is still committed and shipped alone so the roll-up can read it.
  5. The parent removes the adjust worktree after the PR is opened (or, under `keep-local` / no PR, after the local commit); the branch stays until merged or discarded.
- **Ship & Change cards (`ADJUST: ok`).** The parent (never Adjust) commits and pushes project outputs (`.ainative/learnings.md`, `.ainative/adjust/<YYYY-MM-DD>-<card-id>.md`) on `adjust/<card>`, opens a PR, and files **exactly one Change card per proposal** in `PROPOSALS:` (carrying target, evidence, and intended edit).
- **Upstream routing (`UPSTREAM:` non-`none`).** Resolve `<AINATIVE>` (`git -C <AINATIVE> rev-parse --show-toplevel`) and execute one route:
  1. `<AINATIVE>`'s git toplevel is the project repo itself (umbrella layout) — one `adjust/<card>` branch and one PR carry both logs (appending upstream entries to `<AINATIVE>/.ainative/learnings.md`).
  2. `<AINATIVE>` is a writable git checkout with a pushable remote — create a separate worktree plus short-lived branch `adjust/<project-slug>-<card>` (`<project-slug>` per [adjust/SKILL.md](../adjust/SKILL.md#target-class-routing)) in `<AINATIVE>` (never writing into that checkout's working tree), append upstream entries to `<AINATIVE>/.ainative/learnings.md`, commit, push, and open a PR against AiNative's base.
  3. Otherwise (read-only mount such as `/opt/data/mnt/AiNative`, no remote, not a git repo, permission error, or push rejection) — keep upstream entries in the project's Adjust artifact under `## Upstream (AiNative)` and file a Change card for the operator to carry them over. Never blocks; outcome remains `ADJUST: ok`.
- **`keep-local`.** Adjust still runs and writes locally; the parent commits outputs onto the local `adjust/<card>` branch, skips push, PR, and Change cards, and states in its report that Adjust outputs remain on the local `adjust/<card>` branch. None of the upstream routes 1–2 run (no write into `<AINATIVE>`, no worktree there); upstream entries stay in the project artifact's `## Upstream (AiNative)` section as in route 3, but no Change card is filed; everything stays on the local `adjust/<card>` branch.

## Worker launches

Required `model` on every worker (always pass the resolved value; never omit
it; never pass `inherit` on Tasks). Resolve the value per run from **Model
resolution (runtime-owned, no pinned values)** above:

| Stage | Profile / spawn |
| --- | --- |
| ready, route, specify, clarify, plan, tasks, analyze | **Reasoning** — host Task with `model` = resolved Reasoning-profile model (plan-reviewer, when used, pinned to the same model as plan) |
| implement, converge, change, job | **Worker** — resolved backend (`pi-harness`, `antigravity-harness`, `claude-harness`, or `cursor-harness`) with resolved `--model` (fallback may specify HOST: host Task with fallback model) |
| `critic`, `tester`, `pr-reviewer`, `adjust` | **Validation** — host Task with `model` = resolved Validation-profile model, fresh session (distinct from Reasoning/Worker when available) |

Pass the resolved values exactly as resolved. If the resolved value for that
profile cannot be used, use the runtime's distinct fallback for that profile if one
exists; otherwise stop. If both the resolved value and the runtime fallback
fail, stop. Never substitute an invented slug or Pi model outside the
resolution order above.

Reasoning- and validation-stage workers must be a foreground `generalPurpose` Task with
`run_in_background: false` (or the host equivalent: OpenCode subagent /
Hermes worker session with the resolved reasoning or validation model;
validation always in a fresh session). Worker stages must run as the resolved backend via `pi-harness`, `antigravity-harness`, `claude-harness`, or `cursor-harness`.
Do not create or retain per-command agents.
Each worker starts with empty context, so include all of the following in its
prompt:

- `FLOW_ID`
- repository root — for every stage after ready this is the feature
  `WORKTREE` from ready, not the original `REPO_ROOT` — plus `BRANCH` and
  `FEATURE_DIR` when known (do not treat `BRANCH` as the spec directory)
- the user's arguments verbatim, including whether **skip** is active
  (if it is, the specify and clarify workers must not ask the user; document
  assumptions or pick recommended options)
- the current iteration or attempt number
- the relevant prior report (implement/converge summary, change report,
  tester findings)
- the relevant open tasks and findings
- the skill file to read and follow exactly (AiNative-first per **Skill path resolution**; hosts resolve via symlink/mount):
  - ready: `<AINATIVE>/docs/agents/speckit-ready/SKILL.md`
  - route: `<AINATIVE>/docs/agents/route-work/SKILL.md`
  - critic: `<AINATIVE>/docs/agents/critic/SKILL.md`
  - tester: `<AINATIVE>/docs/agents/tester/SKILL.md` (or change-path tester via `<AINATIVE>/docs/agents/change/SKILL.md` plus `STEP: tester`)
  - pr-reviewer: `<AINATIVE>/docs/agents/pr-reviewer/SKILL.md`
  - adjust: `<AINATIVE>/docs/agents/adjust/SKILL.md`
  - change / tester: `<AINATIVE>/docs/agents/change/SKILL.md` plus `STEP`
  - job: the `SKILL_PATH` from route-work (already AiNative-first resolved)
  - feature stages: the project's `REPO_ROOT/.pi/prompts/speckit-<step>.md`
    (legacy fallback: `REPO_ROOT/.cursor/skills/speckit-<step>/SKILL.md`)
- the friction grammar: copy the grammar line, the `none` rule, and the bullets
  from `<AINATIVE>/docs/systems/feature-loop.md` § Friction grammar into the
  prompt as written. A worker running in another project cannot open that file
  from its cwd, and a paraphrase such as "none or one line" loses the target
  classes
- specify after ready: the `FLOW_ID` + `BRANCH` + `WORKTREE` precedence rule
  for `before_specify` (branch/worktree creation only)

Tell each worker to return its compact report in the format below (ready,
route, change, and tester use the formats in their own skills). Every worker compact
report must end with a `FRICTION:` line (grammar in `<AINATIVE>/docs/systems/feature-loop.md` § Compact reports — emit `FRICTION: none` when clean).
A missing or malformed `FRICTION:` line is never a stuck attempt and never a
reason to relaunch: keep the report as returned, do not fill the line in for the
worker, and let Adjust count a missing line as unknown. Workers read
specification, plan, and task files from disk; do not paste those files into
their prompts.

Ready returns:

```text
READY: ok | blocked
FLOW_ID: <flow_id>
BRANCH: <branch-name-created-or-reused>
WORKTREE: <absolute feature worktree path, or REPO_ROOT when already on the branch>
CHECKS:
- [required] git-branch-state: pass|fail — <note>
- [required] speckit-layout: pass|fail — <note>
FIXES:
- <only when blocked>
FRICTION: <none | line per feature-loop.md § Compact reports>
```

Route returns:

```text
FLOW_ID: <flow_id>
ROUTE: feature | change | job
SKILL: <skill name, or none>
SKILL_PATH: <absolute path, or none>
WHY: <one or two sentences>
FRICTION: <none | line per feature-loop.md § Compact reports>
```

Feature stages and job return:

```text
FLOW_ID: <flow_id>
ARTIFACTS: <paths produced or updated>
STATUS: ok | stuck | blocked
SUMMARY: <one paragraph>
FRICTION: <none | line per feature-loop.md § Compact reports>
```

Implement returns:

```text
FLOW_ID: <flow_id>
IMPLEMENT_STATUS: completed | partial | failed | blocked
TASKS_DONE: <ids or "unknown">
TASKS_OPEN: <ids or "none">
BLOCKER: <none or one paragraph>
SUMMARY: <what was implemented; files touched; tests and result>
FRICTION: <none | line per feature-loop.md § Compact reports>
```

Converge returns:

```text
FLOW_ID: <flow_id>
CONVERGE_OUTCOME: converged | tasks_appended | blocked
FINDINGS: <none, or one line per finding: ID | gap-type | severity | source-ref | remaining work>
FINGERPRINT: <sorted source-refs> | <sorted validator-ids or "none">
PHASE_APPENDED: <none or "Phase N">
TASKS_APPENDED: <none or new task IDs>
BLOCKER: <none or one paragraph>
SUMMARY: <counts checked; gap-type counts; whether tasks.md was written>
FRICTION: <none | line per feature-loop.md § Compact reports>
```

- Source-refs in FINDINGS / appended tasks: spec/plan/constitution only (`FR-###`, `US#/AC#`, `plan: …`, `Constitution …`).
- Validator IDs appear in the task description only (`[tester: flow-2]`, `[critic: C1]`, `[pr-review: C1]`); MUST NOT invent PR-review source-refs.
- `$ARGUMENTS` when the parent sends validator Criticals:
  ```text
  VALIDATOR_CRITICALS:
  - source: critic|tester|pr-review
    id: C1
    summary: <one line>
    suggested_source_ref: FR-### or US#/AC#
  ```

Critic returns (owner: `<AINATIVE>/docs/agents/critic/SKILL.md`):

```text
FLOW_ID: <id>
CRITIC: PASS | FAIL
LOOP_BACK: implement | plan | none
CRITIC_PASS: <n>/3
FINDINGS: <none, or one line each: ID | severity | class | file:line | summary>
WARNINGS: <none, or one line each: class | variant | follow-ups.md entry>
NEW_CLASSES: <none, or the class slugs added to the ledger this pass>
SUMMARY: <one paragraph>
FRICTION: <none | line per feature-loop.md § Compact reports>
```

- PASS ⇒ `LOOP_BACK: none`.
- FAIL ⇒ `LOOP_BACK: implement` or `plan`. If findings mix both targets, emit `plan` (parent parks).
- Finding `ID` values are validator finding IDs (`C1`, …). Every `FINDINGS` line has a `class`.
- Worker MUST NOT write `tasks.md` or launch tester/ship.

Tester returns:

```text
FLOW_ID: <id>
TESTER: PASS | FAIL
LOOP_BACK: implement | plan | none
EVIDENCE: specs/<flow>/evidence.md
FINDINGS: <none, or one line each: flow-id | problem | fix needed>
SUMMARY: <one paragraph>
FRICTION: <none | line per feature-loop.md § Compact reports>
```

- PASS ⇒ `LOOP_BACK: none`.
- FAIL ⇒ same LOOP_BACK rules as critic. Assertion/code failures default to `implement` when omitted.
- `<flow>` is the Spec Kit feature directory basename from `.specify/feature.json`, not `BRANCH`.

pr-reviewer returns:

```text
FLOW_ID: <id>
VERDICT: APPROVE | REQUEST CHANGES | BLOCKED
CRITICAL_COUNT: <integer>
CRITICALS: <none, or one line each: ID | file:line | trigger | summary>
REPORT: <path to the full markdown report>
SUMMARY: <one paragraph>
FRICTION: <none | line per feature-loop.md § Compact reports>
```

- `VERDICT: REQUEST CHANGES` with `CRITICAL_COUNT: 0` is routed as APPROVE for the loop.
- `BLOCKED` is Phase 1.5 only.
- Merge gate remains Critical-only (Warning/Suggestion never change `VERDICT`).
- Re-review: parent passes previous `REPORT` via `--extra @<previous-review>.md`.
- Worker MUST NOT ship, merge, write `tasks.md`, or dispatch converge/implement.

Adjust returns (owner: `<AINATIVE>/docs/agents/adjust/SKILL.md`):

```text
FLOW_ID: <flow id>
ADJUST: ok | no-findings | blocked
EVIDENCE_USED: card, reports | card, reports, bundle:<ref> | card
LEARNINGS: <count appended, or 0>
UPSTREAM: none | <count in the artifact's ## Upstream (AiNative) section>
PROPOSALS: <none, or one line each: P<n> | target-class | target ref | merge-target-or-none | evidence-ref>
ARTIFACT: <path, or none>
SUMMARY: <one paragraph: what was checked, what survived, what was dropped and why; includes reports seen and friction lines count>
FRICTION: <none | line per feature-loop.md § Compact reports>
STATUS: ok | stuck | blocked
```

## Scope budget

Record the requested task count when the run starts: the number of tasks the human named (for a
feature run, the tasks in the first `tasks.md` the human asked to implement). Call it `N`.

Count the tasks converge appends (`CONVERGE_OUTCOME: tasks_appended`) over the whole run. When the
total added work exceeds `max(5, N)`, **park** and report why (the added count, the classes driving
it, and what was requested). This holds even when the human said "don't ask until UAT". That phrase
waives confirmations; it does not waive scope escalation.

## Fast lane for small fixes

A fix is small when it changes about 30 lines or fewer, or touches only tests and fixtures with no
application code. A small fix inside the implement ↔ converge loop:

- takes one worker call (the same worker backend, one fix);
- gets one suite run (the Plan's default test command);
- skips the multi-invocation and mutation checks until **once** before critic, not after each fix.

A small fix still goes through critic and tester. The fast lane changes how many checks run per fix,
not which gates apply, and it does not reset the critic pass cap or the stuck counters.

## Stuck policy

Track failures per step and iteration. A worker crash, empty or unparseable
report, unresolved implement failure, `TESTER: FAIL` after a change retry, or
repeated converge fingerprint is stuck. Retry the same step up to three
attempts total: the original attempt plus two resume or relaunch attempts
carrying the failure text and an instruction to fix it and finish. After the
third attempt, halt and ask the user. A repeated fingerprint is the same stuck
point even if the iteration number changed. An unchanged fingerprint across
original + two resumes parks.

**Per-class reopen rule (critic and tester findings).** The stuck key for a validator finding is
its **bug class** (`CLASS`), not its finding ID. A new finding ID in an already-counted class does
not reset the count. Count a class as *opened* on its first failure. Each later failure after a fix
is a *reopen*. On the **2nd reopen** of a class, park and ask the human with three options:
(1) redesign: remove or restrict the mechanism that produces the class (for example, a tool that
accepts free-form input); (2) accept the residual risk, recorded in the feature notes; (3) one more
round, only if the human picks it. A finding without a `CLASS` uses its `file:line` as its class.

**Permission denials.** A worker auto-denied a command it needs is not a stuck attempt. The parent
relaunches once with that command granted by the worker harness's per-job allow-rule (see the
harness's rules). If the relaunch is also denied, treat it as a normal stuck attempt.

Ready and route worker crash or empty/unparseable report may use that
3-attempt retry. Do **not** retry a stable `READY: blocked` (required check
failed the same way a second time would: missing file, unsafe branch state,
ambiguous/unresolved base branch, malformed `ready.yml`).

Do not retry these cases:

- `READY: blocked` for a stable required-check failure — show `FIXES` and wait
- `ROUTE: job` with no usable skill — say which skill is missing and wait
- `SCOPE: feature` from a change worker — tell the user and wait
- missing `spec.md`, `plan.md`, or `tasks.md`
- a checklist gate where the user has not answered yes/proceed/continue
- a constitution or policy block requiring a human decision
- a worker explicitly asking the user a question it cannot answer
  (**exception:** specify/clarify questions while **skip** is active — tell
  the worker to self-answer and finish; do not halt. **exception:** a clarify
  or job worker that returned `STATUS: blocked` with a question queue — the
  parent relays those questions to the user, then resumes the worker with the
  answers; that is not stuck)
- a Reasoning- or Validation-profile stage resolved model and its runtime fallback both remain unavailable,
  inaccessible, or could not be opened (see **Model access and fallback**)
- a Worker-profile stage resolved Pi flags and runtime fallback both failed (Pi missing, provider
  or auth failure, job hung, or unusable report)
- `LOOP_BACK: plan` (or mixed implement+plan) from critic or tester — park
- `CONVERGE_OUTCOME: converged` while a validator FAIL is still open — park immediately (do not continue critic/tester/pr-review)
- the 2nd reopen of a bug class (per-class reopen rule)
- a fourth critic pass would be needed (pass cap: 3 per run)
- added fix tasks exceed `max(5, N)` (scope budget), even under "don't ask until UAT"

For these cases, stop immediately and tell the user the prerequisite,
decision, or model problem required.

Treat `CONVERGE_OUTCOME: blocked` as an immediate stop (park immediately). Treat
`CONVERGE_OUTCOME: tasks_appended` as progress only when it adds new remaining
work; an unchanged fingerprint follows the stuck policy (three unchanged attempts park). Only
`CONVERGE_OUTCOME: converged` is a successful exit.

During the loop, keep updates short: iteration number, implement status,
converge outcome, and finding count. On `CONVERGE_OUTCOME: converged`, state
that the feature satisfies the specification, plan, and tasks, give the number
of iterations, then launch critic; launch tester only after critic PASS; ship
only after tester PASS (unless `keep-local`); launch pr-reviewer automatically
after `SHIP: ok`; and park for UAT only after pr-reviewer APPROVE or zero
Criticals. On a stop, state the failed step, attempt count,
worker report, actions already tried, and what the user must do next.

Do not handle constitution, checklist, taskstoissues, or other commands outside
this pipeline.
