# AiNative learnings log

Append-only. Format and rules: [adjust/rule.md](../docs/agents/adjust/rule.md#learnings-log-and-finding-keys).

### 2026-12-22 — ainative/skill:pr-reviewer/no-ci-evidence-fallback
- card: agenticcoding/004-adjust-stage
- target: ainative → skill:pr-reviewer
- evidence: card:agenticcoding/004-adjust-stage, report:pr-review(round 1)
- observation: The evidence audit asks for a successful CI re-run on the PR head or a documented equivalent, but does not say what counts as the equivalent in a repository with no CI.
- status: learning

### 2026-12-22 — ainative/skill:pr-reviewer/stale-loop-state-wording
- card: agenticcoding/004-adjust-stage
- target: ainative → skill:pr-reviewer
- evidence: card:agenticcoding/004-adjust-stage, report:pi/tasks
- observation: The pr-reviewer agent doc and the agent index still call pr-review an on-demand tool that is not a loop state, while the feature loop doc makes it a required automatic state.
- status: learning

### 2026-12-22 — ainative/skill:speckit-orchestrate/adjust-worktree-removal-trigger-undefined
- card: agenticcoding/004-adjust-stage
- target: ainative → skill:speckit-orchestrate
- evidence: card:agenticcoding/004-adjust-stage, report:critic(round 2, pass 3)
- observation: The Adjust worktree removal step is triggered by a PR or a local commit, so a no-findings run with no metrics stand-in has neither and no defined removal point.
- status: learning

### 2026-12-22 — ainative/skill:speckit-orchestrate/acceptance-checks-not-run-on-baseline
- card: agenticcoding/004-adjust-stage
- target: ainative → skill:speckit-orchestrate
- evidence: card:agenticcoding/004-adjust-stage, report:pi/analyze, report:pi/analyze2, report:pi/amend
- observation: Grep and changed-file acceptance checks written at planning time contradicted existing text or the planned edits, forcing repeated manual re-scoping.
- status: learning

### 2026-12-22 — harness/harness:antigravity-harness/model-id-rejected-between-rounds
- card: agenticcoding/004-adjust-stage
- target: harness → harness:antigravity-harness
- evidence: card:agenticcoding/004-adjust-stage, report:antigravity/converge(failed run 1312df), report:antigravity/converge(retry 69545f)
- observation: A model id accepted in the first round was rejected as unknown in the second, costing one failed dispatch before the parent retried with a current id.
- status: learning

### 2026-12-22 — harness/harness:pi-harness/report-omits-usage
- card: agenticcoding/004-adjust-stage
- target: harness → harness:pi-harness
- evidence: card:agenticcoding/004-adjust-stage, metric:tokens.total=unknown, metric:cost_usd=unknown, transcript:pi-event-logs
- observation: Pi event logs record token and cost usage on each finished message, but the spawn wrapper does not copy it into the run report that the adapter's session bundle names as the usage source, so card metrics show unknown totals.
- status: learning

### 2026-12-22 — harness/harness:antigravity-harness/report-omits-usage
- card: agenticcoding/004-adjust-stage
- target: harness → harness:antigravity-harness
- evidence: card:agenticcoding/004-adjust-stage, metric:tokens.total=unknown, metric:cost_usd=unknown, transcript:antigravity-event-logs
- observation: Antigravity event logs record token usage, without cost, in the final result, but the spawn wrapper does not copy it into the run report, so card metrics show unknown totals.
- status: learning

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

### 2026-12-24 — harness/harness:pi-harness/report-omits-usage
- card: zharfa/zharfa-prd-phase-8
- target: harness → harness:pi-harness
- evidence: card:zharfa/zharfa-prd-phase-8, metric:tokens=unknown, metric:cost_usd=unknown
- observation: Token and cost metrics were recorded as unknown although the worker event streams hold usage for each message; the final report file has no usage field, while the harness skill names that file as the source.
- status: learning
