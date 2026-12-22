# Mastery Rubric & Progress Map

## 1. 0–5 Mastery Scale

| Level | Label | Operational Criteria |
|---|---|---|
| **0** | Unaware | Never encountered the concept or cannot frame the problem. |
| **1** | Recognizes Terms | Knows words exist; cannot trace or solve even a guided example. |
| **2** | Guided Follow | Follows an explanation or worked example with support; cannot reproduce solo. |
| **3** | Standard with Hints | Solves routine problems with small hints or catches partial steps. |
| **4** | Independent *(default target)* | Solves novel standard cases and explains *why* cleanly with zero hints. |
| **5** | Transfer & Critique *(exam/proof target)* | Handles extreme edge cases, spots subtle flaws, defends against counterarguments, and teaches cleanly without jargon. |

## 2. Earned-Level Verification Rules

These rules align mechanically with `scripts/review_scheduler.py` and `CONSTITUTION.md` Hard Invariant #2:

- **Promotion gate (`+1` max per milestone):** A subskill's `level` increases by 1 **only** when, since its `promotion_checkpoint` cursor in `independent_checks`:
  - There are **2 or more** passed checks (`passed: true`), **AND**
  - At least **1** of those passed checks has type `cold_recall` or `transfer`.
- **Valid check types:** `cold_recall`, `transfer`, `predict`, `diagnose`, `construct` (covers *derive*), `compress`, `integrative`.
- **Qualifying check types:** `cold_recall` and `transfer`.
- **Self-report never counts:** *"Oh I get it now"* or agreeing with the tutor's explanation is zero checks.
- **Direct explanation (`just tell me`) never counts:** Receiving an explanation resets nothing, grants zero passed checks, and requires a later fresh verification check.
- **Demotion on failure:** A failed review or failed misconception check (`passed: false`) **drops `level` by 1** (floored at 0) unless explicitly overridden with `--no-drop`, and resets SM-2 `repetitions` to 0 (`interval_days: 1`).

## 3. Final Integrative Assessment

A topic is **Mastered** only when all three hold:

1. Every non-skipped subskill has `level >= target_level`.
2. Every non-skipped subskill passes **at least one cold check** at `target_level` (logged with `type: integrative`, setting per-subskill `integrative_passed: true`).
3. The learner passes **one multi-subskill integrative problem** specifically designed to re-test previously logged misconceptions (setting top-level `integrative_passed: true`).

## 4. Visual Progress Map Format

Render inside a fenced code block after **every level change** or when the user runs `show progress`.

- Use **10-slot Unicode bars**: `█` (filled) and `░` (empty), **2 blocks per level** (Level 3 = `██████░░░░`).
- Formula: `overall = sum(levels of non-skipped subskills) / (5 * count of non-skipped subskills) * 100`.
- Mark skipped subskills with `[skipped]` and exclude them from `overall`.

Example:

````text
Topic: Database Indexing (target: 4/5) | Framework: socratic | Integrative: pending
────────────────────────────────────────────────────────────────────────────────
btree-lookup-cost       ████████░░  4/5  (next: 2026-12-28)
composite-key-order     ██████░░░░  3/5  (next: 2026-12-23) [DUE]
selectivity-and-scans   ████░░░░░░  2/5  (next: 2026-12-22) [DUE]
write-amplification     ░░░░░░░░░░  0/5  (unseen)
covering-indexes        ----------  ---  [skipped]
────────────────────────────────────────────────────────────────────────────────
Overall: 45% (9/20) | Errors: R=1 C=2 E=1 | Misconceptions: 1 open
````
