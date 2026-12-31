# Changelog

## [Unreleased]

### Added
- `adjust` stage and skill folder (`docs/agents/adjust/`): fifth phase of the feature loop (PIVSA), dispatches after UAT + merge and after non-merging terminal states (`blocked`, `parked`, `killed`, `abandoned`); proposes only, never edits rules, config, or the board, and never gates or delays merge or card completion.
- Per-card `## Metrics` block definition on the card body: loop-back counts per stage (`converge`, `critic`, `tester`, `pr_review`) with return-dispatch semantics, closed UAT failure reasons, cost/token/wall-time tracking with explicit accounting boundaries, and before/after comparison rules for judging accepted changes.
- Weekly cross-card Adjust roll-up card (`## Path: job`, `## Skill: adjust`, `STEP: rollup`): aggregates ISO-8601 UTC weeks anchored by terminal-state `closed_at`, ranks friction by target with visible counts, reports recurring unaccepted proposals without re-filing, and reports evidence gaps.
- Harness session bundle sections across adapters: `claude-harness`, `cursor-harness`, `pi-harness`, and Hermes `docs/knowledge/setup/harness.md` document worker prompt, transcripts, usage sources, caveats, and graceful degradation for optional Adjust drill-downs.
- `proposal-writer` agent: turns an existing PRD into a 1–3 page client proposal (English or Persian); pricing parks for developer approval; Persian uses `_skills/persian-formal` plus `scripts/persian-normalize.py`. Dispatchable as a `job` (`task-groomer` 1.4.0 allowlist / `route-work`).
- `_skills/persian-formal`: formal-but-human Persian register, commercial glossary, RTL/PDF notes for client documents.

- **Scoping** methodology (`docs/systems/scoping.md`, target, not wired): every card is `build` (default, today's `feature` / `change` paths) or `learn` (`spike` for feasibility, `demo` for value and usability). A learn card carries a question, an appetite (time and optional cost cap, not an estimate), exit evidence, and an out-of-scope list; it skips PRD, spec, critic, pr-review, and UAT; its code is never merged or promoted; only a `docs/learn/<date>-<slug>.md` finding and a reference patch ship. When the appetite runs out the work stops with no extension by default, and the operator decides go / rework / kill. Projects have two stages only, pre-MVP and post-MVP, read from the phase plan's `MVP complete after:` line; there is no "full product" stage. Adapted from Shape Up, SVPG, dual-track agile, Spotify, and Kent Beck's 3X.
- `prd-writer`: reads learn findings with a **Go** decision before discovery and does not re-ask what they answered; recommends a `learn: demo` first when the idea's core value is still a guess; unproven items go to Open Questions with a suggested learn card instead of into the MVP.
- Feature loop: a **Mode** note under card paths pointing to `scoping.md`.
- `learn` agent: the `job` worker for learn cards. `STEP: build` makes the prototype within the card's `DEADLINE`, gathers exit evidence, and parks once with `STATUS: blocked` + `NEEDS_HUMAN` (never `ok`, so nothing ships early) for the operator's verdict and go / rework / kill decision. `STEP: finding` saves the prototype as `docs/learn/<date>-<slug>.patch` (reference only, never applied), reverts it from the worktree, and writes `docs/learn/<date>-<slug>.md`; the PR holds only those two files.
- `route-work`: a card with `## Mode: learn: spike|demo` routes to `job` with `SKILL: learn`; route never infers learn mode.
- `task-groomer` (1.3.0): proposes a learn card next to the build card when the operator asks to try something first or the *what* is plainly a guess, and makes one only on confirmation. New optional sections `## Mode`, `## Question`, `## Appetite`, `## Exit Evidence`, `## Out of Scope`; one risk per card; `learn` added to the allowed `## Skill` values.
- `handoff-speckit` agent: paste-ready `/speckit-orchestrate` launch block from the current chat (does not run orchestrate). Same skill on Cursor, OpenCode, and Claude Code; Cursor `/handoff-speckit` is now a thin wrapper, not a Cursor-only command file.
- `cursor-harness`: fourth Spec Kit Worker backend (`SPECKIT_WORKER=cursor`, aliases `cursor-sdk`, `cursor-agent`, `cursor-cli`) wrapping the official TypeScript SDK (`@cursor/sdk`) via `cursor-spawn.mjs`. Required `--model`; local `Agent.create` only (no cloud agent, no `agent` TUI). Ready checks Node >= 22.13, `@cursor/sdk` installed in the skill folder, and unattended auth (`CURSOR_API_KEY` or `~/.cursor/sdk/auth.json`) without invoking a model.
- `speckit-phases` agent: editor-host driver for a phased PRD. Gets the PRD and phase plan merged, then runs `/speckit-orchestrate phase: <plan>#<N>` for each unmerged phase in order, each in a fresh session (Claude Code desktop) or a pasted command in a new chat (other hosts), and starts the next phase only after the previous PR is merged and its worktree and branches are gone. Stateless: re-invoking it resumes from the base branch.
- `server-setup` agent for a project-agnostic Ubuntu VPS baseline: phased SSH, UFW, patching, fail2ban, time/swap/logging, and generic-tools workflow; a read-only `server-audit.sh`; and reviewed templates for `du_setup`, `sshd`, fail2ban, auto-upgrades, sysctl, and UFW.
- `SERVER-READINESS.md` report contract with evidence, open ports, rollback, and a project-layer handoff checklist; the setup knowledge page and retrieval indexes link the new agent.
- `antigravity-harness` browser-less sign-in runbook (`setup-headless-signin.md`): install, OAuth mode selection, headless verification, and troubleshooting for hosts without a browser or keyring.
- `antigravity-harness` `scripts/agy-auth-pty.py`: drives the interactive login in a pty, captures the authorization URL, and submits a code returned through a file so the credential never enters a chat transcript.
- `claude-harness` **opt-in flags**: `--allowed-tools`, `--disallowed-tools`, `--permission-mode`, `--max-budget-usd`, `--json-schema`, `--fork-session`, `--fallback-model`, `--add-dir` — all additive, with fail-closed capability checks (`ERR_*_UNSUPPORTED`, exit 2). `report.json` and `status.json` gain `totalCostUsd`, `numTurns`, `sessionId` (`schemaVersion` 3). `antigravity-harness` gains `--allow-command` (per-job `permissions.allow` rules) and `--allow-bypass`, plus `permissionWarning` / `autoDenied` report fields.
- `speckit-orchestrate` job path: **Learn job** handling for `SKILL: learn` — mints `DEADLINE` and `FINDING_SLUG` once, runs `STEP: build` then a new `STEP: finding` launch with the user's answers, never answers the go / rework / kill decision itself (`skip` does not apply), treats a timeout at `DEADLINE` as the circuit breaker, and blocks ship unless the worktree holds exactly the finding and its patch. Backend limits table: `claude-harness` maps the appetite to `--timeout` and an optional `--max-budget-usd`; `cursor-harness` maps time to `--timeout` and does not enforce a cost cap.
- `claude-harness`: **Learn jobs** section mapping a learn card's appetite to `--timeout` / `--max-budget-usd` for the build step; `timed_out` there is the circuit breaker, not a crash.
- `cursor-harness`: **Learn jobs** section mapping a learn card's appetite to `--timeout` for the build step; `timed_out` is the circuit breaker; no `--max-budget-usd`; finding step `--timeout 900`.
- Claude Code: `learn` linked into `~/.claude/skills/` via `link-host-skills.sh --claude`.
- Cursor: `learn` linked into `~/.cursor/skills/` (and `/learn` slash command) via `link-host-skills.sh`.

### Changed
- `antigravity-harness`: `report.json` and `status.json` gain `tokenUsage` and `numTurns` (`schemaVersion` 2), in the same field names and meaning as `pi-harness`. `totalCostUsd` is present but always `null`, because `agy` reports no cost.
- `FRICTION:` lines are now usable from any project: `speckit-orchestrate` copies the friction grammar into every worker prompt instead of pointing at a file the worker cannot open, every report template (including `ready` and `route-work`) carries the line, and a missing or malformed line never triggers a relaunch.
- `pi-harness`: `report.json` and `status.json` gain `totalCostUsd`, `numTurns`, and `tokenUsage` (`schemaVersion` 3), added up from the usage Pi reports per message; `null` when Pi reported none (`--print`, or every model call failed). Card metrics no longer have to record Pi tokens and cost as `unknown`.
- PIVS → PIVSA: renamed the methodology loop across system and agent documentation (`## PIVSA mapping` heading, `#pivsa-mapping` inbound links, and graph string `… → pr-review → uat → adjust`).
- Worker report contracts: required `FRICTION:` line in every worker's compact report (`FRICTION: <target-class> | <one-sentence observation> | <evidence-reference>`) with `FRICTION: none` as clean default; grammar stated once in `feature-loop.md` § Compact reports.
- Learnings-vs-rules separation: findings logged to `.ainative/learnings.md`; rule proposals require recurrence on ≥ 2 distinct cards and must name an existing rule merge target to rewrite or replace (additive-only rule edits rejected).
- `proposal-writer`: client deliverable is always self-contained visual HTML (`PROPOSAL.html`, color/layout per `html.md`); Markdown is no longer the client file. When the target project already has an HTTP backend, the HTML is served on a public unauthenticated GET (`/proposal` or static equivalent); no backend is invented. Persian normalize skips tags/CSS/JS so HTML styles stay valid.
- `antigravity-harness` edit jobs no longer pass `--dangerously-skip-permissions` by default: `--mode accept-edits` alone, with shell access granted per job via `--allow-command <target>` and blanket bypass only behind an explicit `--allow-bypass`. A scoped rule matches direct invocations only — redirects, pipes and `&&` still require the bypass.
- `claude-harness` exit-code taxonomy documented and unified: `ERR_APPEND_UNSUPPORTED` now exits 2 (was 1), matching every other capability-gated precondition, so a missing CLI feature can no longer be mistaken for a runtime crash.
- Fixed-shape **UAT block** and slim **Evidence** on feature/change PRs: `## Walkthrough` opens with the single-copy `### UAT — round <ROUND>` template, seven content rules, and the UAT park reply channel in `speckit-orchestrate` (same-PR refresh keeps "Changed since round n" plus collapsed round history), `## Evidence` opens with a one-line manifest summary (flows, SHA, tester verdict, failed rows) above the unchanged table collapsed in `<details>`, and the **screenshot** rule is split once in `validation-layer.md` — private repos may inline small PNG/JPEG after a secrets check, public repos link CI artifacts only.

## [0.8.0] - 2026-11-06

### Added
- **Phase plans** for PRDs too big for one feature run: a separate `<prd-name>.phases.md` next to the PRD (`PRD.md` → `PRD.phases.md`). The PRD itself is never restructured, so a PRD written with any tool can be phased. Each phase has a goal, scope (PRD items by the PRD's own ID or heading, whole or by named part), testable exit criteria, out of scope, and a `**Spec:**` line; the plan also names the phase that completes the MVP and lists Deferred items with reasons.
- `prd-writer` **phase-plan mode**: reads an existing PRD from any tool, proposes a split, waits for confirmation (or uses a confirmed phase table from the card body), and writes the plan without running discovery or editing the PRD. After writing its own PRD, `prd-writer` also writes the plan in the same run when discovery decided on N phases (new `Phases` row in the Step 6 table). Splitting rules: every PRD item (or named part) in exactly one phase or in Deferred; end-to-end slices, not technical layers; each merged phase works on its own; no phase depends on a later one. Commit message `docs: add phase plan for [product name]` in phase-plan mode.
- `ready` **`phase-order` check** (`ready-check.sh` optional 4th argument `<plan-path>#<N>`; same script mirrored in `speckit-ready`): blocks Phase N unless the plan is on the base branch and Phase N−1's `**Spec:**` line there names a spec directory whose `spec.md` is also there. Also blocks a phase that is already merged. Runs before any worktree or branch is added, so a blocked phase never branches from a stale base. Phase runs get a fixed slug (`PRD.phases.md#2` → `prd-phase-2`). Selftest cases 32–40.
- `speckit-orchestrate` `phase: <plan-path>#<N>` keyword: passes `PHASE_REF` to ready and specify and forces the feature path. The specify worker specs only that phase's scope, turns its exit criteria into acceptance scenarios, and fills the phase's `**Spec:**` line, which ships in the phase's own PR.
- `route-work`: a task with a `phase:` line is always `feature`; a phase plan for an existing PRD routes to `prd-writer`.
- `task-groomer`: a phase plan becomes one card per phase in plan order (no 2–4 card limit), each citing `phase: <plan-path>#<N>` and depending on the previous phase's card.

### Changed
- Feature loop **Phased PRD** rule rewritten in harness-neutral terms: one `feature` run per phase, named by `phase: <plan-path>#<N>`; the order is proven from the base branch by `ready`, and how a harness sequences runs is up to the harness. Phase 1 starts after the phase plan is merged (and, in an empty repo, after the bootstrap PR), no longer "after the PRD job card". A merged phase is not a releasable product; the plan's `MVP complete after:` line marks that.

## [0.7.1] - 2026-11-05

### Added
- `prd-writer` **pre-answered mode**: when the card body already carries a confirmed decision table, skip discovery and the confirmation wait and generate `PRD.md` directly (`SKILL.md` + `rule.md`).
- Feature loop card paths: **Phased PRD** rule — a PRD with N phases becomes N `feature` parent cards, each with `parents=[previous phase card]`; each body cites only its PRD phase section (not implementation details, which go stale); a phase is done only when its PR is merged.

### Changed
- `job` path skips **pr-review and UAT only** — no longer merge. After ship the card stays open until the human merges its PR; the parent then verifies `MERGED`, syncs the base branch, removes the worktree and branches, and only then completes, so cards with `parents=[job card]` release on merge. Applied to the card-paths job row, the end-of-path rule, the shipping paragraph, and the PIVS mapping line.
- Onboarding checklist now ends with a commit: onboarding files are committed and pushed to the base branch as `docs: onboard project`, then `git config speckit.baseBranch <base>` and `git remote set-head origin -a` pin the base so `ready` resolves it instead of guessing on a repo with no `origin/HEAD`.
- Onboarding Spec Kit layout heading changed from "required for `feature` cards, skipped for `change`/`job`" to "required for all projects" — the layout is required with no path condition, and `ready` runs before `route`.
- Onboarding "After onboarding" now states that a card is done only after its PR is merged: `job` on merge, `feature` and `change` after UAT pass and merge.
- `speckit-orchestrate` aligned with the same rule: graph, job path sequence, Ship / UAT paragraph, Merge section, mermaid flow, and `rule.md` now park a job run at its open PR and complete only after the human merges, the parent verifies `MERGED`, syncs the base, and removes the worktree and branches.
- `speckit-orchestrate` UAT fail now loops back instead of halting: the parent records the findings and loops back on the same worktree, branch, and PR. Feature runs return to converge and change runs return to the change worker. The work then ships to the same PR, goes through pr-reviewer re-review, and returns to UAT. Each UAT round is numbered with a `ROUND` field. Applied to the mermaid flow (feature and change UAT-fail edges), the feature and change path UAT steps, and Ship / UAT outcome B.

## [0.7.0] - 2026-11-02

### Added
- Per-harness persistent model config for editor hosts: operator file `~/.config/ainative/harness-models.yaml` with sections `default`, `cursor`, `opencode`, and `claude` (primary + optional fallback per Reasoning / Validation / Worker).
- `SPECKIT_HARNESS` (`cursor`|`opencode`|`claude`|`hermes`) selects the active section; path override `SPECKIT_HARNESS_MODELS`. Hermes keeps its own profile `config.yaml` trees and does not read this file.

### Changed
- Spec Kit model resolution for Cursor / OpenCode / Claude Code: keywords → optional one-off `SPECKIT_*` env → harness-models section → `default` section → stop.
- Ready worker-backend resolution: after `SPECKIT_WORKER` and `git config speckit.worker`, read `worker.primary.provider` from the harness-models file before the hard `antigravity` default.
- Cursor Spec Kit rule no longer hard-pins Reasoning/Validation to a Task slug; it points at the `cursor` (then `default`) file section.

## [0.6.0] - 2026-10-31

### Added
- Claude Code CLI worker backend: third Spec Kit Worker backend `claude` (aliases `claude-code`, `anthropic`) beside Pi and Antigravity; default unset worker remains `antigravity`.
- `claude-harness`: new harness wrapper `claude-spawn.mjs` execs official Claude Code print mode (`claude -p`). Short jobs use CLI default text output; long jobs use `--output-format stream-json --verbose` and write raw events to `events.jsonl`.
- Unattended permissions: edit jobs pass `--permission-mode auto` (never `--dangerously-skip-permissions` or `--permission-mode bypassPermissions`); scout jobs pass `--permission-mode plan`. Never defaults `--bare` so project and user configurations load normally. Child stdin is ignored (`DEVNULL`).
- Run directory and status: writes `.agent/claude/<job-name>/<run-id>/{status.json,report.json,events.jsonl,stderr.log}` plus `latest.json`; reconstructs worker `STATUS: ok|stuck|blocked` for `report.json` without requiring parent to parse `events.jsonl`.
- Ready gate and selftest: Ready reports `WORKER: claude` and validates `claude` CLI on PATH and unattended auth evidence (`ANTHROPIC_API_KEY`, `CLAUDE_CODE_OAUTH_TOKEN`, `ANTHROPIC_AUTH_TOKEN`, `apiKeyHelper`, or `.credentials.json`) without invoking a model. Language Agent SDK packages are neither required nor checked.

## [0.5.1] - 2026-10-31

### Added
- Claude Code host skill linking: `link-host-skills.sh --claude` (and `--all`) symlinks AiNative agents into `~/.claude/skills/<name>` per [Claude Code skills](https://code.claude.com/docs/en/skills); readiness check notes missing Claude links.

## [0.5.0] - 2026-10-26

### Added
- Agentic Validation loop: feature-path live graph and dispatcher sequence updated to `converge(converged) → critic → tester → ship → pr-review → uat`.
- Validator compact reports: critic and PIVS tester add `LOOP_BACK: implement | plan | none`; implement-target failures route through converge, while plan-target or mixed failures park.
- Automatic PR review: `pr-reviewer` runs automatically as a loop state after Ship on feature and change paths; compact header with `VERDICT`, `CRITICAL_COUNT`, and `CRITICALS` routes Criticals back through converge (feature) or change worker (change) without a separate fix loop.
- Same-PR ship contract: subsequent ship passes on the same run reuse the existing PR URL and refresh walkthrough/evidence rather than opening a second PR; re-review runs with `--extra @<previous-review>.md`.
- Converge fingerprint extended to include validator IDs alongside sorted source-refs; validator IDs appear in task descriptions only, preserving spec/plan/constitution source-refs.
- Path isolation: change path remains tester-only (no critic, no LOOP_BACK, FINDINGS retry, no `tasks.md`); job path skips PR review and UAT.
- `keep-local` (alias `no-ship`) support: runs path validation then emits `SHIP: declined` and skips ship, automatic PR review, and UAT.

## [0.4.0] - 2026-10-26

### Changed
- Switch Antigravity worker runtime from Python SDK (`google.antigravity.Agent`) to official CLI headless `agy -p` invoked through `agy-spawn.py`.
- Edit jobs pass `--mode accept-edits --dangerously-skip-permissions`; scout jobs pass `--mode plan`. Child stdin is ignored (`DEVNULL`) and `--prompt-interactive` is omitted.
- Short jobs with wrapper `--print` use text stdout; long jobs use `--output-format stream-json` and persist raw CLI events to `events.jsonl`. Worker STATUS reconstructed from stream-json events or text stdout.
- Dual timeout enforcement when wrapper `--timeout` is set: maps to `agy --print-timeout {n}s` and sets wrapper SIGTERM then SIGKILL kill timer.
- Ready `worker-runtime` check for Antigravity now checks `agy` on PATH and successful `agy models`. The Python SDK is neither required nor checked.

## [0.3.1] - 2026-10-26

### Added
- `/handoff-speckit` command now lives in `.cursor/commands/` (was a local-only file) and is symlinked like the others.
- `/handoff-speckit` emits `keep-local` when the chat said not to ship, and lists unsettled questions under **Open decisions** for clarify to answer in its choice report. `skip` stays the default.

## [0.3.0] - 2026-10-26

### Added
- PIVS evidence bundle methodology: Plan test flows declare a proof type (UI = Playwright trace, video, and screenshots with Playwright commands only; API; CLI/job; logic); critic plan review **blocks** on orphan acceptance criteria, missing proof types, and UI proof without Playwright commands.
- Tester persists command-produced captures under `specs/<flow>/evidence/` and a single-table manifest at `specs/<flow>/evidence.md` (replaced on each run, FAIL still records every executed flow, full 40-char `HEAD` per row, API captures redact credentials/`Authorization`); tester compact report adds `EVIDENCE: <path>` without dropping PASS/FAIL.
- Validation layer: vendor-neutral PR CI re-run of `validation_commands` with Playwright capture and workflow-artifact uploads (GitHub Actions example only), recommended `specs/*/evidence/` and `specs/*/evidence.md` ignores, secrets guidance, and an optional fail-before/pass-after check.
- Ship adds mandatory PR `## Evidence` beside `## Walkthrough` and `EVIDENCE: included|none` (walkthrough unchanged); pr-reviewer evidence audit maps **stale** and **claimed but unproven** onto the Critical merge gate (trouble ≥ 0.8, file:line, trigger) so they REQUEST CHANGES without a second blocker; re-review audits the new head.

## [0.2.3] - 2026-10-26

### Changed
- pr-reviewer merge gate: only Critical blocks; Warning and Suggestion never change the verdict; APPROVE is allowed and zero findings is a valid result.
- pr-reviewer scores: trouble sets severity (Critical at 0.8+); frequency only sorts.
- pr-reviewer scope: only lines the PR changes; pre-existing code is never Critical.
- pr-reviewer Phase 5: "try to break the change" with file:line, trigger, and observable effect; unsupported candidates are dropped.
- pr-reviewer Phase 1.5: blocking only for a bypassed safety layer or a broken documented rule.
- pr-reviewer Phase 2: adds a None rating; Phase 4 is skipped when nothing is Medium or High.
- pr-reviewer re-review: review only new commits, no repeated findings, accepted risks, Criticals only from round 3.
- pr-reviewer: merged `rules.md` into `rule.md`, the file name every agent folder uses.

## [0.2.2] - 2026-10-25

### Added
- Ready `worker-runtime` antigravity auth accepts an authenticated Antigravity CLI (`agy models`) via PATH or `~/.local/bin`, in addition to Gemini API key and Vertex env.

## [0.2.1] - 2026-10-24

### Changed
- Worker backend default is `antigravity` (was `pi`). Override with `SPECKIT_WORKER=pi` or `git config speckit.worker pi`.

## [0.2.0] - 2026-10-24

### Added
- Antigravity SDK worker harness (`docs/agents/antigravity-harness/`) with `agy-spawn.py`, host skill symlink, and `/antigravity-harness` command.
- Ready-stage `worker-runtime` check for the selected backend only (`SPECKIT_WORKER` / `speckit.worker`: `pi` or `antigravity`).

### Changed
- Speckit orchestrate resolves worker backend Pi vs Antigravity SDK instead of assuming Pi for every worker stage.

## [0.1.0] - 2026-10-19

### Changed

- Model selection: three roles (reasoning, worker, validation) replace Tier 0–3; one model per role; validation is first-class.

