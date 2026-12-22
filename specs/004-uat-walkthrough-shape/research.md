# Research: Fixed-shape UAT walkthrough and slim PR Evidence

**Feature**: `specs/004-uat-walkthrough-shape` (`FEATURE_DIR` from `.specify/feature.json`; branch `claude/uat-block-evidence-slim-abd5fe`)

**Base re-checked**: 2026-12-21 on `264c1bb` (clean worktree base; only `specs/004-uat-walkthrough-shape/` and `.specify/feature.json` untracked/modified). Every line number below was verified on this checkout, not copied from the brief (which was read with the unmerged `docs/history-clean` edits present).

**Documentation-only**: no runtime code, no new scripts, no CI jobs, no hosting. Six documentation files are edited; FR-014 keeps the diff inside those six.

## R-1 — Open decision: can pr-reviewer cite `file:line` on a table inside `<details>`?

**Decision**: **Yes — keep the manifest table inside `<details><summary>Full evidence table (<N> rows)</summary>`.** The fallback (table outside `<details>`) is not triggered.

**Evidence (read-only, current checkout)**:

| Question | Evidence (`file:line`) |
|---|---|
| Does the evidence audit accept an `## Evidence` table row as a `file:line` cite? | `AiNative/docs/agents/pr-reviewer/prompts.md:173` — “file:line is the manifest row or the PR `## Evidence` table row.” Duplicated in `AiNative/docs/agents/pr-reviewer/SKILL.md:99` — “`file:line` on the manifest row or PR `## Evidence` table”. |
| Is the manifest still the primary audited source? | `AiNative/docs/agents/pr-reviewer/prompts.md:156-157` — inputs are the Plan ACs and `specs/<flow>/evidence.md` from the working tree or attached CI artifacts (gitignored, not git history). `AiNative/docs/agents/pr-reviewer/SKILL.md:99` — “The bundle is gitignored — audit the working tree or attached CI artifacts, not `git show`.” |
| How does the reviewer read the PR body? | `AiNative/docs/agents/pr-reviewer/SKILL.md:66` — `--pr N` runs `gh pr diff N` and `gh pr view N` for title/body (raw Markdown body, not rendered HTML). |
| Does any pr-reviewer rule forbid HTML, `<details>`, or collapsed content? | `AiNative/docs/agents/pr-reviewer/prompts.md:149-185` evidence-audit prompt has no `<details>` or rendered-view requirement; `grep -rn '<details' AiNative/docs/agents/pr-reviewer` returns no hits. `AiNative/docs/agents/pr-reviewer/rule.md:18` only requires every finding to name `file:line`. |
| Any existing contract wording that changes? | `specs/001-pivs-evidence-bundle/contracts/evidence-audit.md:14-18` requires `file:line` on the manifest or PR `## Evidence` row; no placement constraint. |

**Rationale**: `<details>` is raw Markdown/HTML in the PR body and survives `gh pr view N` (`--json body` returns it verbatim). Collapsing only affects GitHub rendering, not body text or line numbering. Even if the PR body were unavailable, the working-tree manifest `specs/<flow>/evidence.md` is an explicit audit input (`prompts.md:156-157`) whose rows have ordinary file line numbers. No pr-reviewer file mentions `<details>` or rendered-only access, so the audit can still cite the manifest row or PR `## Evidence` table row.

**Alternatives considered**:
- **Keep the table outside `<details>`** (fallback in spec FR-010/US2 AC5): rejected because it adds ~35 rows back to the visible PR body and the audit has no dependency that requires it. Retained as the documented fallback only if pr-reviewer changes.
- **Link a sidecar / generated HTML report**: rejected (out of scope; deferred; manifest changes must go through FR-003 / `contracts/evidence-manifest.md`).

## R-2 — Single-copy placement

**Decision**: Put the only copy of the UAT block template, the seven numbered content rules, placement, same-PR refresh, reply channel/grammar, and the Evidence shape in `AiNative/docs/agents/speckit-orchestrate/SKILL.md` under `## Ship / UAT (parent only; job skips UAT)`, as two new subsections:

- `### UAT block (feature and change paths only)` (anchor `#uat-block-feature-and-change-paths-only`)
- `### Evidence shape`

Add `### UAT park and reply` above the existing post-`SHIP: ok` UAT-park paragraph (currently L764–777) or keep that paragraph under the new heading so the reply channel has one home. Other docs (`feature-loop.md`, `validation-layer.md`, `_skills/test-execution/SKILL.md`, `specs/001.../spec.md`) **link or point** to these sections instead of copying the template.

**Rationale**: Spec FR-001 requires SKILL.md to be the only copy; feature-loop rows must link instead of saying the policy is being refined; validation-layer states the screenshot rule once. Using a stable `###` heading gives `feature-loop.md` a deterministic relative link (`../agents/speckit-orchestrate/SKILL.md#uat-block-feature-and-change-paths-only`) that `check-doc-links.mjs` resolves (it validates the file path and strips the anchor).

**Alternatives considered**: Putting the template in `feature-loop.md` (would split ownership and duplicate) or copying the template into `validation-layer.md` (same duplication) — rejected.

## R-3 — Edit map and re-checked line numbers (base `264c1bb`)

| File | Section on this checkout (line numbers today) | Planned edit |
|---|---|---|
| `AiNative/docs/agents/speckit-orchestrate/SKILL.md` | `### Feature path` step 13 **UAT** L593–597; `### Change path` step 7 **UAT** L621 | Point to the UAT park channel/grammar and park-message content; keep PASS → Merge and FAIL → loop-back/`ROUND + 1` behavior unchanged. |
| same | `### Job path`: learn walkthrough L663; step 4 **Ship** L674–679 | State explicitly that job PRs (including learn) keep today's `## Walkthrough`, with no UAT block and no reply grammar; keep “read the finding” unchanged. |
| same | `## Ship / UAT (parent only; job skips UAT)` L687; pre-push guards L705–713; **Ship action** first ship L717–737 (walkthrough L722–727, Evidence L728–736); same-PR reuse L739–747 (refresh L744); compact report L749–762; UAT park L764–777; job/worker boundaries L779–785; Merge L787–810 (merge command L804) | Replace L722–727 walkthrough prose and L728–736 Evidence prose with pointers to the new `### UAT block (feature and change paths only)` and `### Evidence shape` subsections; insert both subsections after L762; update L744 refresh to reference same-PR refresh; add `### UAT park and reply` with channel/park message/grammar/ask-once. Do **not** change pre-push guards, ship/merge commands, Merge procedure, `ROUND` semantics, or job-path skip rules. |
| `AiNative/docs/systems/feature-loop.md` | `## Canonical state graph` L205–268; `ship` row L239; `uat` row L241; job-path paragraph L249–252; compact Ship L316–318 | Rewrite `ship` and `uat` row notes to link to `../agents/speckit-orchestrate/SKILL.md#uat-block-feature-and-change-paths-only`; remove “step-by-step human walkthrough” and “exact trigger/presentation policy is being refined”. Leave job path, compact reports, and UAT gate text unchanged. |
| `AiNative/docs/systems/validation-layer.md` | `## CI re-proof and evidence hygiene (enrolled projects)` L162; `### Evidence hygiene` L185–190; bullet L189 | Replace L189 with the full split screenshot rule (private: small ≤ 500 KB PNG/JPEG may be inlined in `## Evidence` directly under the summary line after a secrets check; public: never inline, CI artifact links only; parent determines visibility via `gh repo view --json visibility`). Keep traces/videos local/CI-only and keep L187–188, L190 unchanged. |
| `AiNative/docs/agents/_skills/test-execution/SKILL.md` | `## Evidence bundle` L61–73; bullet L71 | Replace the “screenshots stay local/CI-only” clause with a relative Markdown link to `../../../systems/validation-layer.md#evidence-hygiene` (text “validation-layer.md § Evidence hygiene”); keep API redaction and trace/video local/CI-only wording. |
| `specs/001-pivs-evidence-bundle/spec.md` | `## Functional Requirements` FR-007 L159; SC-005 L187; FR-003 L152; Assumptions small screenshots L199 | Edit **FR-007 only**: “inline small screenshots” → “inline small screenshots where validation-layer allows (private repos only)”. FR-007/SC-005 mandatory headings and manifest columns remain unchanged. |
| `AiNative/CHANGELOG.md` | `## [Unreleased]` L3–33; `### Changed` L29–32 | Add one bullet in `### Changed` (after L32) recording the fixed-shape UAT block, Evidence-lite summary/table-in-`<details>`, and split screenshot rule. No version bump. |

**Verification of non-constraints**: `AiNative/scripts/check-doc-links.mjs` only walks Markdown under `AiNative` and checks relative link paths (`:21-47`); it does not assert heading order. No `.github/` PR template exists in this checkout. Host template `~/.cursor/skills/pr-generate/template.md` has `## Test plan → Manual` (fill with `See ## Walkthrough.`). Not modified.

## R-4 — Content decisions carried from spec clarifications

- **Template shape**: `## Walkthrough` first section; `### UAT — round <ROUND>`; `What changed for you` one plain sentence; `Must check (<k>)` ≤ 3; `Also needs your judgment (<m>)` shown only when more than three human-judgment items exist (`m > 0`) and never labeled “Optional”; `Optional dig` links only Evidence-proven items (may be empty); `How to answer` says reply to the UAT park message, never on the PR, with grammar `UAT PASS` / `UAT FAIL <check#>[,<check#>] — <what you saw>`.
- **Same-PR refresh**: `**Changed since round <n-1>:**` is the first line inside `### UAT — round <ROUND>`, directly under the heading and before `What changed for you`, 1–2 lines, omitted on round 1. Earlier findings + resolutions collapse into one `<details><summary>Earlier rounds</summary>…</details>` at the end of `## Walkthrough`. Links regenerated at the new head SHA; no second PR.
- **Seven rules**: numbered 1–7 in SKILL.md (human judgment; sources; 3-check cap/extras; head-SHA links regenerated each ship; plain language; UI/app preview URL/seeded test account/expected screen with screenshot pointer; no task-list checkboxes). Exact wording in [contracts/uat-block.md](./contracts/uat-block.md).
- **Screenshot size**: small means **≤ 500 KB per image**, PNG/JPEG only; larger images and all traces/videos use CI artifact links. Placement when allowed: `## Evidence` directly under the summary line and above the collapsed table.
- **Evidence summary**: `<N> flows at <short-sha> · tester <PASS|FAIL> · failed rows: <none | criterion names>`, derived only from manifest rows and tester verdict; no per-row PASS/FAIL beyond that. Table content/columns unchanged.
- **Missing/empty/invalid manifest**: unchanged behavior — `## Walkthrough` and `## Evidence` both present, `EVIDENCE: none`, no fabricated summary.
- **Must-check sourcing**: only spec acceptance scenarios (`Then` → “You should see”; negation → “Fail if”), plan test flows, `quickstart.md`, implement summary, or tester manifest; no invented checks or time estimates.

## R-5 — Validation strategy

Documentation-only change, so proof is mechanical grep/link/diff checks plus tabletop reads:

1. `node AiNative/scripts/check-doc-links.mjs` from repo root (resolves relative links across AiNative docs; exits non-zero on any broken link).
2. Targeted `grep -n` / `grep -nF` assertions for the template, seven rules, reply grammar, Evidence summary shape, split screenshot rule, feature-loop links, and preserved headings (commands in [quickstart.md](./quickstart.md), mapped as TF-1–TF-8).
3. `git diff --name-only 264c1bb -- AiNative specs/001-pivs-evidence-bundle/spec.md` to prove the six-file scope, and a check that no `.mjs`/`.py`/`.sh`/`.github` files changed.
4. Tabletop read of the SKILL.md section and a sample PR body built from the template (first ship, same-PR refresh, job PR exclusion, private vs public screenshot path) as a logic flow.

No new scripts are added; the commands are run directly in the tester flow and recorded in the tester manifest.

## R-6 — Preserved contracts and scope guard

| Contract | Where verified (current lines) | Change allowed? |
|---|---|---|
| `## Walkthrough` mandatory; purpose unchanged; Evidence never replaces it | `specs/001-pivs-evidence-bundle/spec.md:159` (FR-007), `:187` (SC-005); `speckit-orchestrate/SKILL.md:722-736` | Keep mandatory; only shape/placement wording changes. Heading names unchanged. |
| Same-PR ship refreshes Walkthrough + Evidence, never a second PR | `SKILL.md:739-747`; `specs/002-agentic-validation/contracts/same-pr-ship.md:16-24` | Keep; add refresh details. |
| UAT pass = single merge approval at UAT park; Merge procedure unchanged | `SKILL.md:768-810`; `feature-loop.md:243-247` | Keep; no auto-merge or gate change. |
| Job path skips pr-review and UAT; learn walkthrough is “read the finding” | `SKILL.md:663`, `:674-679`, `:779-781`; `feature-loop.md:249-252` | Keep; add explicit no-UAT-block/no-grammar line. |
| Manifest schema fixed (`Acceptance criterion \| Flow name \| Command \| Exit code \| Artifact path(s) \| Commit SHA`) | `specs/001-pivs-evidence-bundle/contracts/evidence-manifest.md:16`; `_skills/test-execution/SKILL.md:66`; `SKILL.md:730-731` | Columns/content unchanged; wrapped in `<details>` only. |
| Evidence gitignored, never committed; screenshot hygiene | `validation-layer.md:185-190`; `test-execution/SKILL.md:71` | Keep ignores; split screenshot rule only. |
| pr-reviewer evidence audit reads manifest/PR `## Evidence` table | `pr-reviewer/SKILL.md:90-100`; `pr-reviewer/prompts.md:149-185` | Unchanged (audit still has `file:line`; see R-1). |
| No new scripts, CI jobs, hosting; HTML report deferred | `specs/004-uat-walkthrough-shape/spec.md` Out of Scope | Enforced by diff check TF-8. |
