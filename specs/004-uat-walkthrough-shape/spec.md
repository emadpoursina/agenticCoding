# Feature Specification: Fixed-shape UAT walkthrough and slim PR Evidence

**Feature Branch**: `claude/uat-block-evidence-slim-abd5fe`

**Spec Directory**: `specs/004-uat-walkthrough-shape`

**Created**: 2026-12-21

**Status**: Draft

**Input**: User description: "Make the human UAT step on feature/change PRs fast and unambiguous by turning `## Walkthrough` into a fixed-shape UAT block and slimming `## Evidence`, without changing the UAT gate, merge ownership or evidence hygiene." Plus three changes from the v2 brief: (1) UAT block — placement first in the PR body, template, seven content rules, UAT park reply channel and grammar, same-PR refresh with "Changed since round n" and collapsed round history; (2) Evidence-lite — one-line summary above the unchanged manifest table in `<details>`; (3) split screenshot rule — private repos may inline small screenshots after a secrets check, public repos never.

## Clarifications

### Session 2026-12-21

- Q: When more than three human-judgment items exist, should "Must check" hold at most three and "Also needs your judgment" appear whenever any extras remain, rather than appearing only when the must-check count itself exceeds three? → A: Cap must-checks at 3; show "Also needs your judgment (<m>)" whenever m > 0 (more than three human-judgment items total); never label it "Optional".
- Q: Where in the PR body should small inlined screenshots appear: under the `## Evidence` summary line, inside `## Walkthrough`, or elsewhere? → A: Under the `## Evidence` summary line and above the collapsed table (private repos only, after the secrets check).
- Q: Should `speckit-orchestrate/SKILL.md` carry the seven content rules as an explicit numbered list 1–7? → A: Yes — numbered 1–7 matching the brief: human judgment, sources, 3-check cap/extras, head-SHA links regenerated each ship, plain language, UI/app preview/test account/expected screen with screenshot pointer, no task-list checkboxes.
- Q: Where exactly should `**Changed since round <n-1>:**` appear on a same-PR refresh, and should it be omitted on the first ship? → A: As the first line inside `### UAT — round <ROUND>`, directly under that heading and before "What changed for you"; omitted on round 1.
- Q: What size counts as a "small" PNG/JPEG screenshot that may be inlined in a private-repo PR? → A: At most 500 KB per image (PNG/JPEG only); larger images and all traces/videos use CI artifact links.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Human UAT on feature/change PRs is a fixed-shape block (Priority: P1)

An operator opening a shipped feature or change PR sees `## Walkthrough` as the first section of the PR body. It is a fixed-shape UAT block: the round, one plain sentence of what changed, at most three must-checks (each with a plain outcome, a head-SHA deep link, "You should see" and "Fail if"), any extra judgments under "Also needs your judgment", optional digs limited to items already proven in Evidence, and the reply grammar. The operator answers through the parent's UAT park message, never on the PR. On a same-PR refresh the block is regenerated for the new head, with "Changed since round n" and collapsed earlier-round history whenever `ROUND > 1`.

**Why this priority**: The current walkthrough is an open-ended reading list organized by file, re-asks machine checks, and has no pass/fail signal, so UAT is slow and ambiguous. Fixing its shape is the core value.

**Independent Test**: A tabletop read of `speckit-orchestrate/SKILL.md`, `feature-loop.md`, and a sample feature/change PR body shows the template, placement, content rules, reply channel, and refresh rule in one place, with `feature-loop.md` linking to it and job PRs unchanged.

**Acceptance Scenarios**:

1. **Given** a first ship of a feature or change PR, **When** the parent writes the PR body, **Then** `## Walkthrough` is the first section and contains `### UAT — round <ROUND>`, "What changed for you" in one plain sentence, "Must check (<k>)" (at most 3), "Also needs your judgment (<m>)" only when more than three human-judgment items exist (m > 0), "Optional dig", and "How to answer" with the reply grammar.
2. **Given** a must-check item, **When** it is written, **Then** it states a plain-word outcome, links `/blob/<head-sha>/<path>?plain=1#L<n>`, and has "You should see" and "Fail if" lines; every link points at the current head SHA and is regenerated on each ship.
3. **Given** the walkthrough content, **When** checks are chosen, **Then** every must-check is a human judgment (behavior, wording, scope, risk acceptance); mechanical facts (grep results, exit codes, link validity) are left to Evidence; checks come only from spec acceptance scenarios, plan test flows, `quickstart.md`, implement summary (on change PRs: the change report and the task description), or tester manifest; no check, expectation, or time estimate is invented.
4. **Given** a PR with more than three human-judgment items, **When** the block is written, **Then** at most three are must-checks, the rest appear under "Also needs your judgment" numbered continuing from the must-checks (k+1 … k+m) so `<check#>` can name any item in either list (never omitted, never called "Optional"), the ship `SUMMARY` signals the excess, and the PR is not re-split at ship time.
5. **Given** an "Optional dig" entry, **When** it is included, **Then** it links only to an item already proven by an Evidence row; the section may be empty.
6. **Given** the walkthrough text, **When** it is reviewed, **Then** it uses plain language with no internal IDs (`FR-*`, `SC-*`, `TF-*`, `US*`, `U*`), no shell commands, no "open file X and check A, B, C" lists, and no task-list checkboxes; UI/app changes include preview URL, seeded test account, and expected screen described in words.
7. **Given** a host PR template with `## Test plan → Manual`, **When** the body is filled, **Then** Manual says "See `## Walkthrough`." and the steps are not written twice; `## Evidence` stays the last section.
8. **Given** the operator's UAT answer, **When** it arrives, **Then** the only accepted channel is the reply to the parent's UAT park message (PR comments are not read as answers); the park message repeats PR URL, ROUND, "What changed for you", must-check titles and the titles of any "Also needs your judgment" extras, and the reply grammar; `UAT PASS` runs the existing Merge procedure unchanged; `UAT FAIL <check#>[,<check#>] — <note>` runs the existing loop-back with findings and `ROUND + 1`; any other reply gets one request for a pass/fail answer and the parent never guesses.
9. **Given** a same-PR refresh at a new head, **When** the PR body is updated, **Then** the block is rewritten for the new head with the current ROUND (it increments only on a UAT fail, so a refresh after pr-review stays in the same round) and every link regenerated; when `ROUND > 1`, `**Changed since round <n-1>:**` appears as the first line inside `### UAT — round <ROUND>` (before "What changed for you") in 1–2 lines and earlier findings with their resolutions sit in one collapsed `<details><summary>Earlier rounds</summary>` at the end of `## Walkthrough`; no second PR is opened.
10. **Given** the documentation, **When** a reader looks for the UAT block, **Then** `speckit-orchestrate/SKILL.md` holds the only copy of the template and its seven numbered content rules (1–7; including placement and the Test plan → Manual pointer), and `feature-loop.md` `ship` and `uat` rows link to it instead of saying the policy is being refined.
11. **Given** a job PR (including a learn job), **When** it is shipped, **Then** it keeps today's walkthrough, gets no UAT block, and has no reply grammar; `SKILL.md` says so explicitly.
12. **Given** the existing contracts, **When** the docs change, **Then** `## Walkthrough` and `## Evidence` remain mandatory with unchanged heading names, Evidence never replaces Walkthrough, and a missing or invalid manifest still ships `## Walkthrough` with `EVIDENCE: none`.

---

### User Story 2 - `## Evidence` opens with a one-line summary (Priority: P2)

An operator (or pr-reviewer) scanning a PR sees a one-line Evidence summary — number of flows, short SHA, tester verdict, and non-zero-exit rows — before the unchanged manifest table, which is collapsed inside `<details>`. No new tooling or manifest columns are introduced.

**Why this priority**: The ~35-row table dominates the PR body; a summary line makes the outcome readable in seconds while keeping the full table auditable.

**Independent Test**: A tabletop check of `SKILL.md`'s Evidence shape and a sample PR body shows the summary line, the unchanged manifest table inside `<details>`, and the bulky-capture pointer; the open decision is verified against pr-reviewer's audit before the table placement is finalized.

**Acceptance Scenarios**:

1. **Given** a shipped feature or change PR with a valid manifest, **When** `## Evidence` is written, **Then** it starts with one summary line of the form `<N> flows at <short-sha> · tester <PASS|FAIL> · failed rows: <none | criterion names>`.
2. **Given** the summary line, **When** it is populated, **Then** it uses only what the manifest and tester verdict already contain (row count, SHA, verdict, rows with non-zero exit code listed by criterion text) and claims no per-row PASS/FAIL beyond that.
3. **Given** the manifest table, **When** it appears under the summary, **Then** the table content and columns are unchanged (`Acceptance criterion | Flow name | Command | Exit code | Artifact path(s) | Commit SHA`) and sit inside `<details><summary>Full evidence table (<N> rows)</summary>`, with a bulky-captures pointer (CI artifact name or URL) below.
4. **Given** the manifest is missing, empty, or invalid, **When** the PR is shipped, **Then** behavior is unchanged: `## Walkthrough` is still present, `## Evidence` is included — carrying one plain line saying no evidence manifest is attached, with no summary line and no table — and the ship report says `EVIDENCE: none`.
5. **Given** the open decision on `<details>`, **When** the plan is written, **Then** it verifies against `pr-reviewer/SKILL.md` and its prompts whether the evidence audit can still cite `file:line` on a table inside `<details>`; if it cannot, the plan keeps the table outside `<details>` while retaining the summary line and the rest of Evidence-lite.

---

### User Story 3 - One split screenshot rule across the docs (Priority: P3)

A reader finds the screenshot rule stated once in `validation-layer.md`: in private repos, small (≤ 500 KB per image) PNG/JPEG screenshots may be inlined in the PR after the parent checks them for secrets; in public repos they are never inlined and CI artifact links are used instead. `SKILL.md`, `_skills/test-execution/SKILL.md`, and FR-007 in `specs/001-pivs-evidence-bundle/spec.md` agree with it or point to it.

**Why this priority**: The docs currently contradict each other (SKILL.md inlines small screenshots while validation-layer and test-execution say local/CI-only). Change 1's rule 6 needs one settled answer.

**Independent Test**: A grep/tabletop read of the four documents shows the split rule stated once in `validation-layer.md` and the other three consistent with it, with no contradicting inline clause left behind.

**Acceptance Scenarios**:

1. **Given** a private-repo PR, **When** the parent inlines a small (≤ 500 KB) PNG/JPEG in the PR body, **Then** the docs allow it only after the parent checks the image for secrets.
2. **Given** a public-repo PR, **When** screenshots exist, **Then** the docs forbid inlining them and require CI artifact links only; the parent determines visibility from the repo.
3. **Given** the four docs, **When** the screenshot rule is read, **Then** `validation-layer.md` holds the single full statement, `speckit-orchestrate/SKILL.md` says "inline small screenshots only where validation-layer allows it", `_skills/test-execution/SKILL.md` points to it, and FR-007 in `specs/001-pivs-evidence-bundle/spec.md` reads "inline small screenshots where validation-layer allows (private repos only)".

---

### User Story 4 - Docs stay linked, scoped, and changelogged (Priority: P4)

The change is documentation-only across the listed files. Relative links still resolve, the changelog records the change under Unreleased, and no loop behavior or evidence contract changes.

**Why this priority**: Housekeeping that keeps the documentation set valid and the change bounded.

**Independent Test**: Run `node AiNative/scripts/check-doc-links.mjs` and diff the changed files against the in-scope list.

**Acceptance Scenarios**:

1. **Given** the completed doc edits, **When** `node AiNative/scripts/check-doc-links.mjs` runs, **Then** it passes.
2. **Given** the changelog, **When** it is read, **Then** `AiNative/CHANGELOG.md` has an entry under `## [Unreleased]` describing the fixed-shape UAT block, Evidence-lite, and the split screenshot rule.
3. **Given** the diff, **When** it is reviewed, **Then** edits are limited to `speckit-orchestrate/SKILL.md`, `feature-loop.md`, `validation-layer.md`, `_skills/test-execution/SKILL.md`, FR-007 wording in `specs/001-pivs-evidence-bundle/spec.md`, and `AiNative/CHANGELOG.md`; the UAT gate, Merge procedure, no-auto-merge, ROUND semantics, manifest columns, evidence gitignore, and job-path PR format are unchanged; no new scripts, CI jobs, or hosting are added.

---

### Edge Cases

- **More than 3 human-judgment items**: must-checks stay capped at 3; extras go under "Also needs your judgment (<m>)" shown whenever m > 0, numbered continuing from the must-checks (k+1 … k+m) so `<check#>` can name any item in either list (never omitted, never "Optional"); the ship `SUMMARY` signals the excess; no re-split at ship time.
- **Nothing already proven in Evidence**: "Optional dig" may be empty.
- **Operator replies outside the grammar, or comments on the PR**: PR comments are ignored; the parent asks once for a pass/fail answer and never guesses.
- **Same-PR refresh after round n**: links are regenerated to the new head SHA on every refresh; the heading keeps the current ROUND (it increments only on a UAT fail); when `ROUND > 1`, "Changed since round n" is added as the first line inside `### UAT — round <ROUND>` and earlier rounds collapse into one `<details>` block.
- **Manifest missing, empty, or invalid**: `## Walkthrough` stays, `## Evidence` stays with one plain line saying no evidence manifest is attached (no summary line, no table), `EVIDENCE: none`; no summary claims are fabricated.
- **Manifest with zero failed rows**: summary line reads `failed rows: none`; non-zero rows are listed by criterion text.
- **pr-reviewer cannot cite `file:line` inside `<details>`**: fallback is to keep the table outside `<details>`; plan must verify before deciding.
- **Public repo with screenshots**: never inline; CI artifact links only. **Private repo**: secrets check first, then small (≤ 500 KB) PNG/JPEG may be inlined in `## Evidence` under the summary line.
- **Job PR, including learn**: no UAT block, no reply grammar, today's walkthrough.
- **Change-path PR**: same UAT block as feature PRs.
- **Host template's `## Test plan → Manual`**: fill with "See `## Walkthrough`."; do not duplicate steps.
- **UI/app change**: include preview URL, seeded test account, and expected screen in words.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `speckit-orchestrate/SKILL.md` MUST be the single copy of the UAT block template, its seven content rules (numbered 1–7: human judgment; sources; 3-check cap/extras; head-SHA links; plain language; UI/app preview, test account, and expected screen with screenshot pointer; no task-list checkboxes), the placement rule (Walkthrough first, Evidence last, Test plan → Manual pointer), and the same-PR refresh rule; `feature-loop.md` `ship` and `uat` rows MUST link to it instead of saying the policy is being refined.
- **FR-002**: The UAT block MUST apply to feature and change PRs only; job PRs (including learn) MUST keep today's walkthrough with no UAT block and no reply grammar.
- **FR-003**: The block MUST contain `### UAT — round <ROUND>`, a one-sentence "What changed for you", "Must check (<k>)", "Also needs your judgment (<m>)" only when more than three human-judgment items exist (m > 0; must-checks capped at 3; extras numbered continuing from the must-checks so `<check#>` can name any item in either list), "Optional dig", and "How to answer" with the grammar `UAT PASS` / `UAT FAIL <check#>[,<check#>] — <note>`; the template's machine-checks line appears only when `EVIDENCE: included`, otherwise one plain line says no evidence manifest is attached.
- **FR-004**: Each check MUST have a plain-word outcome, a `/blob/<head-sha>/<path>?plain=1#L<n>` link regenerated on every ship, "You should see", and "Fail if"; the block MUST use plain language without internal IDs, shell commands, reading lists, or task-list checkboxes; UI/app changes MUST also state a preview URL, a seeded test account, and the expected screen in plain words, with screenshot handling per `validation-layer.md`.
- **FR-005**: Must-checks MUST be human judgments sourced only from spec acceptance scenarios, plan test flows, `quickstart.md`, implement summary (on change PRs: the change report and the task description), or tester manifest; mechanical facts stay in Evidence; no checks, expectations, or time estimates are invented.
- **FR-006**: Must-checks MUST be capped at 3; every other human-judgment item MUST appear under "Also needs your judgment (<m>)" with that section shown whenever m > 0 and numbered continuing from the must-checks (k+1 … k+m) so `<check#>` can name any item in either list (never omitted, never "Optional"); the ship `SUMMARY` MUST signal more than 3; "Optional dig" MUST hold only items already proven by an Evidence row.
- **FR-007**: UAT answers MUST be accepted only through the parent's UAT park channel, never PR comments; the park message MUST repeat PR URL, ROUND, "What changed for you", must-check titles and the titles of any "Also needs your judgment" extras, and the reply grammar; `UAT PASS` triggers the unchanged Merge procedure, `UAT FAIL …` the unchanged loop-back with `ROUND + 1`, and anything else gets one ask from the parent.
- **FR-008**: Same-PR refresh MUST rewrite the block for the new head with the current ROUND (it increments only on a UAT fail, so a refresh after pr-review stays in the same round) and regenerate every link; when `ROUND > 1` it MUST add `**Changed since round <n-1>:**` as the first line inside `### UAT — round <ROUND>` in 1–2 lines and keep earlier findings plus resolutions in one collapsed `<details><summary>Earlier rounds</summary>` at the end of `## Walkthrough`; when `ROUND` is 1, neither appears.
- **FR-009**: `## Evidence` MUST open with one summary line (`<N> flows at <short-sha> · tester <PASS|FAIL> · failed rows: <none | criterion names>`) derived only from manifest rows and the tester verdict, followed by any allowed inline screenshots directly under the summary line (see FR-011), the unchanged manifest table inside `<details><summary>Full evidence table (<N> rows)</summary>`, and the bulky-capture pointer.
- **FR-010**: The plan MUST verify against `pr-reviewer/SKILL.md` and its prompts whether the evidence audit can still cite `file:line` on a table inside `<details>`; if it cannot, the table stays outside `<details>`. Missing/invalid manifest behavior (`EVIDENCE: none`) MUST stay unchanged apart from the one plain line under `## Evidence` saying no evidence manifest is attached (no summary line, no table).
- **FR-011**: The split screenshot rule MUST be stated once in `validation-layer.md` (private repos: small (≤ 500 KB per image) PNG/JPEG may be inlined in `## Evidence` directly under the summary line after the parent checks them for secrets; public repos: never inline, CI artifact links only; parent determines visibility from the repo); `SKILL.md`, `_skills/test-execution/SKILL.md`, and FR-007 in `specs/001-pivs-evidence-bundle/spec.md` MUST agree with or point to it.
- **FR-012**: FR-007 and SC-005 of `specs/001-pivs-evidence-bundle/spec.md` MUST continue to hold: `## Walkthrough` and `## Evidence` both mandatory, heading names unchanged, Evidence never replacing Walkthrough.
- **FR-013**: `node AiNative/scripts/check-doc-links.mjs` MUST pass, and `AiNative/CHANGELOG.md` MUST have an entry under `## [Unreleased]`.
- **FR-014**: Scope MUST stay documentation-only across the listed files; the UAT gate, Merge procedure, no-auto-merge, ROUND semantics, manifest columns, evidence gitignore, and job-path PR format MUST NOT change; no new scripts, CI jobs, or hosting; the generated HTML evidence report stays deferred and any future manifest change goes through FR-003 / `contracts/evidence-manifest.md`, never a sidecar.

### Key Entities

- **UAT block**: Fixed-shape `## Walkthrough` content for feature/change PRs — round, what changed, must-checks, also-needs-judgment extras, optional dig, reply instructions.
- **UAT park message**: Parent's existing park message to the operator, carrying the compact block (round, what changed, the titles of both check lists) and reply grammar; the only accepted reply channel.
- **Evidence summary line**: One-line manifest-derived headline (row count, short SHA, tester verdict, non-zero-exit criterion names) above the collapsed table.
- **Round history**: Collapsed `<details>` list of earlier rounds' findings and resolutions plus the "Changed since round n" line on same-PR refresh, both present only when `ROUND > 1`.
- **Screenshot rule**: Single split statement in `validation-layer.md` (private inline after secrets check, ≤ 500 KB per image; public CI artifact links only).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A reader of a shipped feature/change PR can find, in the first section of the body, at most three must-checks (or extras clearly separated), each with outcome, link, "You should see", "Fail if", and the exact reply grammar.
- **SC-002**: A tabletop review finds exactly one copy of the UAT template and seven numbered rules (1–7, in `speckit-orchestrate/SKILL.md`); `feature-loop.md` `ship`/`uat` rows link to it and no longer say the policy is being refined.
- **SC-003**: A tabletop review confirms job PRs (including learn) are explicitly excluded from the UAT block and keep today's walkthrough.
- **SC-004**: A tabletop check of the UAT section confirms PR comments are not a reply channel, the grammar is exact, and any non-matching reply gets one ask with no guess.
- **SC-005**: `## Evidence` begins with the one-line summary (rows, SHA, verdict, non-zero-exit rows), any allowed inline screenshots sit under it, and the unchanged manifest table sits in `<details>` unless the plan's pr-reviewer verification requires it outside.
- **SC-006**: The split screenshot rule appears in full exactly once (`validation-layer.md`), and `SKILL.md`, `_skills/test-execution/SKILL.md`, and FR-007 agree with it.
- **SC-007**: FR-007 and SC-005 of `specs/001-pivs-evidence-bundle/spec.md` still hold: Walkthrough and Evidence both mandatory, heading names unchanged.
- **SC-008**: `node AiNative/scripts/check-doc-links.mjs` passes and `AiNative/CHANGELOG.md` has an Unreleased entry.
- **SC-009**: A diff check confirms edits stay within the six listed doc files plus this spec and no loop behavior, manifest column, gitignore rule, or job-path PR format changed.

## Assumptions

- **Skip is active**: no questions were put to the operator; the `2026-12-21` session answers in **Clarifications** were chosen by the recommended option, and no clarification markers remain.
- **Open decision deferred to plan**: whether pr-reviewer's evidence audit can cite `file:line` on a manifest table inside `<details>` is not resolved here. The plan MUST verify it against `AiNative/docs/agents/pr-reviewer/SKILL.md` and `prompts.md`; if it cannot, the table stays outside `<details>` (summary line and remaining Evidence-lite still apply).
- **Documentation-only**: the deliverable is doc edits to about six files; no scripts, CI, or hosting are created. "Feature/change/job PRs" refer to the existing feature-loop paths.
- **Line numbers move**: the brief's line numbers were read with local `docs/history-clean` edits present; implementation re-checks line numbers on the base branch (`main @ 264c1bb`).
- **Host template**: the host PR template's `## Test plan → Manual` is filled with "See `## Walkthrough`."; the repo has no `.github/` PR template and no script asserts PR heading order.
- **PR #8 rewrite**: optional and left to the operator; not required for this feature to be done.
- **Single-copy rule**: the template and its seven content rules live only in `speckit-orchestrate/SKILL.md`; other docs link to it rather than restate it.

## In Scope (file list)

- `AiNative/docs/agents/speckit-orchestrate/SKILL.md` — single copy of UAT template, seven rules, placement, Test plan pointer, Evidence-lite shape, reply channel/grammar, same-PR refresh, job-path exclusion.
- `AiNative/docs/systems/feature-loop.md` — `ship` and `uat` rows link to the SKILL.md section; remove "policy is being refined".
- `AiNative/docs/systems/validation-layer.md` — split screenshot rule stated once.
- `AiNative/docs/agents/_skills/test-execution/SKILL.md` — screenshot sentence points to `validation-layer.md`.
- `specs/001-pivs-evidence-bundle/spec.md` — FR-007 wording agrees with the split rule.
- `AiNative/CHANGELOG.md` — Unreleased entry.

## Out of Scope (explicit)

- Generated HTML evidence report (deferred; any future manifest change goes through FR-003 / `contracts/evidence-manifest.md`, never a sidecar).
- Any change to the UAT gate, Merge procedure, no-auto-merge, ROUND semantics, manifest columns, or evidence gitignore.
- New scripts, CI jobs, GitHub Pages, or other hosting.
- Job-path PR format.
- Rewriting PR #8 (optional, operator's call).
