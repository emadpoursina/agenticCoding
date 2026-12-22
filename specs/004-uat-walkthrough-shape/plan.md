# Implementation Plan: Fixed-shape UAT walkthrough and slim PR Evidence

**Branch**: `claude/uat-block-evidence-slim-abd5fe` | **Date**: 2026-12-21 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/004-uat-walkthrough-shape/spec.md` (`FEATURE_DIR` from `.specify/feature.json`; never inferred from git branch). Operator `skip` active; decisions recorded in spec **Clarifications** and v2 brief.

**Note**: Filled by `/speckit.plan`. Do not create `tasks.md` in this stage. Documentation-only: do not edit `AiNative/` during plan; no new scripts, CI jobs, hosting, or commits.

## Summary

Turn `## Walkthrough` on feature/change PRs into a fixed-shape UAT block and slim `## Evidence` without changing the UAT gate, merge ownership, or evidence hygiene. `AiNative/docs/agents/speckit-orchestrate/SKILL.md` becomes the only copy of the UAT template, seven numbered content rules, placement (Walkthrough first, Evidence last, Test plan → Manual pointer), same-PR refresh rule (Changed since round n, collapsed earlier rounds), and the only accepted reply channel (reply to the parent's UAT park message, grammar `UAT PASS` / `UAT FAIL <check#>[,<check#>] — <note>`; anything else asks once). `## Evidence` opens with a manifest-derived summary line above the unchanged manifest table collapsed in `<details>` (open decision verified: pr-reviewer can still cite the row), with inline screenshots (private repos only, ≤ 500 KB, after secrets check) under the summary line and a bulky-captures pointer below. The split screenshot rule is stated once in `validation-layer.md` and referenced by `SKILL.md`, `_skills/test-execution/SKILL.md`, and FR-007 in `specs/001-pivs-evidence-bundle/spec.md`. `feature-loop.md` `ship`/`uat` rows link to the SKILL.md section; job PRs (including learn) keep today's walkthrough. Six doc files change, plus changelog; no new tooling.

## Technical Context

**Language/Version**: Markdown documentation (AiNative methodology) and existing feature spec wording. No runtime/application code.

**Primary Dependencies**: None new. Reuses existing pr-reviewer docs as read-only evidence for the open decision; no edits to `AiNative/docs/agents/pr-reviewer/`.

**Storage**: N/A (documentation). PR body contract only; manifest `specs/<flow>/evidence.md` remains local/CI-only, unchanged schema.

**Testing**: Mechanical validation via [quickstart.md](./quickstart.md) commands (`grep`, `node AiNative/scripts/check-doc-links.mjs`, `git diff --name-only`) plus tabletop PR-body reads. Proof types for this feature: CLI/job and logic.

**Target Platform**: Spec Kit / speckit-orchestrate parent + GitHub PR body rendered by the host; feature/change/job paths as documented.

**Project Type**: Methodology documentation across orchestrate, feature-loop, validation-layer, test-execution, and a preserved `specs/001` contract line.

**Performance Goals**: N/A (docs); human UAT readability improved via fixed-shape block and one-line Evidence summary.

**Constraints**: Documentation-only (FR-014); no change to UAT gate, Merge procedure, no-auto-merge, `ROUND` semantics, manifest columns, evidence gitignore, or job-path PR format; no new scripts/CI/hosting; do not edit `AiNative/` in the plan stage; workers never commit.

**Scale/Scope**: 6 files edited (`speckit-orchestrate/SKILL.md`, `feature-loop.md`, `validation-layer.md`, `_skills/test-execution/SKILL.md`, `specs/001-pivs-evidence-bundle/spec.md`, `AiNative/CHANGELOG.md`) plus this feature's plan artifacts (no implementation code).

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

`.specify/memory/constitution.md` is an **unfilled template** (placeholder principles, no ratified version). No project-specific constitution gates apply. The spec FRs are the binding constraints.

| Gate | Status |
|---|---|
| TDD / library-first / CLI constitution examples | N/A — template not ratified; documentation-only deliverable |
| New dependencies / scripts / CI / hosting | Pass — none added; `check-doc-links.mjs` unchanged |
| Simplicity / single copy | Pass — template and seven rules live once in `speckit-orchestrate/SKILL.md`; other docs link |
| Workers ship / UAT gate / merge ownership | Pass — unchanged; parent-only Ship/UAT/Merge wording preserved |
| Scope | Pass — edits limited to the six listed files; pr-reviewer files read-only; HTML report deferred |

**Post-design re-check**: Pass. Entities are PR-body sections and doc links; contracts are Markdown strings; no runtime schema or new parser. Open decision resolved in Phase 0 (research R-1): keep the manifest table inside `<details>`.

## Project Structure

### Documentation (this feature)

```text
specs/004-uat-walkthrough-shape/
├── spec.md              # input feature spec
├── plan.md              # this file
├── research.md          # Phase 0: open decision, re-checked line map, decisions
├── data-model.md        # Phase 1: UAT block, park message, Evidence block, screenshot rule
├── quickstart.md        # Phase 1: runnable validation commands
├── contracts/
│   ├── uat-block.md     # template, 7 rules, placement, refresh, reply channel, pointing docs
│   └── evidence-block.md# Evidence-lite shape, preserved contracts, split screenshot rule
└── tasks.md             # /speckit.tasks — NOT created in plan stage
```

### Source (implementation targets — documentation only)

```text
AiNative/
├── CHANGELOG.md                                   # Unreleased entry (### Changed)
└── docs/
    ├── agents/
    │   ├── speckit-orchestrate/SKILL.md           # single copy: UAT block, rules, Evidence shape, reply channel, refresh
    │   └── _skills/test-execution/SKILL.md        # L71 points screenshot rule to validation-layer
    └── systems/
        ├── feature-loop.md                        # ship/uat rows link to SKILL.md UAT block
        └── validation-layer.md                    # single full split screenshot rule (Evidence hygiene)
specs/001-pivs-evidence-bundle/spec.md               # FR-007 wording only (L159)
```

**Structure Decision**: No new source directories, scripts, or CI files. Plan artifacts live under `specs/004-uat-walkthrough-shape/`; the six doc edits stay in existing files per spec In Scope.

## Open Decision — pr-reviewer evidence audit and `<details>` (resolved)

**Question**: Can pr-reviewer's evidence audit still cite `file:line` on a manifest table inside `<details>`? If not, keep the table outside `<details>`.

**Decision**: **Yes — keep the manifest table inside `<details><summary>Full evidence table (<N> rows)</summary>`.** The fallback is not triggered. Detailed evidence is in [research.md](./research.md) R-1.

| Evidence | `file:line` |
|---|---|
| Evidence audit cites the PR `## Evidence` table row (or manifest row): “file:line is the manifest row or the PR `## Evidence` table row.” | `AiNative/docs/agents/pr-reviewer/prompts.md:173`; also `AiNative/docs/agents/pr-reviewer/SKILL.md:99` |
| Manifest is an explicit audit input from the working tree or attached CI artifacts (gitignored, not git history) | `AiNative/docs/agents/pr-reviewer/prompts.md:156-157`; `SKILL.md:99` |
| PR body is read raw via `gh pr view N` for title/body | `AiNative/docs/agents/pr-reviewer/SKILL.md:66` |
| No pr-reviewer rule forbids `<details>` or requires rendered-only access; every finding names `file:line` | `AiNative/docs/agents/pr-reviewer/prompts.md:149-185` (no `<details>`; `grep -rn '<details' AiNative/docs/agents/pr-reviewer` → no hits); `rule.md:18` |
| Existing evidence-audit contract has no placement restriction | `specs/001-pivs-evidence-bundle/contracts/evidence-audit.md:14-18` |

**Rationale**: `<details>` is raw HTML/Markdown in the PR body, preserved verbatim by `gh pr view N` / `--json body`; collapsing changes GitHub rendering only, not body text or line numbering. The working-tree manifest `specs/<flow>/evidence.md` is always available with ordinary line numbers. Therefore the audit retains a valid `file:line` cite either way.

## Design

### Change 1 — UAT block (feature and change PRs only)

Canonical content to insert in `AiNative/docs/agents/speckit-orchestrate/SKILL.md`: see [contracts/uat-block.md](./contracts/uat-block.md).

1. **Single-copy subsection under `## Ship / UAT`**: add `### UAT block (feature and change paths only)` containing:
   - Scope: feature/change only; job PRs (including learn) keep today's walkthrough, no UAT block, no reply grammar.
   - Placement: `## Walkthrough` first section of PR body, `## Evidence` last; host-template sections in between; `## Test plan → Manual` filled with `See ## Walkthrough.`; mandatory headings unchanged; Evidence never replaces Walkthrough.
   - Template with `### UAT — round <ROUND>`, `**What changed for you:**`, `**Must check (<k>):**` (≤ 3, each with outcome, `/blob/<head-sha>/<path>?plain=1#L<n>` link, `You should see`, `Fail if`), `**Also needs your judgment (<m>):**` only when `m > 0` (more than three human-judgment items; never omitted, never “Optional”), `**Optional dig:**` (only Evidence-proven items; may be empty), `**How to answer:**` to park message with grammar `UAT PASS` / `UAT FAIL <check#>[,<check#>] — <what you saw>`.
   - Seven numbered content rules 1–7 verbatim (human judgment; sources; cap/extras + ship `SUMMARY` signal; head-SHA links regenerated each ship; plain language; UI/app preview URL/seeded test account/expected screen + screenshot pointer; no task-list checkboxes).
   - Same-PR refresh: rewrite for new head/new links/new `ROUND`; `**Changed since round <n-1>:**` first line inside `### UAT — round <ROUND>` before “What changed for you” (1–2 lines, omitted round 1); one collapsed `<details><summary>Earlier rounds</summary>…</details>` at end of `## Walkthrough`; never open a second PR.
2. **First-ship bullet (current L722–727)**: replace open-ended walkthrough prose with pointer to the UAT block subsection; keep host template mention, mandatory heading, and “required, not optional”.
3. **Same-PR reuse (current L739–747, refresh L744)**: point to same-PR refresh rule; keep same PR URL and no SHA-only follow-up commit.
4. **Add `### UAT park and reply`** before the existing post-`SHIP: ok` UAT paragraph (current L764–777): only accepted channel is the reply to the parent's UAT park message, never PR comments; park message repeats PR URL, `ROUND`, “What changed for you”, must-check titles, grammar; `UAT PASS` runs existing Merge unchanged; `UAT FAIL …` runs existing loop-back with findings and `ROUND + 1` unchanged; anything else gets one request for pass/fail and the parent never guesses. Preserve existing ROUND traceability bullets.
5. **Path step pointers**: feature step 13 UAT (L593–597) and change step 7 UAT (L621) point to the park channel/grammar section without duplicating the template.
6. **Job path**: keep learn walkthrough L663; append one line at step 4 ship (L674–679) and/or in UAT block scope that job PRs (including learn) keep today's walkthrough and get no UAT block/no reply grammar.
7. **`feature-loop.md` rows**: rewrite `ship` (L239) and `uat` (L241) notes to link `../agents/speckit-orchestrate/SKILL.md#uat-block-feature-and-change-paths-only`; remove “step-by-step human walkthrough” and “exact trigger/presentation policy is being refined”. No template copy.

### Change 2 — Evidence-lite

Canonical content in [contracts/evidence-block.md](./contracts/evidence-block.md).

1. **New `### Evidence shape` subsection in SKILL.md** (after compact report, before UAT park): summary line `<N> flows at <short-sha> · tester <PASS|FAIL> · failed rows: <none | criterion names>` (derived only from manifest row count, short SHA, tester verdict, non-zero-exit rows by criterion text; no per-row PASS/FAIL claims); screenshots allowed by validation-layer directly under summary line; unchanged six-column table inside `<details><summary>Full evidence table (<N> rows)</summary>`; bulky captures pointer below `</details>`; missing/empty/invalid manifest unchanged (`## Walkthrough` and `## Evidence` still present, `EVIDENCE: none`, no fabricated summary); both headings mandatory with unchanged names; Evidence never replaces Walkthrough.
2. **First-ship Evidence bullet (current L728–736)**: replace old inline-screenshot prose with pointer to `### Evidence shape`; keep restamp-to-pushed-SHA without SHA-only commit, don’t wait for CI, `EVIDENCE: none` on unusable manifest, and `EVIDENCE: included|none` semantics.
3. **Decision applied**: table stays inside `<details>` (see Open Decision above); no manifest columns/content change; no compact-report field change.

### Change 3 — split screenshot rule (stated once)

1. **`validation-layer.md` § Evidence hygiene (current L185–190, replace L189)**: split trace/video from screenshot handling; full rule once: parent determines visibility (`gh repo view --json visibility`); private repos may inline small PNG/JPEG screenshots (≤ 500 KB per image) in `## Evidence` directly under the summary line only after the parent checks them for secrets; public repos never inline, CI artifact links only; larger images and all traces/videos use CI artifact links. Leave L187–188, L190 unchanged.
2. **`SKILL.md`**: use phrase “inline small screenshots only where validation-layer allows it” (rule 6 and Evidence shape pointer); no size/public/private restatement.
3. **`_skills/test-execution/SKILL.md:71`**: keep API redaction and trace/video local/CI-only wording; replace blanket “screenshots stay local/CI-only” with a relative Markdown link (anchor `#evidence-hygiene`) to `../../../systems/validation-layer.md` with text “validation-layer.md § Evidence hygiene”.
4. **`specs/001-pivs-evidence-bundle/spec.md` FR-007 (L159)**: change “inline small screenshots” to “inline small screenshots where validation-layer allows (private repos only)”. Do not touch other lines; FR-007/SC-005 mandatory-heading semantics stay.
5. **`AiNative/CHANGELOG.md`**: add one bullet in `### Changed` under `## [Unreleased]` (after L32) covering UAT block, Evidence-lite, split screenshot rule; no version bump.

### Doc edit map (line numbers re-checked on `264c1bb`)

| File | Section on this checkout | Edit |
|---|---|---|
| `AiNative/docs/agents/speckit-orchestrate/SKILL.md` | Feature path step 13 UAT L593–597; Change path step 7 UAT L621; Job path learn walkthrough L663, step 4 Ship L674–679; `## Ship / UAT` L687; first ship L717–737 (Walkthrough L722–727, Evidence L728–736); same-PR reuse L739–747 (refresh L744); compact report L749–762; UAT park L764–777; job/worker boundaries L779–785; Merge L787–810 | Insert `### UAT block (feature and change paths only)`, `### Evidence shape`, `### UAT park and reply`; replace L722–736 and L744 prose with pointers; add park channel/grammar and job exclusion; do not alter Merge L787–810, merge command L804, pre-push guards L705–713, `ROUND` semantics, or compact-report fields. |
| `AiNative/docs/systems/feature-loop.md` | `## Canonical state graph` L205–268; `ship` L239; `uat` L241; job path L249–252; compact Ship L316–318 | Link rows L239/L241 to SKILL.md anchor; remove “step-by-step human walkthrough” and “policy is being refined”; leave job path, compact reports, UAT gate unchanged. |
| `AiNative/docs/systems/validation-layer.md` | `## CI re-proof and evidence hygiene (enrolled projects)` L162; `### Evidence hygiene` L185–190 (bullet L189) | Replace L189 with full split screenshot rule; leave L187–188, L190 unchanged. |
| `AiNative/docs/agents/_skills/test-execution/SKILL.md` | `## Evidence bundle` L61–73; bullet L71 | Replace blanket screenshot clause with pointer to validation-layer § Evidence hygiene; keep API redaction/trace/video wording. |
| `specs/001-pivs-evidence-bundle/spec.md` | FR-007 L159 | Change “inline small screenshots” to “inline small screenshots where validation-layer allows (private repos only)”; leave SC-005 L187 and all other lines unchanged. |
| `AiNative/CHANGELOG.md` | `## [Unreleased]` L3–33; `### Changed` L29–32 | Add one bullet after L32 describing fixed-shape UAT block, Evidence-lite, split screenshot rule; no version bump. |

**Not edited (read-only evidence)**: `AiNative/docs/agents/pr-reviewer/*` (R-1 evidence), `specs/001-pivs-evidence-bundle/contracts/*`, `specs/002-agentic-validation/contracts/same-pr-ship.md`, `AiNative/scripts/check-doc-links.mjs`. No `.github/` PR template exists; host `~/.cursor/skills/pr-generate/template.md` is not modified.

## Acceptance criteria

Done-conditions for this documentation deliverable:

| ID | Criterion | Spec |
|---|---|---|
| AC-1 | Feature/change PR body: `## Walkthrough` first section with fixed shape (`### UAT — round <ROUND>`, one-sentence “What changed for you”, `Must check (<k>)` ≤ 3 with outcome + `/blob/<head-sha>/<path>?plain=1#L<n>` link + “You should see”/“Fail if”, `Also needs your judgment (<m>)` only when m > 0, `Optional dig`, `How to answer` grammar), host `## Test plan → Manual` = `See ## Walkthrough.`, `## Evidence` last, no task-list checkboxes. | US1 AC1, AC2, AC7; FR-003, FR-004 |
| AC-2 | Seven numbered content rules 1–7 in SKILL.md only: human-judgment checks only; sources limited to spec acceptance scenarios/plan test flows/quickstart/implement summary/tester manifest (no invented checks or time estimates); cap 3 + extras never omitted/never “Optional” + ship `SUMMARY` signal; links regenerated each ship; plain language (no internal IDs/shell commands/reading lists); UI/app preview URL + seeded account + expected screen + screenshot pointer; no task-list checkboxes; `Optional dig` only Evidence-proven; >3 items not re-split at ship. | US1 AC3–AC6; FR-004, FR-005, FR-006 |
| AC-3 | Single copy in `speckit-orchestrate/SKILL.md`; `feature-loop.md` `ship`/`uat` rows link to it and no longer say policy is being refined; no template copy elsewhere. | US1 AC10; FR-001; SC-002 |
| AC-4 | Job PRs (including learn) keep today's walkthrough; explicitly no UAT block and no reply grammar. | US1 AC11; FR-002; SC-003 |
| AC-5 | Only reply channel is the parent's UAT park message (PR comments ignored); park message repeats PR URL, ROUND, What changed, must-check titles, grammar; `UAT PASS` runs existing Merge unchanged; `UAT FAIL <check#>[,<check#>] — <note>` runs existing loop-back with findings and `ROUND + 1`; anything else gets one ask and no guess. | US1 AC8; FR-007; SC-004 |
| AC-6 | Same-PR refresh: rewritten for new head (new links/ROUND), `**Changed since round <n-1>:**` first line inside round heading before What changed (1–2 lines, omitted round 1), one collapsed `<details><summary>Earlier rounds</summary>` at end of Walkthrough with findings + resolutions; no second PR. | US1 AC9; FR-008 |
| AC-7 | `## Evidence` opens with summary `<N> flows at <short-sha> · tester <PASS|FAIL> · failed rows: <none | criterion names>` derived only from manifest/verdict, no per-row claims; unchanged six-column manifest table inside `<details><summary>Full evidence table (<N> rows)</summary>` (decision R-1 verified: pr-reviewer can cite); bulky-captures pointer; missing/invalid manifest keeps Walkthrough + Evidence + `EVIDENCE: none`; Walkthrough and Evidence both mandatory, headings unchanged, Evidence never replaces Walkthrough. | US1 AC12; US2 AC1–AC5; FR-009, FR-010, FR-012; SC-005, SC-007 |
| AC-8 | Split screenshot rule stated once in `validation-layer.md` (private: ≤ 500 KB PNG/JPEG under summary line after secrets check; public: never inline, CI artifact links only; parent determines visibility); `SKILL.md` says “inline small screenshots only where validation-layer allows it”; `_skills/test-execution/SKILL.md` points to it; FR-007 agrees; no contradicting old clause. | US3 AC1–AC3; FR-011; SC-006 |
| AC-9 | `node AiNative/scripts/check-doc-links.mjs` passes; CHANGELOG Unreleased entry exists; diff limited to six listed files; UAT gate/Merge/no-auto-merge/ROUND semantics/manifest columns/evidence gitignore/job-path PR format unchanged; no new scripts/CI/hosting; HTML report stays deferred. | US4 AC1–AC3; FR-013, FR-014; SC-008, SC-009 |

## Validation layer

### Critic (post-implement doc review of this change)

| Check | Type | PASS signal | FAIL signal |
|---|---|---|---|
| Requirement coverage | Trace | FR-001–FR-014 addressed in the six files and contracts | Orphan FR, missing rule, or template copied outside SKILL.md |
| Single copy & links | Consistency | Template/7 rules only in SKILL.md; feature-loop rows link; no “being refined” | Duplicate template, dead/incorrect link, stale wording |
| Preserved contracts | Regression | Walkthrough/Evidence both mandatory, unchanged names; Merge/gate/ROUND/manifest columns/gitignore/job path unchanged | Evidence replaces Walkthrough, manifest columns or gate altered |
| Reply channel/grammar | Consistency | Park-message channel only, PR comments ignored, exact grammar, ask-once no guess | PR comments accepted, wrong grammar, parent guesses |
| Evidence shape | Consistency | Summary line derived only from manifest/verdict; table unchanged inside `<details>`; missing manifest path unchanged | New manifest columns/sidecar; fabricated claims; summary on invalid manifest |
| Screenshot split | Consistency | Full rule once in validation-layer; SKILL/test-exec/FR-007 agree; no old contradiction | Duplicate full rule or contradictory “local/CI-only screenshots” left |
| Scope | Guard | Diff only six listed files; no new scripts/CI/hosting; pr-reviewer files untouched | Extra files, script/CI change, HTML report added |

**Heuristic risks**: line numbers move after the first edits — apply edits by section heading/anchor, not by pasted line number; `check-doc-links.mjs` validates relative paths but not anchors, so match exact heading `### UAT block (feature and change paths only)`; do not accidentally reflow Merge/compact-report sections while inserting new subsections.

### Tester (this feature)

Documentation-only; no application test suite. **quickstart.md** is the executable CLI/job script; tabletop reads are logic.

| Flow | Role | PASS |
|---|---|---|
| QF-1 Single copy, placement, links | CLI/job | Quickstart TF-1 |
| QF-2 Rules, sources, cap/extras | CLI/job + logic | Quickstart TF-2 |
| QF-3 Job exclusion | CLI/job | Quickstart TF-3 |
| QF-4 Reply channel, park message, grammar | CLI/job | Quickstart TF-4 |
| QF-5 Same-PR refresh + round history | CLI/job | Quickstart TF-5 |
| QF-6 Evidence-lite, preserved headings, open decision | CLI/job + logic | Quickstart TF-6 |
| QF-7 Split screenshot rule consistency | CLI/job | Quickstart TF-7 |
| QF-8 Links, changelog, scope diff | CLI/job | Quickstart TF-8 |
| QF-9 Tabletop PR body | logic | Quickstart tabletop |

## Test flows (for later critic/tester of this feature)

All commands run from repo root on this worktree. Full expectations are in [quickstart.md](./quickstart.md).

### TF-1: Single copy, placement, and feature-loop links (AC-1, AC-3)

- **Maps to**: AC-1, AC-3; spec US1 AC1, AC7, AC10; FR-001, FR-003; SC-002
- **Proof type**: CLI/job
- **Role**: system
- **Steps / commands**:
```bash
grep -R -n '^### UAT — round <ROUND>' AiNative/docs
grep -nE 'first section of the PR body|See ## Walkthrough\.|mandatory headings|Evidence never replaces the walkthrough' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -n 'uat-block-feature-and-change-paths-only' AiNative/docs/systems/feature-loop.md
grep -n 'being refined' AiNative/docs/systems/feature-loop.md
```
- **Expected**: exactly one `### UAT — round <ROUND>` hit across `AiNative/docs`, in `speckit-orchestrate/SKILL.md`; all four placement/mandatory strings present; `feature-loop.md` has two anchor hits (`ship` and `uat` rows); final grep prints nothing (exit 1). No template copy in `feature-loop.md` or elsewhere.

### TF-2: Seven rules, sources, cap/extras, plain language (AC-2)

- **Maps to**: AC-2; spec US1 AC3–AC6; FR-004, FR-005, FR-006
- **Proof type**: CLI/job (plus tabletop read for source semantics)
- **Role**: system
- **Steps / commands**:
```bash
grep -nE '^[1-7]\. \*\*(A must-check is a human judgment|Sources only|Cap and extras|Links|Plain language|UI/app changes|No task-list checkboxes)\*\*' AiNative/docs/agents/speckit-orchestrate/SKILL.md | wc -l
grep -nE 'Then.*You should see|Fail if|at most 3 must-checks|m > 0|never call them|already proven by an Evidence row|ship .SUMMARY.|time estimates|regenerate every link on each ship|preview URL|seeded test account|expected screen|validation-layer allows it' AiNative/docs/agents/speckit-orchestrate/SKILL.md
sed -n '/^### UAT block (feature and change paths only)/,/^### Evidence shape/p' AiNative/docs/agents/speckit-orchestrate/SKILL.md | grep -nE '^- \[ \]|FR-[0-9]|SC-[0-9]|TF-[0-9]|\bUS[0-9]|\bU[0-9]'
```
- **Expected**: first prints `7`; second matches all required rule phrases; third prints no internal IDs or task-list checkboxes inside the UAT block section. Tabletop read confirms `Also needs your judgment` is conditioned on more than three human-judgment items (`m > 0`), never called Optional, and `Optional dig` allows only Evidence-proven items.

### TF-3: Job PR exclusion (AC-4)

- **Maps to**: AC-4; spec US1 AC11; FR-002; SC-003
- **Proof type**: CLI/job
- **Role**: system
- **Steps / commands**:
```bash
grep -nF 'Job PRs (including learn) keep today' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'no UAT block and no reply grammar' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'The PR `## Walkthrough` is: read the finding; the decision is already in it.' AiNative/docs/agents/speckit-orchestrate/SKILL.md
```
- **Expected**: all present; job path still says `MUST NOT run pr-reviewer; UAT is not a job-path stage` and learn walkthrough line is unchanged.

### TF-4: UAT reply channel, park message, grammar, routing (AC-5)

- **Maps to**: AC-5; spec US1 AC8; FR-007; SC-004
- **Proof type**: CLI/job
- **Role**: system
- **Steps / commands**:
```bash
grep -nF 'PR comments are not read as UAT answers' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'park message repeats PR URL' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'UAT PASS' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'UAT FAIL <check#>[,<check#>] — <note>' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'one request from the parent for a pass/fail answer' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'never guesses' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'ROUND: 1' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'ROUND + 1' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'gh pr merge <PR> --merge --match-head-commit <validated-sha>' AiNative/docs/agents/speckit-orchestrate/SKILL.md
```
- **Expected**: all present; only park-reply channel accepted; PR comments ignored; park message repeats PR URL/ROUND/What changed/must-check titles/grammar; PASS routes to unchanged Merge (command intact); FAIL routes to existing loop-back with `ROUND + 1`; other replies get one ask, no guess.

### TF-5: Same-PR refresh and round history (AC-6)

- **Maps to**: AC-6; spec US1 AC9; FR-008
- **Proof type**: CLI/job
- **Role**: system
- **Steps / commands**:
```bash
grep -nF 'Changed since round <n-1>' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'first line inside' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'Earlier rounds' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'never open a second PR' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'regenerate every link on each ship' AiNative/docs/agents/speckit-orchestrate/SKILL.md
```
- **Expected**: all present; refresh is located before What changed for you inside round heading, omitted round 1; collapsed `<details><summary>Earlier rounds</summary>` at end of Walkthrough; no second PR rule intact.

### TF-6: Evidence-lite, preserved headings, open decision (AC-7)

- **Maps to**: AC-7; spec US1 AC12, US2 AC1–AC5; FR-009, FR-010, FR-012; SC-005, SC-007
- **Proof type**: CLI/job (plus tabletop read for summary derivation)
- **Role**: system
- **Steps / commands**:
```bash
grep -nF '**<N> flows at `<short-sha>` · tester <PASS|FAIL> · failed rows: <none | criterion names>**' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'claims no per-row PASS/FAIL beyond that' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'Full evidence table (<N> rows)' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF '| Acceptance criterion | Flow name | Command | Exit code | Artifact path(s) | Commit SHA |' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'Bulky captures: CI artifact' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'EVIDENCE: none' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'Evidence never replaces the walkthrough' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nE '^- \*\*(FR-007|SC-005)\*\*' specs/001-pivs-evidence-bundle/spec.md
grep -nE 'keep the table inside|pr-reviewer/prompts\.md:173|pr-reviewer/SKILL\.md:99' specs/004-uat-walkthrough-shape/research.md specs/004-uat-walkthrough-shape/plan.md
```
- **Expected**: summary line, no-per-row claim rule, `<details><summary>Full evidence table (<N> rows)</summary>`, exact unchanged table header, bulky-captures pointer, `EVIDENCE: none`, and “Evidence never replaces the walkthrough” all present; `specs/001` FR-007 and SC-005 lines still present; research/plan record the pr-reviewer `file:line` evidence and decision to keep table inside `<details>`. Tabletop confirms summary uses only row count, short SHA, tester verdict, and non-zero-exit rows by criterion text; missing/invalid manifest behavior unchanged.

### TF-7: Split screenshot rule consistency (AC-8)

- **Maps to**: AC-8; spec US3 AC1–AC3; FR-011; SC-006
- **Proof type**: CLI/job
- **Role**: system
- **Steps / commands**:
```bash
grep -nE 'In a \*\*private\*\* repo|In a \*\*public\*\* repo|≤ 500 KB per image|after the parent checks them for secrets|CI artifact links only|gh repo view --json visibility' AiNative/docs/systems/validation-layer.md
grep -nF 'inline small screenshots only where validation-layer allows it' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'validation-layer.md § Evidence hygiene' AiNative/docs/agents/_skills/test-execution/SKILL.md
grep -nF 'inline small screenshots where validation-layer allows (private repos only)' specs/001-pivs-evidence-bundle/spec.md
grep -R -n '500 KB' AiNative/docs
grep -R -nE 'inline small PNG/JPEG screenshots that exist' AiNative/docs
```
- **Expected**: validation-layer has all split-rule clauses; SKILL.md uses the pointer phrase; test-execution points to validation-layer § Evidence hygiene; FR-007 has the exact private-repos-only wording; `500 KB` appears exactly once across `AiNative/docs` (validation-layer); old contradictory inline-screenshot phrase returns no hits.

### TF-8: Links, changelog, scope diff, no behavior change (AC-9)

- **Maps to**: AC-9; spec US4 AC1–AC3; FR-013, FR-014; SC-008, SC-009
- **Proof type**: CLI/job
- **Role**: system
- **Steps / commands**:
```bash
node AiNative/scripts/check-doc-links.mjs
git diff --name-only 264c1bb -- AiNative specs/001-pivs-evidence-bundle/spec.md | sort
git diff --name-only 264c1bb -- '*.mjs' '*.py' '*.sh' .github
git status --porcelain -- '*.mjs' '*.py' '*.sh' .github AiNative | grep '^??'
git diff 264c1bb -- specs/001-pivs-evidence-bundle/spec.md | grep -E '^[+-][^+-]'
awk '/^## \[Unreleased\]/{f=1} /^## \[0.8.0\]/{f=0} f' AiNative/CHANGELOG.md | grep -nE 'UAT block|Evidence|screenshot'
```
- **Expected**: `check-doc-links.mjs` outputs `OK: all relative links resolve (...)` and exits 0; changed file list is exactly:

```text
AiNative/CHANGELOG.md
AiNative/docs/agents/_skills/test-execution/SKILL.md
AiNative/docs/agents/speckit-orchestrate/SKILL.md
AiNative/docs/systems/feature-loop.md
AiNative/docs/systems/validation-layer.md
specs/001-pivs-evidence-bundle/spec.md
```

  no `.mjs`/`.py`/`.sh`/`.github` changes (empty output); no untracked new files under `AiNative` or script/CI extensions (status grep empty); the `specs/001` diff shows only the FR-007 `-`/`+` line pair; the Unreleased window has a non-empty entry mentioning the UAT block, Evidence, and screenshot rule.

### Tabletop (logic) — PR body walkthrough

1. Build a sample PR body from the SKILL.md template: `## Walkthrough` is first, `## Evidence` is last, `## Test plan → Manual` says `See ## Walkthrough.`, no task-list checkboxes.
2. Round 1 has no `Changed since round` line; round 2 adds `**Changed since round 1:**` first inside `### UAT — round 2` and one collapsed Earlier rounds block at end of Walkthrough.
3. With four human-judgment items: three must-checks, extra under `Also needs your judgment (1)`, ship `SUMMARY` signals the excess, no re-split.
4. Operator comments on PR → ignored; replies to park message with malformed text → one ask, no guess; `UAT PASS` → existing Merge; `UAT FAIL 2 — <note>` → existing loop-back, `ROUND + 1`.
5. Missing/invalid manifest → `## Walkthrough` and `## Evidence` present, `EVIDENCE: none`, no summary fabricated.
6. Private repo small screenshot → allowed under summary line after secrets check; public repo → link CI artifact only.
7. Job PR (including learn) → today's walkthrough, no UAT block, no reply grammar.

### Edge / error paths (documentation)

- More than 3 human-judgment items → cap 3, extras under “Also needs your judgment (<m>)”, never omitted, never “Optional” (TF-2, TF-5).
- Nothing proven in Evidence → “Optional dig” may be empty (TF-2).
- Reply outside grammar or PR comment → ignored/one ask, no guessing (TF-4).
- Manifest missing/empty/invalid → Walkthrough + Evidence stay, `EVIDENCE: none` (TF-6).
- pr-reviewer audit cites table inside `<details>` → verified possible, table stays inside (TF-6; research R-1).
- Public repo screenshots → never inline; private → secrets check then ≤ 500 KB PNG/JPEG allowed (TF-7).
- Job PR including learn → no UAT block/grammar (TF-3).

## Scope guard

- **Allowed edits**: exactly `AiNative/docs/agents/speckit-orchestrate/SKILL.md`, `AiNative/docs/systems/feature-loop.md`, `AiNative/docs/systems/validation-layer.md`, `AiNative/docs/agents/_skills/test-execution/SKILL.md`, `specs/001-pivs-evidence-bundle/spec.md` (FR-007 L159 only), `AiNative/CHANGELOG.md`.
- **Untouched behaviors/contracts**: UAT gate, Merge procedure, no-auto-merge, `ROUND` semantics, manifest columns/content, evidence gitignore, job-path PR format, compact-report fields, pr-reviewer prompts/skills, all scripts/CI/hosting, PR #8.
- **Deferred**: generated HTML evidence report; future manifest changes go through FR-003 / `contracts/evidence-manifest.md`, never a sidecar.
- **Workers do not commit**; if a commit is needed the parent ships one Conventional Commit such as `docs(loop): fixed-shape UAT block and slim PR evidence` (or the implement worker leaves the working-tree diff for parent Ship, per loop policy).

## ANALYZE

**yes** — the change cuts across six docs with one-copy template/link invariants, preserved FR-007/SC-005 contracts, and a pr-reviewer `<details>` decision; run `speckit.analyze` before implementation to catch duplicate wording, wrong line targets, or scope drift.

## Phase artifacts (plan stage)

| Artifact | Path |
|---|---|
| Research | [research.md](./research.md) |
| Data model | [data-model.md](./data-model.md) |
| Contracts | [contracts/uat-block.md](./contracts/uat-block.md), [contracts/evidence-block.md](./contracts/evidence-block.md) |
| Quickstart | [quickstart.md](./quickstart.md) |
