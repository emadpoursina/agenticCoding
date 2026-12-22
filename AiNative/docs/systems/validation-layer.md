# Validation layer

Technical guide for the PIVSA **Validation** phase (`critic → tester`) — local, independent validation for agentic E2E testing. Methodology context: [agentic-coding.md](./agentic-coding.md). Live graph: [feature-loop.md](./feature-loop.md#pivsa-mapping) (`critic → tester → ship → pr-review → uat → adjust`). Agents: [critic](../agents/critic/) (evaluator) and [tester](../agents/tester/) (executors). Critic implementation review is required before tester; [pr-reviewer](../agents/pr-reviewer/) is an automatic loop state after Ship (evaluating architecture, risk, and evidence on the opened PR, not a second implementation critique that replaces critic).

By separating executor and evaluator roles behind deterministic quality gates, Validation bridges non-deterministic generative AI and strict software engineering requirements.

---

## Multi-agent workflow

Effective E2E testing in an agentic environment requires specialized task distribution. Following the principle of **separating agent memories**, each step carries fewer input tokens — lower latency, lower cost, and less context noise.

### Tester agent (executors)

The [tester](../agents/tester/) agent runs two sub-specialized passes. Do not combine them in one chat.

| Sub-role | Focus |
|----------|-------|
| **Unit tester** | Isolated component validation — write and debug unit tests for specific functional blocks |
| **System tester** | Full integration and E2E paths — interact with the local environment, validate networking and cross-component logic |

### Critic agent (evaluator)

The [critic](../agents/critic/) agent is the independent validation layer. It reviews executor output **without executing code**.

| Responsibility | What it checks |
|----------------|----------------|
| Logic critique | Non-conformant logic or strategic flaws in test scripts |
| Feedback iteration | Granular enhancement suggestions from the Observe phase |
| Requirement verification | Generated scripts align with the Plan artifact and architectural specs |
| Heuristic risk | Failure modes static analysis misses (see [Heuristic risk](#heuristic-risk-and-threat-modeling)) |

### Why separate roles

- **Memory optimization** — smaller context per step
- **Focused tasks** — each agent optimizes for one domain
- **Hallucination mitigation** — independent evaluation breaks self-reinforcing reasoning errors

### Model selection

Three fixed, universal profiles (Reasoning, Worker, Validation): [agentic-system.md](./agentic-system.md#2-model). Model resolution, primary/fallback policy, and configuration validation are defined there; this section only states what Validation independence requires.

Critic and tester are the **Validation** profile. Use a **different model** for Validation than for Reasoning or Worker when available. Same-model review inherits the same blind spots and reasoning patterns that produced the plan or code.

- Start critic and tester in a **new session** — this is mandatory. Do not continue the planning or implementation session.
- Select the Validation-profile model, distinct from the Reasoning and Worker models, when the active harness configuration makes one available.
- If a different model cannot be used because of harness limitations or available configuration, the workflow may proceed with the configured validator, but must explicitly report that model independence was not achieved.
- Keep critic and tester on the Validation model; loop back to Plan or Implementation only after switching back to the Reasoning/Worker model.
- Give Validation the relevant specification, plans, implementation changes, test results, and other necessary artifacts — not the implementer's private reasoning history.
- Require Validation to challenge correctness against requirements and evidence rather than merely confirm that the implementation looks reasonable.

A fresh session and a different model improve independence but do not guarantee it.

**Exception — the [plan-reviewer](../agents/plan-reviewer/) gate:** this runs at the end of the Plan phase, before Validation, and deliberately uses the **same** model as the planner — the Reasoning profile. It is a structured second pass that catches omissions and checklist misses (missing sections, untestable criteria, skipped discovery answers), not an independent adversarial review. Cross-model independence is still provided later by critic. Do not replace critic with plan-reviewer.

---

## Deterministic stack

Agents must be grounded in a **pinned, deterministic** environment so outputs are reproducible. Pin OS, runtime, and toolchain versions in the project repo (e.g. `Dockerfile`, `.nvmrc`, `mise.toml`).

### Quality gates

| Deterministic input | Expected output | Technical requirement |
|---------------------|-----------------|------------------------|
| Code structure and types | Language-standard conformity | Static analysis and mandatory type checks |
| Upstream definitions | Dependency resolution | Map all local code definitions the tests touch |
| Execution environment | Successful sandbox run | Run inside the pinned container or local dev shell |
| Schema compliance | Sanitized structured response | Validate agent output against expected JSON/schema before the next stage |

Projects choose their own stack. A reference implementation might pin Debian 12, a local API server for kernel communication, and workspace-local dependency lookup — document the chosen pins in project setup docs, not here.

---

## AI-assisted layer

The AI-assisted layer handles intent alignment and surfaces non-obvious failure modes through reflection and observation.

| Phase | Behavior |
|-------|----------|
| **Reflection** | Executor agents review their own output and iterate on self-feedback before handing to the critic |
| **Observation** | Compare outcomes against expected behavior on the Think → Act → Observe cycle |
| **Heuristic risk** | Critic surfaces risks traditional static analysis misses |

### Heuristic risk and threat modeling

One primary heuristic risk in E2E testing is **unauthorized background services** (daemon processes) that tamper with test artifacts or inject malicious links during a session. The critic must flag:

- Persistent processes in writable test directories
- File-structure tampering (e.g. injected URLs in document formats)
- Silent failures where a kernel crashes or times out without a standard exception

---

## Iterative verification loop

Validation runs until the Plan's test flows pass or the task loops back to Plan.

```mermaid
flowchart LR
  G[Generation] --> V[Verification]
  V --> C{Pass?}
  C -->|yes| E[Done]
  C -->|no| R[Critic correction]
  R --> G
```

1. **Generation** — unit/system tester writes test code from the action plan and networking requirements
2. **Verification** — execute in the local sandbox; capture results; watch for silent unhandled errors
3. **Correction** — critic analyzes the execution path; if the UI would show a generic fallback message, force re-evaluation of parsing logic to find the root cause

Loop-back rules: [critic rule.md](../agents/critic/rule.md), [tester rule.md](../agents/tester/rule.md).

---

## Intent-based test authoring (SDLC for agents)

| Step | Owner | Action |
|------|-------|--------|
| 1. Define requirements | Plan | Document scope, objectives, acceptance criteria, networking requirements |
| 2. Convert to action plan | Plan | Structured execution plan with validation layer section and test flows for critic/tester |
| 3. Write code/tests | Implementation + tester | Functional scripts in the target language |
| 4. Execute tests | tester | Run in pinned environment; capture performance and failure data |
| 5. Fix functional errors | Implementation | Address bugs found during verification |
| 6. Validate E2E | tester + critic | Final pass in end-to-end dev environment |

Steps 3–6 are the PIVSA Validation phase (`critic → tester`), required before Ship. [pr-reviewer](../agents/pr-reviewer/) is an automatic loop state after Ship on the feature path (reviewing architecture, risk, and evidence on the opened PR). Critic implementation review remains required before tester; keep-local runs critic and tester then declines ship and skips pr-review.

---

## Error handling and schema enforcement

Prevent functional errors from propagating through the pipeline.

### Explicit error handling

Capture and sanitize errors at the execution boundary. The Observe phase must check for exceptions that are swallowed in interactive sessions (e.g. `ValueError`, malformed document relationship warnings) and surface them to the critic.

### Schema enforcement

All agent outputs must conform to expected JSON (or project-defined) formats before passing to the next stage. Non-conformant responses trigger FAIL and Implement loop-back — not generic UI fallbacks.

### Bidirectional input/output validation

Validation is bidirectional: validate inputs before execution and outputs before handoff. For document or file pipelines, the critic checks file-structure integrity to ensure background threads have not tampered with test artifacts.

---

## Diamond testing model

AI-native authoring shifts cost from the traditional **testing pyramid** to the **diamond** model.

In traditional models, E2E tests are minimized because they are slow and expensive to maintain. Multi-agent systems reduce the cost and latency of E2E creation — E2E tests are now as cheap to produce as unit tests.

- **E2E elevation** — E2E becomes a primary tier, not a rare capstone
- **Rapid ROI** — immediate value in complex, evolving codebases where components must meet compliance before "done"

The validation layer is the final quality gate before Ship: every autonomous workflow must reach a deterministic, secure outcome.

---

## CI re-proof and evidence hygiene (enrolled projects)

**Requirement (CI-vendor-neutral):** enrolled projects' PR CI MUST re-execute the Plan's `validation_commands` (or the documented equivalent) on the PR head, enable Playwright trace, video, and screenshots where UI proof types apply, and publish bulky captures as **workflow artifacts** — never into git history. This is a documented expectation for enrolled repos; do not commit CI workflow files into those repos as part of this methodology, and do not treat GitHub Actions as the only allowed CI (it is the one example below).

```yaml
# .github/workflows/pr-validation.yml — example only (GitHub Actions), not a committed file
on: [pull_request]
jobs:
  validation:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pnpm install --frozen-lockfile
      - run: pnpm exec playwright test   # re-runs Plan validation_commands with UI capture on
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: evidence-captures        # named artifact referenced from PR ## Evidence
          path: test-results/
```

CI agreement with a tester PASS is **job success on the current PR head** — artifact bytes need not match the local bundle. A failed, skipped, or unfinished CI job for a PASS claim is claimed but unproven (see [pr-reviewer](../agents/pr-reviewer/)).

### Evidence hygiene

- Recommended enrolled-project ignores: `specs/*/evidence/` **and** `specs/*/evidence.md`. Evidence stays local/CI-only and is never committed.
- Bulky traces and videos belong in CI workflow artifacts or local `specs/<flow>/evidence/` directories, never in git history. PR `## Evidence` links (or the named workflow artifact) satisfy bulky-file pointers.
- API captures MUST redact credentials and `Authorization` tokens before they are written; UI traces and videos can contain secrets, so they stay local/CI-only.
- **Screenshots in PR `## Evidence` (split by repo visibility):** the parent determines the repo's visibility (`gh repo view --json visibility`). In a **private** repo, small PNG/JPEG screenshots (≤ 500 KB per image) may be inlined in PR `## Evidence` directly under the summary line only after the parent checks them for secrets. In a **public** repo, never inline screenshots; use CI artifact links only. Larger images and all traces and videos use CI artifact links.
- Orchestrator hygiene: restamp local manifest after push with the pushed commit SHA, re-running any HEAD-sensitive validation commands on the pushed SHA so captures match that head, leave the restamp uncommitted on disk, and publish that table in PR `## Evidence` without making a SHA-only follow-up commit (reuse the existing PR; do not invent a second PR).

### Optional fail-before / pass-after

When practical — not required for every project or every flow — run a new test flow against the merge-base commit and observe it fail, then confirm it passes on the feature branch. That shows the test measures the new behavior. Not a gate; adoption is optional.

---

## Related

| Topic | Location |
|-------|----------|
| PIV methodology | [agentic-coding.md](./agentic-coding.md) |
| Critic prompts | [critic/SKILL.md](../agents/critic/SKILL.md) |
| Tester prompts | [tester/SKILL.md](../agents/tester/SKILL.md) |
| Verification passes (critic) | [_skills/verification/SKILL.md](../agents/_skills/verification/SKILL.md) |
| Test execution (tester) | [_skills/test-execution/SKILL.md](../agents/_skills/test-execution/SKILL.md) |
| Agent handoff | [agent-handoff-template.md](./agent-handoff-template.md) |
