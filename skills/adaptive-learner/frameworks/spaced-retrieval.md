# Spaced Retrieval

Test old material **cold**, mixed with similar material, and just before it fades. Success right after a lesson shows short-term memory, not lasting knowledge.

**Enter when:**
- `due-reviews` lists one or more subskills (this has priority over new material);
- all active subskills reach `target_level` and you are preparing the final assessment.

**Leave when** no reviews remain, or when a failed review shows what to repair.

## Ask Cold Questions

- **Give no warm-up.** Do not name the theorem, algorithm, or rule. Avoid "Using Bayes' theorem..." and "Remember the leftmost-prefix rule...".
- **Ask for production, not recognition.** "How would you detect a cycle in a directed graph, and why is a plain visited set not enough?" is better than multiple choice or "Do you remember X?"
- **Ask one question per turn.**
- **Give no hints.** If the learner needs one, help them, but record the check as failed with `--quality 2`.
- **Leave real time.** Prefer a later day. At minimum, put an unrelated topic in between. A pass before the due date does not lengthen the interval, but it still counts toward a level, so do not stack same-day checks to raise one.

- **Ask something new.** `due-reviews` lists what you asked before. Do not reuse or lightly reword it. Aim at what slipped last time.

## Mix Similar Problems

Five identical problems in a row never test *which* method to use. Mix unlabeled problems, one per turn, and ask which method applies and why:

- **STEM:** integrals that need substitution, parts, or partial fractions; datasets that need a t-test, chi-square test, or regression.
- **Coding:** unweighted shortest path (BFS), negative edge weights (Bellman-Ford), build order (topological sort).
- **Economics:** movement along a demand curve (the price of coffee rises), a shift of the curve (income rises), a binding price ceiling (rent is capped).
- **History and writing:** excerpts that show source bias, a post-hoc causal claim, or anachronism.

## Retest Misconceptions

`due-reviews` lists the open misconceptions for each due subskill. Read them before you write the question.

1. **Set the same trap in new clothes.** Keep the logged `trigger` situation, but change the wording and numbers.
2. **Do not announce it.** "Quick check before we continue" is enough.
3. **Act on the result:**
   - **Pass:** record the check, then set `resolved: true` on that misconception in the state file.
   - **Fail:** record the failed check, then log the misconception again with the same `--flawed` text. The level drops by 1. Do not use `--no-drop` for real forgetting.

## Record Results

```bash
python3 <skill-dir>/scripts/review_scheduler.py due-reviews .learn/<topic-slug>.yaml
python3 <skill-dir>/scripts/review_scheduler.py record-check .learn/<topic-slug>.yaml --subskill <slug> --type cold_recall --passed true --quality 4 --framework spaced-retrieval
python3 <skill-dir>/scripts/review_scheduler.py record-check .learn/<topic-slug>.yaml --subskill <slug> --type cold_recall --passed false --quality 1 --framework spaced-retrieval
python3 <skill-dir>/scripts/review_scheduler.py log-misconception .learn/<topic-slug>.yaml --subskill <slug> --trigger "The price of a good rises" --flawed "A price rise shifts demand left" --corrected "A change in the good's own price moves along the demand curve"
```

Run commands from the user's project root. `<skill-dir>` is the directory that contains `SKILL.md`. In stateless chat mode, apply the same rules by hand. [mastery-rubric.md](../references/mastery-rubric.md) defines the quality scores and the schedule.

## When to Switch

- **Review failed** → choose by cause: [worked-examples.md](worked-examples.md) if the level is now 0–1, [feynman.md](feynman.md) for buzzwords, [decomposition.md](decomposition.md) if combining steps failed, otherwise [socratic.md](socratic.md)
- **Review passed at Level 4, aiming for Level 5** → [contrastive-transfer.md](contrastive-transfer.md)
- **All active subskills at `target_level` and no reviews due** → final integrative assessment in [mastery-rubric.md](../references/mastery-rubric.md)
