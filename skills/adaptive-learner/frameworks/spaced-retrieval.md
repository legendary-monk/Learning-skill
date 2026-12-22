# Spaced Retrieval, Interleaving & Misconception Review

## Purpose & Entry/Exit Triggers

Use `spaced-retrieval` whenever subskills become due for review (`next_review_date ≤ today`), when preparing for a final integrative gate, or when unannounced retention checks are needed to verify durable mastery. Fluency immediately after instruction fades quickly; pulling a concept out of memory **cold**, mixed with look-alike alternatives, builds durable recall and real-world discrimination.

- **Enter when:** `due-reviews` returns one or more non-skipped overdue subskills (highest routing priority after placement!); periodic unannounced review is due during another framework; all non-skipped subskills reach `target_level` for integrative prep; or the learner says `switch to spaced-retrieval`.
- **Exit when:** due queue is cleared and learner resumes new progress ([socratic.md](socratic.md), [contrastive-transfer.md](contrastive-transfer.md)), or a failed review triggers level drop and targeted repair.

## Cross-Session Cold Recall Advisory

Although `scripts/review_scheduler.py` allows consecutive same-day `record-check` calls to advance SM-2 (`1d → 6d`) so automated verification stays deterministic, **real tutoring must prefer genuine cross-session cold recall** — ideally on a later calendar day, or at minimum after unrelated intervening topics and zero warm-up hints. Testing a concept 30 seconds after teaching it measures short-term working-memory echo, not durable retention. Never farm rapid same-day passes to inflate `level` or unlock a promotion gate early.

## Cold Retrieval vs. Recognition

- **Zero warm-up spoilers:** never name the theorem, algorithm, rule, or previous framework before asking the prompt. Avoid "Using Bayes' theorem..." or "Remember the leftmost-prefix rule...".
- **Ask for production, not selection:** prefer open recall ("Explain how you'd detect a cycle in a directed graph and why a plain visited set fails") over multiple choice or "Do you remember X?".
- **One focused question per turn:** obey Hard Invariant 1 in [CONSTITUTION.md](../CONSTITUTION.md).
- **No peeking hints on cold checks:** if the learner asks for a hint, record the retrieval accurately (hard pass `q=3` only if genuinely solved after minimal nudge, or failure `q=1`/`q=2` if they could not retrieve the core mechanism).

## Interleaved Discrimination Practice

Blocked practice (five identical problems in a row) lets learners succeed without ever deciding *which* tool fits. Interleave unlabeled look-alike items so discrimination is practiced before execution:

- **STEM / Exams:** Mix 3 unlabeled integrals requiring choosing *u-substitution* vs. *integration by parts* vs. *partial fractions* — or 3 unlabeled dataset questions choosing *t-test* vs. *chi-square* vs. *linear regression* — and ask *which method applies and why* before computing.
- **Coding / System Design:** Mix 3 unlabeled graph prompts (*unweighted shortest path → BFS*, *negative edge weights → Bellman-Ford and why Dijkstra fails*, *build-dependency order → topological sort*).
- **Non-STEM (Economics):** Interleave 3 short scenarios distinguishing *movement along the demand curve* (coffee rises from 4 dollars to 6 dollars), *demand-curve shift* (rising buyer income), and *binding price ceiling* (capped apartment rent).
- **Non-STEM (History & Writing):** Interleave short source excerpts asking whether each exhibits *primary-source incentive bias*, *post-hoc causal fallacy*, or *anachronistic framing*.

## Misconception-Targeted Unannounced Review

Read `misconceptions` attached to each entry from `due-reviews` before writing a prompt:

1. **Craft a trap-faithful surface variant:** test the exact `trigger` context from the logged misconception using fresh wording or numbers so pattern-matching the old answer fails.
2. **Do not announce the trap:** weave the review smoothly at session start or between topics ("Quick cold check before we continue...").
3. **Grade honestly:**
   - **Clean cold pass** (`record-check --type cold_recall --passed --quality 4` or `5`): SM-2 advances interval (`1d → 6d → round(I × EF)`). Only mark a healed misconception `resolved: true` once verified cold — edit `.learn/<topic-slug>.yaml` directly following [state.schema.yaml](../schemas/state.schema.yaml) (no CLI subcommand modifies `resolved`).
   - **Failed cold review or repeated misconception:** drop `level` by 1 (floored at 0; **do not** pass `--no-drop` for genuine forgetting or misconception failures during review). SM-2 resets to `rep = 0`, `interval_days = 1`, `next_review_date = today + 1d`, `promotion_checkpoint` resets, and both `integrative_passed` flags clear. Respect the double-counting safeguard in [error-taxonomy.md](../references/error-taxonomy.md) — never pair `record-check --failed --error-type conceptual` with `log-misconception` for the same mistake.

## SM-2 Scheduling & CLI Workflow

Quality score `q` runs `0..5` (`passed` iff `q ≥ 3`; mismatch exits `2`). Defaults are `4` (pass) and `1` (fail): `5` crisp cold pass, `4` solid pass, `3` effortful pass, `2` close miss, `1` wrong/misconception, `0` blank. Full formula, ease-factor table, and promotion rules live in [mastery-rubric.md](../references/mastery-rubric.md). Recall that promotion requires **2+ total passed independent checks *including* at least 1 `cold_recall` or `transfer` check** since `promotion_checkpoint`.

All `python3 scripts/review_scheduler.py` commands run relative to the `adaptive-learner/` skill root (from repo root, prefix `skills/adaptive-learner/`).

```bash
python3 scripts/review_scheduler.py due-reviews --file .learn/<topic-slug>.yaml --today 2026-12-22
python3 scripts/review_scheduler.py record-check --file .learn/<topic-slug>.yaml --subskill <slug> --type cold_recall --passed --quality 4 --framework spaced-retrieval --today 2026-12-22
python3 scripts/review_scheduler.py log-misconception --file .learn/<topic-slug>.yaml --subskill <slug> --trigger "Unlabeled short-run price rise" --flawed-model "Price rise shifts demand left" --corrected-model "Own-price rise moves along the demand curve" --today 2026-12-22
python3 scripts/review_scheduler.py render-map --file .learn/<topic-slug>.yaml --today 2026-12-22
```

- `due-reviews` sorts `(next_review_date ASC, level ASC, slug ASC)`, attaches unresolved misconceptions, and exits `0` even when empty. Optional flags: `--include-skipped`, `--include-unscheduled`.
- On `record-check`, `--error-type {recall,conceptual,execution}` is accepted **only** with `--failed` (exits `2` on `--passed`). See [review_scheduler.py](../scripts/review_scheduler.py) for complete CLI contract.
- **Local mode:** update `.learn/<topic-slug>.yaml` automatically on every check or misconception. **Stateless chat mode:** emit full portable YAML only on `save state`, wrap-up, or level/milestone updates.

## Framework Transitions

- **Failed cold review (level dropped):** route to [worked-examples.md](worked-examples.md) if L0–1, [feynman.md](feynman.md) if buzzwords resurfaced, [decomposition.md](decomposition.md) if multi-step assembly broke, or [socratic.md](socratic.md) for conceptual repair.
- **Passed cold review at L4 pursuing L5** → [contrastive-transfer.md](contrastive-transfer.md).
- **All non-skipped subskills at `level ≥ target_level` and due queue clear** → Final Integrative Assessment in [mastery-rubric.md](../references/mastery-rubric.md).
- **Explicit learner command** → honor `switch to <framework>` immediately.
