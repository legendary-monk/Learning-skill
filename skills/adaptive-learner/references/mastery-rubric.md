# Mastery Rubric & Progress Map

## 1. Mastery Scale

| Level | Label | The learner can... |
|---|---|---|
| **0** | Unaware | ...not yet recognize the concept or the problem. |
| **1** | Recognizes terms | ...recognize the vocabulary, but not follow a guided example. |
| **2** | Follows with guidance | ...follow a worked example with support, but not reproduce it alone. |
| **3** | Standard with hints | ...solve routine problems with small hints. |
| **4** | Independent *(default target)* | ...solve new standard problems without hints and explain why the method works. |
| **5** | Transfer and critique *(exam/proof target)* | ...handle edge cases, find subtle flaws, defend an answer, and teach the idea without jargon. |

## 2. Independent Checks

An **independent check** is one concrete task that the learner completes without hints and without a just-shown solution to copy. Judge the work itself, not the learner's confidence.

| Type | The learner must... | Qualifies for promotion? |
|---|---|---|
| `cold_recall` | retrieve the idea with no warm-up, after time or another topic | **Yes** |
| `transfer` | apply the idea in an unfamiliar context | **Yes** |
| `predict` | commit to an outcome before checking it | No |
| `diagnose` | find and explain a flaw | No |
| `construct` | build or derive code, a proof, or an argument | No |
| `compress` | state the mechanism briefly, without jargon | No |
| `integrative` | pass a final-assessment question (Section 4) | No |

These **never** count as a passed check: "I get it now", agreement with your explanation, an answer reached with hints, or an explanation given after `just tell me`.

## 3. Level Changes and Review Schedule

`scripts/review_scheduler.py` applies these rules. In stateless mode, apply them yourself.

- **Promotion:** raise the level by 1 when the subskill has **2 or more passed checks** since its last level change, including **at least one `cold_recall` or `transfer`**. `promotion_checkpoint` marks where that count starts.
- **Demotion:** a failed independent check lowers the level by 1, to a minimum of 0. Use `--no-drop` only when the failure does not reflect the learner's knowledge, such as a misread or faulty question.
- **After any level change:** set `promotion_checkpoint` to the number of recorded checks, so that old passes are not counted twice.
- **Completion flags:** a level below `target_level`, or a failed `integrative` check, clears `integrative_passed` for the subskill and the topic.

**Quality score (`--quality`).** A score of 3 or more is a pass. The defaults are 4 for a pass and 1 for a fail.

| Score | Meaning |
|---|---|
| 5 | Correct, quick, and complete |
| 4 | Correct after brief thought |
| 3 | Correct with real effort, but without hints |
| 2 | Close, or correct only after a hint |
| 1 | Wrong, or a misconception appeared |
| 0 | No answer |

**Schedule (SM-2).** For quality `q`, ease factor `EF`, and interval `I`:

- Pass: `I` is 1 day, then 6 days, then `round(I × EF)`. Add 1 to `repetitions`.
- Fail: `repetitions` is 0 and `I` is 1 day.
- **Early pass:** a pass before `next_review_date` changes nothing in the schedule. It is still recorded and still counts toward promotion. Only a pass on or after the due date lengthens the interval. A fail always counts.
- **Review pulled forward** by a misconception or a weak prerequisite: set `next_review_date` to tomorrow if it is later than that. If `repetitions` is above 0, subtract 1 and divide `I` by `EF` (round, minimum 1), so that the next pass restores the old interval instead of growing it.
- After every check, except an early pass: `EF = max(1.3, EF + 0.1 − (5 − q) × (0.08 + (5 − q) × 0.02))`. Calculate the new `I` with the old `EF`.
- `next_review_date` is today plus `I`.

## 4. Final Integrative Assessment

A topic is **mastered** only when all three conditions hold for the subskills that are not skipped:

1. Every subskill has `level >= target_level`.
2. Every subskill passes one cold question at that level. Record each with `--type integrative --passed true`. This sets the subskill's `integrative_passed`.
3. The learner solves **one problem that combines several subskills** and retests logged misconceptions. Record it against the most heavily tested subskill with `--type integrative --passed true --integrative-topic-passed`. This sets the topic's `integrative_passed`.

If the combined problem fails, record the failure against the subskill that broke, repair it, and repeat the conditions that no longer hold.

## 5. Progress Map

Show the map after every level change and on `show progress`. Put it in a fenced `text` block.

- Each bar has 10 slots. Fill 2 slots per level: Level 3 is `██████░░░░`.
- `overall = sum(levels) / (5 × number of subskills) × 100`. Leave out skipped subskills and mark them `[skipped]`.

```text
Topic: Database Indexing (target: 4/5) | Framework: socratic | Integrative: pending
──────────────────────────────────────────────────────────────────────────
btree-lookup-cost      ████████░░  4/5  (next: 2026-12-28)
composite-key-order    ██████░░░░  3/5  (next: 2026-12-23) [DUE]
selectivity-and-scans  ████░░░░░░  2/5  (next: 2026-12-22) [DUE]
write-amplification    ░░░░░░░░░░  0/5  (unseen)
covering-indexes       ----------  ---  [skipped]
──────────────────────────────────────────────────────────────────────────
Overall: 45% (9/20) | Active: 4 | Errors: R=1 C=2 E=1 | Misconceptions: 1 open
```
