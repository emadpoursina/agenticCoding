# Learnings — AiNative

Append-only log of Adjust findings (ainative and harness). Evidence, not rules. Format: `docs/agents/adjust/rule.md`.

### 2026-12-24 — harness/harness:pi-harness/provider-errors-kill-launches
- card: zharfa/zharfa-prd-phase-8
- target: harness → harness:pi-harness
- evidence: card:zharfa/zharfa-prd-phase-8, report:worker launches (14 of 42 without a report)
- observation: 14 of 42 worker launches ended without a report (13 provider connection errors after the built-in retries ran out, 1 usage limit), with about 66 minutes spent in those launches; plan never returned a valid report in three launches and the run continued from the files on disk, and two failed implement launches left partial edits that the next launch had to detect.
- status: learning

### 2026-12-24 — ainative/skill:speckit-orchestrate/return-templates-omit-friction
- card: zharfa/zharfa-prd-phase-8
- target: ainative → skill:speckit-orchestrate
- evidence: card:zharfa/zharfa-prd-phase-8, report:all kinds (0 of 37 with FRICTION)
- observation: None of the 37 reports has a FRICTION line and none of the 42 worker prompts mentions one; the feature loop doc requires the line everywhere, but the orchestrator's return templates for route, implement, converge, tester and pr-reviewer omit it, while the feature-stage and critic templates include it and their reports lacked it too, so the template gap is not the whole cause.
- status: learning

### 2026-12-24 — ainative/doc:systems/feature-loop.md/main-path-first-run-by-tester
- card: zharfa/zharfa-prd-phase-8
- target: ainative → doc:systems/feature-loop.md
- evidence: card:zharfa/zharfa-prd-phase-8, report:converge, report:critic, report:tester, metric:loops.tester=2
- observation: The feature's main path was first run in tester run 1, where every attempt failed, after three converged verdicts and a critic PASS on its third and last allowed pass; the critic rule limits it to review without executing code.
- status: learning

### 2026-12-24 — ainative/skill:speckit-orchestrate/evidence-sha-stale-after-reship
- card: zharfa/zharfa-prd-phase-8
- target: ainative → skill:speckit-orchestrate
- evidence: card:zharfa/zharfa-prd-phase-8, report:tester, report:pr-review
- observation: After the PR fix was pushed, the re-review found evidence rows run on the fixed tree but still stamped with the earlier commit, although the ship step calls for restamping; the reviewer had to prove equivalence by comparing diffs.
- status: learning

### 2026-12-24 — harness/harness:pi-harness/usage-missing-from-report
- card: zharfa/zharfa-prd-phase-8
- target: harness → harness:pi-harness
- evidence: card:zharfa/zharfa-prd-phase-8, metric:tokens=unknown, metric:cost_usd=unknown
- observation: Token and cost metrics were recorded as unknown although the worker event streams hold usage for each message; the final report file has no usage field, while the harness skill names that file as the source.
- status: learning
