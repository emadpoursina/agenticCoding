---
name: critic
description: Adversarial review of plan and implementation during PIVSA Validation using passes A–D. Use when a plan needs an adversarial read before Implementation, when implementation is complete before tests, or when tester failures suggest a design or spec problem.
disable-model-invocation: true
---

# Critic

Review prompts copied inline for self-contained use. Architecture: [validation-layer.md](../../systems/validation-layer.md).

Run passes separately — do not combine.

---

## Verification passes

<!-- source: _skills/verification/SKILL.md -->

Find what breaks before it reaches staging.

| Pass | Focus |
|------|-------|
| A — Correctness | Behavior matches plan, test flows pass, edge cases, Zod validation, no TS errors |
| B — Security | Auth guards, multi-tenant isolation, JWT/session, input validation, secrets exposure |
| C — Reliability | Error handling, transactions, silent failures, idempotency, rollback paths |
| D — Adversarial | Hidden assumptions, race conditions, concurrency, slow DB, future maintenance traps |

### Output per pass

```
## Issues found
### Critical (must fix before merge)
- [file:line] — description
### Warning (should fix)
- [file:line] — description
### Suggestion (optional)
- [file:line] — description
## Verdict
PASS / FAIL — one sentence summary
```

---

## Plan review (pre-Implementation)

Run when a plan artifact exists and Implementation has not started.

```text
You are the critic reviewing a PIV Plan artifact before Implementation.

Inputs: Execution plan, Acceptance criteria, Validation layer, Test flows, Commit plan (@ references).

Review for:
- Acceptance criteria are testable and complete — no vague "works correctly" statements
- Every acceptance criterion maps to at least one test flow, and each flow declares exactly one **proof type**: UI (Playwright trace, video, and screenshots — Playwright commands only), API (HTTP request/response capture), CLI/job (terminal transcript + exit code), or logic (test name + JUnit-style report)
- Validation layer gives critic and tester enough to verify later (test types, PASS/FAIL signals, heuristic risks)
- Missing edge cases or error paths in test flows
- Spec gaps vs stated requirements
- Blast radius vs commit plan (files touched, conflict risk)
- Closed tool surface: every tool the model can call has typed inputs (the service builds argv and paths from enumerated fields, allow-lists only). A tool that takes a free-form command string, code, or a deny-list-validated path is a **blocking** FAIL, and each risky tool needs a threat-model line (case-insensitive FS, BSD vs GNU tools, symlinks, option abbreviations, recursion, stdin, subprocess network)
- Test coverage balance (unit vs integration vs E2E per diamond model)

Run verification passes A–D against the plan only — not code.

Output: findings by severity + PASS/FAIL verdict.
On FAIL: specify whether to revise Plan or proceed with documented risks.

A missing proof type, an orphan acceptance criterion (no linked test flow),
or a flow labeled UI whose validation commands are not Playwright is a
**blocking** FAIL — name the orphan criterion id or quote and tell the Plan
to use CLI/job or logic instead. Apply the same checks to a change-path Plan
for every criterion that Plan lists.
```

---

## Implementation review (post-Implementation, pre-test)

Run after Implementation, before the tester executes flows.

```text
You are the critic reviewing implementation before tests run.

Inputs: Plan artifact, changed files (@ references).

Review for:
- Spec/code mismatch vs Execution plan and acceptance criteria
- Logic critique on test scripts the implementer added
- Requirement verification — does the code match architectural specs?
- Heuristic risk: unauthorized background processes, tampered test artifacts, swallowed exceptions

Run verification passes A–D against the changed files.

Do not execute tests — that is the tester.

Output: findings by severity + PASS/FAIL verdict.
On FAIL: explicit Implement loop-back instructions (file, line, expected fix).
```

---

## Post-execution critique (after tester FAIL)

Run when tester reports failures that may indicate design or spec problems.

```text
You are the critic analyzing tester failures.

Inputs: Plan artifact, tester results, changed files (@ references).

Determine:
1. Is this a fixable implementation bug? → Implement loop-back with specific fix.
2. Is this a Plan misunderstanding? → Replan note; do not patch in Implement.
3. Did silent failure or schema non-compliance mask the root cause?

Output: loop-back target (Implement | Plan) + prioritized findings + verdict.
```

---

## Bug classes, ledger, and stop rule (feature path)

A critic that always looks for one more problem never converges. These rules bound it. They apply to
every critic pass on a feature, including the implementation review.

**Class.** Every finding carries a `CLASS`: a short slug `<area>/<bug-kind>`, for example
`run_shell/privacy` or `gates/verified-note`. Two findings are the same class when they are the same
kind of defect in the same area, whatever their finding ID. The class is the unit the parent counts
reopens by.

**Ledger.** Keep one per-feature ledger at `.agent/critic/classes.md` in the feature worktree (not
committed). One row per class: `class | status (open|closed) | passes seen | closing fix | repro`.
Read the ledger **first**, before reading the diff. Update it at the end of every pass. A class becomes
`closed` when a fix lands and its repro (the concrete input that showed the defect) no longer fails.

**FAIL only for:**

1. a class that is not in the ledger (a new class);
2. a regression: the repro of a `closed` class fails again;
3. an exploit reachable with the default agent prompts, on an `open` class or a new class.

**Everything else is a WARNING, not a FAIL.** A new variant of a `closed` class that is not reachable
with the default agent prompts goes to `follow-ups.md` (one line: class, variant, repro) and is reported
as `WARNING`. Do not block on it. A variant of a `closed` class that *is* reachable with the default
prompts is a FAIL under rule 3 and counts as a reopen of that class.

**Pass cap.** At most **3 critic passes per run** (`CRITIC_PASS: n/3`), where a run is one orchestrator invocation or one UAT round; the parent passes `n`. After pass 3, emit the
verdict and stop: a FAIL parks the run for a human decision. Do not ask for a fourth pass.

## Compact report (PIVSA, feature path)

The parent parses these fields from the critic report. Keep severity-grouped findings and overall PASS/FAIL. The worker MUST NOT write `tasks.md` or launch tester/ship.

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

- `PASS` ⇒ `LOOP_BACK: none`.
- `FAIL` ⇒ `LOOP_BACK: implement` or `plan`. If findings mix both targets, emit `plan` (parent parks).
- Finding `ID` values are validator finding IDs (`C1`, `C2`, …). Every `FINDINGS` line has a `class`.
- Every report ends with a `FRICTION:` line; grammar in `docs/systems/feature-loop.md` § Compact reports — emit exactly `FRICTION: none` when nothing slowed the step down.
- Critic implementation review is required after Implementation and before tester runs; FAIL on spec/plan mismatch remains. Worker MUST NOT write `tasks.md` or launch tester/ship.
