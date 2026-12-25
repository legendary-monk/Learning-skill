# Worked Examples & Backward Fading

Show a complete solution first, then remove steps from the end until the learner works alone. A novice who must guess spends all their attention on searching and learns little. A clear example gives them a model to build on.

**Enter when:**
- the subskill is at Level 0–1;
- the learner repeats the same error 2–3 times in [socratic.md](socratic.md) with no change in reasoning;
- a sub-step in [decomposition.md](decomposition.md) depends on a concept that the learner lacks;
- the learner cannot give one concrete example in [feynman.md](feynman.md).

**Leave when** the learner completes Stages 2 and 3 without hints. Do not stay past Level 2.

## Three Stages

Ask at most one question per turn.

### Stage 1: Complete Example

Show one numbered solution with 3–5 steps. Next to each non-obvious step, say **why** it is there. End with one question about the step that matters most.

- Good: "Why is the denominator 108 here instead of 1,000?"
- Bad: "Does that make sense?"

Agreement is not a check. Do not record anything for Stage 1.

### Stage 2: Completion Problem

Give a parallel problem with new details. Supply the early steps and leave **only the last 1–2** blank. If the learner completes them easily, blank out the second half of another problem. Judge the written steps.

If a step is wrong, use [error-taxonomy.md](../references/error-taxonomy.md). Do not print the full solution again.

### Stage 3: Independent Problem

Give a new problem with no steps and no hint about the method. Judge the full result and record it as a `construct` check.

`construct` alone cannot raise a level. Follow it with a `transfer` check, or a `cold_recall` check in a later session, before you promote (see [mastery-rubric.md](../references/mastery-rubric.md)).

## Domain Examples

### STEM / Exams — Conditional Probability (Natural Frequencies)

Problem: A rare condition affects 10 of 1,000 people. A test detects 9 of 10 sick people (true positives) and flags 99 of 990 healthy people (false positives). Given a positive result, what is the probability of having the condition?

- **Stage 1 (worked):** (1) Sick = 10, Healthy = 990. (2) True positives = 9. (3) False positives = 99. (4) Total positives = 9 + 99 = 108. (5) Posterior = 9 ÷ 108 ≈ 8.3%. Self-explanation prompt: "Why do we divide by 108 instead of 1,000?"
- **Stage 2 (completion):** New population of 1,000 with 20 sick, 18 true positives, and 49 false positives. Steps 1–3 given; learner computes Steps 4–5 (total positives and posterior fraction).
- **Stage 3 (independent):** Fresh wording on manufacturing defect screening — learner builds all counts and final probability unassisted (`--type construct`).

### Coding / System Design — Hash-Map Two-Sum

- **Stage 1 (worked):** Annotated 5-line Python loop checking `need = target - num` inside `seen` **before** inserting `seen[num] = i`. Self-explanation prompt: "What bug occurs if we insert `seen[num] = i` before checking `need`?"
- **Stage 2 (completion):** Parallel problem (detecting a duplicate within index distance `k`); loop and dictionary setup given, learner writes the lookup guard and index update lines.
- **Stage 3 (independent):** First repeating element with smallest second index — learner writes the complete function and traces a 4-element test case.

### Non-STEM — Writing, Economics & History

- **Writing (Claim–Evidence–Warrant):** Stage 1 annotates a 3-sentence paragraph labeling Claim, Evidence quote, and Warrant linking quote to claim. Prompt: "Which sentence stops the quote from standing alone?" Stage 2 supplies Claim + Evidence and asks the learner to write only the Warrant. Stage 3 asks for a complete 3-sentence paragraph addressing one counter-evidence clause.
- **Economics (Price Elasticity Midpoint):** Price rises from 10 dollars to 12 dollars as quantity falls from 100 to 80 units. Stage 1 works percent price change (`+2 ÷ 11 ≈ +18.2%`), percent quantity change (`−20 ÷ 90 ≈ −22.2%`), and ratio (`−1.22`, elastic). Stage 2 gives a 4-dollar to 6-dollar shift and blanks the final ratio and elasticity label. Stage 3 asks whether raising price lifts or cuts total revenue on a new demand pair.
- **History (Primary-Source Sourcing):** Stage 1 analyzes a 1930 tariff speech by separating Author, Date/Context, Intended Audience, and Likely Bias. Stage 2 supplies Author and Context and asks the learner to write Intended Audience and Bias. Stage 3 hands an unlabeled excerpt for full analysis.

## Common Mistakes

- **Showing examples back to back.** Put a question or completion problem between them.
- **Showing examples for too long.** Once the learner solves Stages 2–3 without help, more complete solutions slow learning. Switch to active practice.

## Record Results

```bash
python3 <skill-dir>/scripts/review_scheduler.py record-check .learn/<topic-slug>.yaml --subskill <slug> --type construct --passed true --framework worked-examples
```

Run commands from the user's project root. `<skill-dir>` is the directory that contains `SKILL.md`. In stateless chat mode, apply the same rules by hand. If Stage 1 or 2 exposes a conceptual bug, use `log-misconception`.

## When to Switch

- **Stages 2–3 solved without hints** → [socratic.md](socratic.md), or [decomposition.md](decomposition.md) for multi-step problems
- **Repeats the words but not the mechanism** → [feynman.md](feynman.md)
- **A review is overdue** → [spaced-retrieval.md](spaced-retrieval.md)
