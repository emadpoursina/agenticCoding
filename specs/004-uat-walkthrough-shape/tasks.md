# Tasks: Fixed-shape UAT walkthrough and slim PR Evidence

**Input**: Design documents from `specs/004-uat-walkthrough-shape/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/, quickstart.md — all present.

**Tests**: Documentation-only; no application/unit tests are requested. `quickstart.md` (TF-1–TF-8 plus the tabletop PR-body read) is the mechanical validation script, run in Polish. Do not add scripts, frameworks, or CI jobs.

**Organization**: Tasks are grouped by user story (US1–US4). Edits stay inside the six files in spec **In Scope**. Apply edits by section heading/anchor, not pasted line numbers (plan line numbers are from base `264c1bb` and drift after the first edit). Do not edit `AiNative/docs/agents/pr-reviewer/*`, scripts, CI, `.github`, or manifest contracts. No commit, push, or PR tasks: shipping is not part of this work; workers never commit.

**Constitution**: `.specify/memory/constitution.md` is an unfilled template — the spec FRs are binding.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User story label (US1–US4) on story-phase tasks only
- Every task names its file path and section

## Path Conventions

- `AiNative/docs/agents/speckit-orchestrate/SKILL.md`
- `AiNative/docs/systems/feature-loop.md`
- `AiNative/docs/systems/validation-layer.md`
- `AiNative/docs/agents/_skills/test-execution/SKILL.md`
- `specs/001-pivs-evidence-bundle/spec.md`
- `AiNative/CHANGELOG.md`
- Feature contracts: `specs/004-uat-walkthrough-shape/contracts/uat-block.md`, `contracts/evidence-block.md`
- Validation: `specs/004-uat-walkthrough-shape/quickstart.md`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Lock the documentation-only scope and preserved contracts before editing.

- [X] T001 Confirm the scope guard in `specs/004-uat-walkthrough-shape/plan.md` § Scope guard: edits limited to the six files listed in `spec.md` In Scope (including `AiNative/CHANGELOG.md`); leave `AiNative/docs/agents/pr-reviewer/*`, `specs/001-pivs-evidence-bundle/contracts/*`, `AiNative/scripts/check-doc-links.mjs`, UAT gate, Merge procedure, no-auto-merge, `ROUND` semantics, manifest columns, evidence gitignore, and job-path PR format unchanged; no new scripts, CI, hosting, `.github` template, or commit/push/PR tasks.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Lock the single-copy anchors, exact heading names, and the resolved pr-reviewer `<details>` decision before any doc edit.

**⚠️ CRITICAL**: No user-story edit can begin until this check is complete.

- [X] T002 Desk-check `specs/004-uat-walkthrough-shape/contracts/uat-block.md` (Placement, Template, Seven content rules, Same-PR refresh, UAT park and reply channel, Pointing docs) and `contracts/evidence-block.md` (Evidence shape, Split screenshot rule, Pointing docs) as the verbatim source, and `research.md` R-1 (keep the manifest table inside `<details>`); fix the canonical anchors in `AiNative/docs/agents/speckit-orchestrate/SKILL.md` as `### UAT block (feature and change paths only)` (`#uat-block-feature-and-change-paths-only`) and `### Evidence shape` (`#evidence-shape`), and keep `## Walkthrough` and `## Evidence` mandatory with unchanged names (FR-012, SC-007).

---

## Phase 3: User Story 1 - Fixed-shape UAT block on feature/change PRs (Priority: P1) 🎯 MVP

**Goal**: `## Walkthrough` is the first PR-body section and a fixed-shape UAT block with the single copy of the template, seven numbered content rules, placement, same-PR refresh, and the park-message reply channel/grammar; `feature-loop.md` links to it; job PRs keep today's walkthrough.

**Independent Test**: Tabletop read of `SKILL.md` § `## Ship / UAT (parent only; job skips UAT)` + `feature-loop.md` § `## Canonical state graph` and quickstart TF-1–TF-5: one `### UAT — round <ROUND>`, 7 numbered rules, exact reply grammar, focused links, job exclusion, no template copy in `feature-loop.md`.

### Implementation for User Story 1

- [X] T003 [US1] In `AiNative/docs/agents/speckit-orchestrate/SKILL.md` § `## Ship / UAT (parent only; job skips UAT)`, add `### UAT block (feature and change paths only)` with the only copy of the placement rule (`## Walkthrough` first section of the PR body, `## Evidence` last, host-template sections between, `## Test plan → Manual` = `See ## Walkthrough.`, mandatory headings, `Evidence never replaces the walkthrough`), the template (`### UAT — round <ROUND>`, one-sentence `What changed for you`, `Must check (<k>)` ≤ 3 with plain outcome + `/blob/<head-sha>/<path>?plain=1#L<n>` link + `You should see`/`Fail if`, `Also needs your judgment (<m>)` only when `m > 0` and never called Optional, `Optional dig` only items already proven by an Evidence row, `How to answer` with `UAT PASS` / `UAT FAIL <check#>[,<check#>] — <note>`), the seven numbered content rules 1–7 exactly as in `contracts/uat-block.md` (`**A must-check is a human judgment**`, `**Sources only**`, `**Cap and extras**`, `**Links**`, `**Plain language**`, `**UI/app changes**`, `**No task-list checkboxes**`; include Then→You should see / negation→Fail if sources, no invented checks or time estimates, aim for at most 3 must-checks with extras never omitted/called Optional and a ship `SUMMARY` signal, regenerate every link on each ship, plain language with no internal IDs/shell commands/reading lists, preview URL + seeded test account + expected screen, `inline small screenshots only where validation-layer allows it`), and the same-PR refresh rule (`**Changed since round <n-1>:**` as the first line inside `### UAT — round <ROUND>` before `What changed for you`, 1–2 lines, omitted round 1; one collapsed `<details><summary>Earlier rounds</summary>` at the end of `## Walkthrough`; regenerate every link on each ship; never open a second PR); replace the first-ship `## Walkthrough` prose and same-PR refresh wording with pointers to `### UAT block (feature and change paths only)` while keeping `## Walkthrough` mandatory and required, not optional.
- [X] T004 [US1] In `AiNative/docs/agents/speckit-orchestrate/SKILL.md` § `## Ship / UAT (parent only; job skips UAT)`, add `### UAT park and reply` before the existing post-`SHIP: ok` UAT paragraph: the only accepted channel is the reply to the parent's UAT park message (`PR comments are not read as UAT answers`); the park message repeats PR URL, `ROUND`, `What changed for you`, must-check titles, and the reply grammar `UAT PASS` / `UAT FAIL <check#>[,<check#>] — <note>`; `UAT PASS` runs the existing Merge procedure unchanged (keep `gh pr merge <PR> --merge --match-head-commit <validated-sha>` intact); `UAT FAIL …` runs the existing loop-back with findings and `ROUND + 1`; any other reply gets `one request from the parent for a pass/fail answer` and the parent `never guesses`; keep the existing `ROUND: 1` traceability bullets. In the same file, point `### Feature path` step 13 UAT and `### Change path` step 7 UAT to `### UAT park and reply` without duplicating the template, and in `### Job path` step 4 Ship (and the `### UAT block` scope) state that job PRs (including learn) keep today's walkthrough, with `no UAT block and no reply grammar` (include the literal phrases `Job PRs (including learn) keep today` and `no UAT block and no reply grammar`), keeping `MUST NOT run pr-reviewer; UAT is not a job-path stage` and the learn-walkthrough sentence ``The PR `## Walkthrough` is: read the finding; the decision is already in it.`` intact on one line.
- [X] T005 [US1] In `AiNative/docs/systems/feature-loop.md` § `## Canonical state graph`, rewrite the `ship` and `uat` table rows to link `../agents/speckit-orchestrate/SKILL.md#uat-block-feature-and-change-paths-only` (per `contracts/uat-block.md` Pointing docs), remove `step-by-step human walkthrough` and `exact trigger/presentation policy is being refined`, and copy no template; leave the job path, compact Ship report, other rows, and UAT gate text unchanged.

**Checkpoint**: US1's single-copy UAT block, park reply channel, and feature-loop links are independently tabletop-testable via TF-1–TF-5.

---

## Phase 4: User Story 2 - `## Evidence` opens with a one-line summary (Priority: P2)

**Goal**: `## Evidence` opens with a manifest-derived one-line summary, keeps the unchanged manifest table inside `<details><summary>Full evidence table (<N> rows)</summary>`, points to bulky captures, and preserves missing-manifest behavior.

**Independent Test**: Tabletop read of `SKILL.md` § `### Evidence shape` plus quickstart TF-6: summary line, no per-row claims, unchanged table header inside `<details>`, bulky-captures pointer, `EVIDENCE: none` behavior, mandatory headings unchanged, and R-1 decision recorded.

### Implementation for User Story 2

- [X] T006 [US2] In `AiNative/docs/agents/speckit-orchestrate/SKILL.md` § `## Ship / UAT (parent only; job skips UAT)`, add `### Evidence shape` verbatim from `contracts/evidence-block.md`: summary line ``**<N> flows at `<short-sha>` · tester <PASS|FAIL> · failed rows: <none | criterion names>**`` derived only from manifest row count, short SHA, tester verdict, and non-zero-exit rows by criterion text, and it `claims no per-row PASS/FAIL beyond that`; inline small screenshots only where `validation-layer.md` allows it, directly under the summary line and above the collapsed table; unchanged six-column table `| Acceptance criterion | Flow name | Command | Exit code | Artifact path(s) | Commit SHA |` inside `<details><summary>Full evidence table (<N> rows)</summary>`; `Bulky captures: CI artifact` pointer below; missing, empty, or invalid manifest unchanged (`## Walkthrough` and `## Evidence` still included, `EVIDENCE: none`, no fabricated summary); `## Evidence` mandatory last, `## Walkthrough` mandatory, `Evidence never replaces the walkthrough`; keep Ship compact-report fields unchanged; record the resolved R-1 decision (table stays inside `<details>`; pr-reviewer cites the manifest row or PR `## Evidence` table row).
- [X] T007 [US2] In `AiNative/docs/agents/speckit-orchestrate/SKILL.md` § `## Ship / UAT (parent only; job skips UAT)`, replace the first-ship `## Evidence` prose and the same-PR refresh Evidence wording with pointers to `### Evidence shape`; keep `Do not wait for CI to finish before opening the PR`, restamp to the pushed SHA without a SHA-only commit, `EVIDENCE: included`/`EVIDENCE: none` semantics, and `EVIDENCE: none` on an unusable manifest.

**Checkpoint**: US2's Evidence shape and preserved heading contract are independently tabletop-testable via TF-6.

---

## Phase 5: User Story 3 - One split screenshot rule across the docs (Priority: P3)

**Goal**: The split screenshot rule is stated in full once in `validation-layer.md` § `### Evidence hygiene`; `SKILL.md`, `_skills/test-execution/SKILL.md`, and FR-007 in `specs/001-pivs-evidence-bundle/spec.md` agree with it or point to it.

**Independent Test**: Quickstart TF-7 grep/tabletop read of the four documents: `500 KB` appears once in `AiNative/docs`, the private/public split is complete in `validation-layer.md`, SKILL.md uses `inline small screenshots only where validation-layer allows it`, test-execution points to `validation-layer.md § Evidence hygiene`, FR-007 has the private-repos-only wording, and the old inline phrase is gone.

### Implementation for User Story 3

- [X] T008 [P] [US3] In `AiNative/docs/systems/validation-layer.md` § `### Evidence hygiene`, replace the API-captures bullet (L189) with the two bullets from `contracts/evidence-block.md` § Split screenshot rule: API redaction plus `UI traces and videos can contain secrets, so they stay local/CI-only.`; and ``**Screenshots in PR `## Evidence` (split by repo visibility):**`` with parent determines visibility via `gh repo view --json visibility`, `In a **private** repo` small PNG/JPEG screenshots (`≤ 500 KB per image`) may be inlined in PR `## Evidence` directly under the summary line `after the parent checks them for secrets`, `In a **public** repo` never inline and `CI artifact links only`, larger images and all traces/videos use CI artifact links; leave the recommended ignores, bulky traces/videos bullet, and orchestrator hygiene untouched; `500 KB` appears only here in `AiNative/docs`.
- [X] T009 [P] [US3] In `AiNative/docs/agents/_skills/test-execution/SKILL.md` § `## Evidence bundle`, keep API redaction and trace/video local/CI-only wording in the captures bullet, replace the blanket screenshots-stay-local/CI-only clause with a relative Markdown link to `../../../systems/validation-layer.md#evidence-hygiene` whose text is `validation-layer.md § Evidence hygiene`; no other edits; confirm `SKILL.md` already uses `inline small screenshots only where validation-layer allows it` (from T003/T006).
- [X] T010 [P] [US3] In `specs/001-pivs-evidence-bundle/spec.md` § `## Functional Requirements`, edit FR-007 only: replace `inline small screenshots` with `inline small screenshots where validation-layer allows (private repos only)`; leave SC-005 and every other line unchanged so the file diff is one `-`/`+` line pair.

**Checkpoint**: US3's split screenshot rule is consistent across the four docs and passes TF-7.

---

## Phase 6: User Story 4 - Docs stay linked, scoped, and changelogged (Priority: P4)

**Goal**: Relative links resolve, `AiNative/CHANGELOG.md` has an Unreleased entry, and the diff stays within the six in-scope files.

**Independent Test**: Run `node AiNative/scripts/check-doc-links.mjs` (exit 0) and the quickstart TF-8 diff/changelog checks.

### Implementation for User Story 4

- [X] T011 [US4] In `AiNative/CHANGELOG.md` § `## [Unreleased]` → `### Changed`, add one bullet after the existing Changed bullets describing the fixed-shape UAT block, Evidence-lite summary with the manifest table in `<details>`, and the split screenshot rule; mention `UAT block`, `Evidence`, and `screenshot`; no version bump or new release section.
- [X] T012 [US4] Run the validation in `specs/004-uat-walkthrough-shape/quickstart.md` § TF-8 plus `node AiNative/scripts/check-doc-links.mjs`: confirm `OK: all relative links resolve (...)` and exit 0; `git diff --name-only 264c1bb -- AiNative specs/001-pivs-evidence-bundle/spec.md` lists exactly the six in-scope files; no `.mjs`/`.py`/`.sh`/`.github` changes and no untracked additions under `AiNative`; `specs/001-pivs-evidence-bundle/spec.md` diff is only the FR-007 line pair; `AiNative/CHANGELOG.md` § `## [Unreleased]` window mentions UAT block, Evidence, and screenshot; fix only in-scope doc drift if any check fails.

**Checkpoint**: US4's links, changelog, and scope boundaries are independently verifiable via TF-8.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final cross-doc consistency and tabletop PR-body read over all stories.

- [X] T013 Run `specs/004-uat-walkthrough-shape/quickstart.md` § TF-1–TF-7 commands and the Tabletop PR-body read (all seven scenarios), checking `AiNative/docs/agents/speckit-orchestrate/SKILL.md` § `### UAT block (feature and change paths only)` / `### Evidence shape` / `### UAT park and reply`, `AiNative/docs/systems/feature-loop.md` § `## Canonical state graph`, `AiNative/docs/systems/validation-layer.md` § `### Evidence hygiene`, `AiNative/docs/agents/_skills/test-execution/SKILL.md` § `## Evidence bundle`, and `specs/001-pivs-evidence-bundle/spec.md` § `## Functional Requirements`: exactly one `### UAT — round <ROUND>` in `AiNative/docs`, 7 numbered rules, no internal IDs or task-list checkboxes in the UAT block section, exact park/grammar and Evidence summary strings, job PR (including learn) exclusion, `## Walkthrough` and `## Evidence` heading names unchanged and both mandatory, `500 KB` only in `validation-layer.md`, old `inline small PNG/JPEG screenshots that exist` phrase gone; fix only in-scope doc drift and re-run T012.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately.
- **Foundational (Phase 2)**: Depends on Setup completion — blocks all user stories.
- **User Stories (Phases 3–6)**: All depend on Foundational completion.
  - US1 (P1) → US2 (P2) → US3 (P3) → US4 (P4) in priority order.
  - US3's file edits are independent of US1/US2, but its final consistency check expects US1 rule 6 and US2 Evidence-shape pointer in `SKILL.md`.
- **Polish (Phase 7)**: Depends on all desired user stories being complete.

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational — no dependency on US2–US4; T005 links to the T003 anchor in `SKILL.md`.
- **User Story 2 (P2)**: Can start after Foundational — edits the same `SKILL.md` section as US1, so run after T003–T004; `### Evidence shape` also ends the TF-2 sed range.
- **User Story 3 (P3)**: Can start after Foundational — T008–T010 are independent files; consistency with `SKILL.md` needs US1/US2 wording present.
- **User Story 4 (P4)**: Can start after US1–US3 — T012 verifies all edits and links.

### Within Each User Story

- US1: T003 → T004 → T005 (T004 and T005 depend on T003's new section/anchor).
- US2: T006 → T007 (same file and section).
- US3: T008, T009, T010 can run in parallel (three different files).
- US4: T011 → T012 (check depends on all edits and the changelog).
- Polish: T013 after everything, then re-run T012 if any drift was fixed.

### Parallel Opportunities

- Only T008, T009, and T010 are marked `[P]`: different files, no dependency on each other.
- No other tasks are `[P]` because the remaining edits share `SKILL.md` or depend on anchors/changelog/validation results.

---

## Parallel Example: User Story 3

```bash
# After Foundational and the SKILL.md phrase from US1/US2:
Task: "T008 [US3] validation-layer.md § ### Evidence hygiene: replace L189 with the split screenshot rule"
Task: "T009 [US3] _skills/test-execution/SKILL.md § ## Evidence bundle: point to validation-layer.md § Evidence hygiene"
Task: "T010 [US3] specs/001-pivs-evidence-bundle/spec.md § ## Functional Requirements: update FR-007 wording"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001).
2. Complete Phase 2: Foundational (T002).
3. Complete Phase 3: US1 (T003–T005).
4. **STOP and VALIDATE**: run quickstart TF-1–TF-5 and the UAT-block tabletop checks.
5. Do not commit or open a PR; the parent handles ship.

### Incremental Delivery

1. Setup + Foundational → anchors and contracts locked.
2. US1 → fixed-shape UAT block, park reply channel, feature-loop links (validate TF-1–TF-5).
3. US2 → Evidence-lite shape and preserved titles (validate TF-6).
4. US3 → split screenshot rule across four docs (validate TF-7).
5. US4 → Unreleased changelog, links, and six-file scope diff (validate TF-8).
6. Polish → full quickstart TF-1–TF-8 + tabletop PR-body read; fix only in-scope drift.

### Parallel Team Strategy

With multiple writers: one writer finishes Setup + Foundational, then assigns US1 and US2 sequentially (same `SKILL.md`), while US3's three file edits can be split in parallel once the anchors exist. US4 and Polish wait for all edits.

---

## Notes

- `[P]` tasks = different files, no dependencies; `[Story]` label maps each story-phase task to US1–US4.
- Every task names its file path and section; apply by heading/anchor, not line number.
- No commit, push, merge, or PR tasks in this list; workers never commit.
- Keep the UAT template and seven rules only in `AiNative/docs/agents/speckit-orchestrate/SKILL.md`; keep the full split screenshot rule only in `AiNative/docs/systems/validation-layer.md`; link rather than restate.
- Do not add test files, scripts, CI jobs, hosting, or PR-template files; `quickstart.md` commands are the validation.
- Stop at any checkpoint to validate the story independently.

---

## Phase 8: Convergence

**Purpose**: Close the critic-pass gaps in the UAT block sections of `AiNative/docs/agents/speckit-orchestrate/SKILL.md` (first-ship bullet, refresh bullet, template, park message, Evidence shape). Line numbers below are anchors in the current file; re-check before editing.

- [X] T014 In `AiNative/docs/agents/speckit-orchestrate/SKILL.md` § `## Ship / UAT (parent only; job skips UAT)`, make the first-ship PR-body bullet (the `gh pr create` bullet, ~L724–729) path-conditional: feature/change PRs get the fixed-shape UAT block (placement, template, seven content rules, same-PR refresh), while job PRs (including learn) keep the original walkthrough wording that this edit deleted — step-by-step human instructions sourced from plan test flows, `quickstart.md`, and the implement summary (the learn line at ~L664 stays); keep the scope statements at ~L679 and ~L769 pointing at that restored text, and make the same-PR refresh bullet (~L747) apply the UAT-block/Evidence-shape rewrite to feature/change PRs only, with job PRs refreshing their original walkthrough per FR-002 (contradicts) [critic: C1]
- [X] T015 In `AiNative/docs/agents/speckit-orchestrate/SKILL.md` § `### UAT block (feature and change paths only)`, fix the same-PR refresh wording (~L799 and ~L811) to match unchanged ROUND semantics (ROUND increments only on a UAT fail, ~L859–860): rewrite the block using the **current** ROUND on every refresh; regenerate every `/blob/<head-sha>/…` link on every refresh; add `**Changed since round <n-1>:**` and the `<details><summary>Earlier rounds</summary>` history only when ROUND > 1 (a refresh after pr-review is within the same ROUND, so no new ROUND and no "Changed since round" line there); keep "omit on the first ship" consistent with that condition, per FR-008 (contradicts) [critic: C2]
- [X] T016 In `AiNative/docs/agents/speckit-orchestrate/SKILL.md` § `### UAT block (feature and change paths only)` template (~L796), make the `Machine checks are already proven in [Evidence](#evidence) — no need to re-run them.` line conditional: include it only when `EVIDENCE: included`; when `EVIDENCE: none` (change-path PRs have no manifest), replace it with one plain line stating that no evidence manifest is attached, per FR-009 (partial) [critic: C3]
- [X] T017 In `AiNative/docs/agents/speckit-orchestrate/SKILL.md` § `### UAT block (feature and change paths only)` template (~L787–788), number the `**Also needs your judgment (<m>):**` items continuing from the must-check numbering (k+1 … k+m) and state that `<check#>` in `UAT FAIL <check#>[,<check#>] — <note>` covers both lists (must-checks and extras); the reply grammar itself stays unchanged; adjust the note at ~L799 and rule 3 (`**Cap and extras**`) only as needed for consistency, per FR-007 (partial) [critic: C4]
- [X] T018 In `AiNative/docs/agents/speckit-orchestrate/SKILL.md` § `### UAT park and reply` (~L845), make the park message repeat the titles of the numbered `Also needs your judgment` extras alongside the must-check titles, so the operator can name any check in `UAT FAIL <check#>`, per FR-007 (partial)
- [X] T019 In `AiNative/docs/agents/speckit-orchestrate/SKILL.md` § `### UAT block (feature and change paths only)` rule 2 `**Sources only**` (~L804), clarify that for change PRs the "implement summary" source means the change report and task description, per FR-005 (partial)
- [X] T020 In `AiNative/docs/agents/speckit-orchestrate/SKILL.md` § `### Evidence shape` missing/empty/invalid-manifest bullet, state what goes under `## Evidence` when there is no manifest: one plain line saying no evidence manifest is attached (no fabricated summary, table omitted), per FR-009 (partial)
