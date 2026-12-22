# Quickstart: validating the fixed-shape UAT block and slim PR Evidence docs

Runnable checks for the **documentation deliverable** (no application code, no new scripts). Run from the repository root of this worktree after implementation.

## Prerequisites

- Feature directory `specs/004-uat-walkthrough-shape` (from `.specify/feature.json`), branch `claude/uat-block-evidence-slim-abd5fe`, base `264c1bb` (`main`).
- `node`, `grep`, `awk`, `git`. No network or extra packages required.
- Implementation edits are in the working tree (or committed on the feature branch); the plan artifacts under `specs/004-uat-walkthrough-shape/` are expected and gitignored/untracked until the parent handles them.

## TF-1 — Single copy, placement, feature-loop links (AC-1, AC-3)

```bash
grep -R -n '^### UAT — round <ROUND>' AiNative/docs
grep -nE 'first section of the PR body|See ## Walkthrough\.|mandatory headings|Evidence never replaces the walkthrough' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -n 'uat-block-feature-and-change-paths-only' AiNative/docs/systems/feature-loop.md
grep -n 'being refined' AiNative/docs/systems/feature-loop.md
```

**Pass**:
- Exactly one `### UAT — round <ROUND>` hit across `AiNative/docs`, in `speckit-orchestrate/SKILL.md`.
- All four placement/mandatory strings present in `SKILL.md` (`## Walkthrough` first section of PR body, `See ## Walkthrough.` for Test plan → Manual, mandatory headings, Evidence never replaces the walkthrough).
- `feature-loop.md` has two anchor hits (`ship` and `uat` rows), both linking `../agents/speckit-orchestrate/SKILL.md#uat-block-feature-and-change-paths-only`.
- The `being refined` grep prints nothing (exit 1).

## TF-2 — Seven rules, sources, cap/extras, plain language (AC-2)

```bash
grep -nE '^[1-7]\. \*\*(A must-check is a human judgment|Sources only|Cap and extras|Links|Plain language|UI/app changes|No task-list checkboxes)\*\*' AiNative/docs/agents/speckit-orchestrate/SKILL.md | wc -l
grep -nE 'Then.*You should see|Fail if|at most 3 must-checks|m > 0|never call them|already proven by an Evidence row|ship .SUMMARY.|time estimates|regenerate every link on each ship|preview URL|seeded test account|expected screen|validation-layer allows it' AiNative/docs/agents/speckit-orchestrate/SKILL.md
sed -n '/^### UAT block (feature and change paths only)/,/^### Evidence shape/p' AiNative/docs/agents/speckit-orchestrate/SKILL.md | grep -nE '^- \[ \]|FR-[0-9]|SC-[0-9]|TF-[0-9]|\bUS[0-9]|\bU[0-9]'
```

**Pass**:
- First command prints `7` (all seven numbered rules, one each).
- Second command matches every required phrase (sources map Then → You should see and negation → Fail if; cap at 3; `m > 0`; never “Optional”; Optional dig only Evidence-proven; ship `SUMMARY` signal; no invented time estimates; links regenerated each ship; preview URL, seeded test account, expected screen, validation-layer screenshot pointer).
- Third command prints nothing (no literal internal IDs or task-list checkboxes in the UAT block section).
- Tabletop: read rule 3 — extras under “Also needs your judgment (<m>)” appear whenever more than three human-judgment items exist, are numbered continuing from the must-checks (`k+1` … `k+m`) so `<check#>` names items in both lists, are never omitted/called Optional, no re-split at ship time; the template's machine-checks line appears only when `EVIDENCE: included` (plain “no evidence manifest attached” line when `EVIDENCE: none`).

## TF-3 — Job PR exclusion (AC-4)

```bash
grep -nF 'Job PRs (including learn) keep today' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'no UAT block and no reply grammar' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'The PR `## Walkthrough` is: read the finding; the decision is already in it.' AiNative/docs/agents/speckit-orchestrate/SKILL.md
```

**Pass**: all three present; job path still states `MUST NOT run pr-reviewer; UAT is not a job-path stage` and the learn walkthrough text is unchanged.

## TF-4 — UAT reply channel, park message, grammar, routing (AC-5)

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

**Pass**: all present; only the reply to the parent's UAT park message is accepted; PR comments are ignored; park message repeats PR URL, `ROUND`, “What changed for you”, must-check titles and the titles of any “Also needs your judgment” extras, grammar; `UAT PASS` runs the existing Merge procedure unchanged (merge command intact); `UAT FAIL …` runs the existing loop-back with findings and `ROUND + 1`; any other reply gets one ask and the parent never guesses.

## TF-5 — Same-PR refresh and round history (AC-6)

```bash
grep -nF 'Changed since round <n-1>' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'first line inside' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'Earlier rounds' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'never open a second PR' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'regenerate every link on each ship' AiNative/docs/agents/speckit-orchestrate/SKILL.md
```

**Pass**: all present; `**Changed since round <n-1>:**` is the first line inside `### UAT — round <ROUND>` when `ROUND > 1`, directly under the heading and before “What changed for you”, 1–2 lines, and absent when `ROUND` is 1 (the heading always carries the current ROUND — it increments only on a UAT fail, so a refresh after pr-review stays in the same round, and every link is regenerated on every refresh); earlier findings + resolutions sit in one collapsed `<details><summary>Earlier rounds</summary>…</details>` at the end of `## Walkthrough` when `ROUND > 1`; never a second PR; links regenerated every ship.

## TF-6 — Evidence-lite, preserved headings, open decision (AC-7)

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

**Pass**:
- Summary line, no-per-row-claim rule, `<details><summary>Full evidence table (<N> rows)</summary>`, exact unchanged manifest header, bulky-captures pointer, `EVIDENCE: none` missing-manifest behavior, and “Evidence never replaces the walkthrough” all present in `SKILL.md`.
- `specs/001-pivs-evidence-bundle/spec.md` still has FR-007 and SC-005; headings `## Walkthrough`/`## Evidence` remain mandatory and unchanged.
- Research/plan record pr-reviewer `prompts.md:173` and `SKILL.md:99` evidence and the decision to keep the table inside `<details>` (no fallback needed).
- Tabletop: summary uses only manifest row count, short SHA, tester verdict, and non-zero-exit rows by criterion text; missing/invalid manifest keeps both headings, writes one plain line saying no evidence manifest is attached (no summary line, no table), and reports `EVIDENCE: none` without fabricating a summary.

## TF-7 — Split screenshot rule consistency (AC-8)

```bash
grep -nE 'In a \*\*private\*\* repo|In a \*\*public\*\* repo|≤ 500 KB per image|after the parent checks them for secrets|CI artifact links only|gh repo view --json visibility' AiNative/docs/systems/validation-layer.md
grep -nF 'inline small screenshots only where validation-layer allows it' AiNative/docs/agents/speckit-orchestrate/SKILL.md
grep -nF 'validation-layer.md § Evidence hygiene' AiNative/docs/agents/_skills/test-execution/SKILL.md
grep -nF 'inline small screenshots where validation-layer allows (private repos only)' specs/001-pivs-evidence-bundle/spec.md
grep -R -n '500 KB' AiNative/docs
grep -R -nE 'inline small PNG/JPEG screenshots that exist' AiNative/docs
```

**Pass**:
- `validation-layer.md` § Evidence hygiene contains the full split rule: parent determines visibility via `gh repo view --json visibility`; private repo small PNG/JPEG (≤ 500 KB per image) may be inlined in `## Evidence` directly under the summary line after a secrets check; public repo never inline, CI artifact links only; traces/videos/larger images CI artifact links.
- `SKILL.md` uses “inline small screenshots only where validation-layer allows it”.
- `_skills/test-execution/SKILL.md:71` points to `validation-layer.md § Evidence hygiene` and no longer says screenshots stay local/CI-only.
- FR-007 in `specs/001-pivs-evidence-bundle/spec.md` has the exact “where validation-layer allows (private repos only)” wording.
- `500 KB` appears exactly once across `AiNative/docs` (in `validation-layer.md`).
- The old `inline small PNG/JPEG screenshots that exist` phrase returns no hits.

## TF-8 — Links, changelog, scope diff, no behavior change (AC-9)

```bash
node AiNative/scripts/check-doc-links.mjs
git diff --name-only 264c1bb -- AiNative specs/001-pivs-evidence-bundle/spec.md | sort
git diff --name-only 264c1bb -- '*.mjs' '*.py' '*.sh' .github
git status --porcelain -- '*.mjs' '*.py' '*.sh' .github AiNative | grep '^??'
git diff 264c1bb -- specs/001-pivs-evidence-bundle/spec.md | grep -E '^[+-][^+-]'
awk '/^## \[Unreleased\]/{f=1} /^## \[0.8.0\]/{f=0} f' AiNative/CHANGELOG.md | grep -nE 'UAT block|Evidence|screenshot'
```

**Pass**:
- `node AiNative/scripts/check-doc-links.mjs` prints `OK: all relative links resolve (...)` and exits 0.
- Changed-file list is exactly six files:

```text
AiNative/CHANGELOG.md
AiNative/docs/agents/_skills/test-execution/SKILL.md
AiNative/docs/agents/speckit-orchestrate/SKILL.md
AiNative/docs/systems/feature-loop.md
AiNative/docs/systems/validation-layer.md
specs/001-pivs-evidence-bundle/spec.md
```

- No `.mjs`, `.py`, `.sh`, or `.github` changes (empty output); no untracked new files under `AiNative` or script/CI extensions (`git status` grep empty); no new scripts/CI/hosting; `pr-reviewer` files untouched.
- `specs/001-pivs-evidence-bundle/spec.md` diff shows only the one FR-007 `-`/`+` line pair (no other lines in that file).
- The `## [Unreleased]` window contains a non-empty entry mentioning the fixed-shape UAT block, Evidence, and the split screenshot rule; no version bump.

## Tabletop: end-to-end PR body (logic)

1. **First ship (feature/change)**: `## Walkthrough` first with `### UAT — round 1`, one-sentence What changed, ≤ 3 Must checks (outcome + `/blob/<head-sha>/...#L<n>` link + You should see/Fail if), Optional dig, How to answer grammar; host `## Test plan → Manual` = `See ## Walkthrough.`; `## Evidence` last, starting with `<N> flows at <short-sha> · tester PASS · failed rows: none`, unchanged manifest table inside `<details><summary>Full evidence table (<N> rows)</summary>`, bulky-captures pointer; no task-list checkboxes.
2. **Same-PR refresh round 2** (after a round-1 UAT fail): new head links and `ROUND: 2`, `**Changed since round 1:**` first inside the round heading, one collapsed `<details><summary>Earlier rounds</summary>` at end of Walkthrough; same PR URL. A refresh within the same round (e.g. after pr-review, still `ROUND: 1`) regenerates the links but adds no “Changed since round” line and no round history.
3. **Four human-judgment items**: three must-checks, fourth under `Also needs your judgment (1)` (never Optional); ship `SUMMARY` signals the excess; no re-split.
4. **Operator reply**: PR comment ignored; malformed park reply → one ask, no guess; `UAT PASS` → existing Merge; `UAT FAIL 2 — <note>` → existing loop-back and `ROUND + 1`.
5. **No usable manifest**: `## Walkthrough` and `## Evidence` remain; `EVIDENCE: none`; no fabricated summary — `## Evidence` is one plain line saying no evidence manifest is attached.
6. **Screenshots**: private repo, ≤ 500 KB PNG/JPEG, secrets-checked → inline under summary line; public repo → CI artifact link only.
7. **Job PR (including learn)**: today's walkthrough, no UAT block, no reply grammar.

Expected outcome: a reader can verify SC-001–SC-009 mechanically and reproduce the PR-body shape from the single SKILL.md template.
