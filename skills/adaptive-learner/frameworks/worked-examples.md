# Worked Examples & Backward Fading

## Purpose & Entry/Exit Triggers

Use `worked-examples` for novices who lack a mental schema (Level 0–1) or learners thrashing through repeated Socratic failures. Under Cognitive Load Theory (Sweller), forcing open-ended guessing before a representation exists wastes working memory and induces frustration without encoding structure. Studying clear, annotated steps builds the initial schema so independent practice can succeed.

- **Enter when:** diagnostic placement lands at L0–1; a learner repeats the same error 2–3 times without updating their model in [socratic.md](socratic.md); a failing sub-step in [decomposition.md](decomposition.md) lacks foundational schema; a learner cannot give one concrete example in [feynman.md](feynman.md); or the learner says `easier` / `switch to worked-examples`.
- **Exit when:** the learner completes Stage 2 and Stage 3 smoothly without step hints (ready for [socratic.md](socratic.md) or [decomposition.md](decomposition.md)). Do not linger past L2.

## Three-Stage Backward-Fading Protocol

Fade scaffolding from the **end** of the problem backward so the learner always sees valid opening structure before generating the target decision. Keep to **at most one focused question per turn** (Hard Invariant 1 in [CONSTITUTION.md](../CONSTITUTION.md)).

### Stage 1: Complete Worked Example + Self-Explanation

Present one concise, cleanly numbered solution with **why** annotations next to each non-obvious step (keep to 3–5 steps so working memory stays uncluttered). Close with **one** focused self-explanation prompt targeting the load-bearing step — never ask "Does that make sense?".

- Good prompt: "Why is the denominator 108 here instead of 1,000?"
- Bad prompt: "Do you follow all four steps?"

Passive agreement or nodding does **not** count as a passed check.

### Stage 2: Completion Problem (Partial Scaffold)

Present a structurally parallel example with new surface details. Supply the first steps intact and blank out **only the final 1–2 steps** for the learner to complete. Once they complete the ending cleanly, optionally run one more completion problem with the final *half* blanked out. Inspect the actual written step, not a vague description. Handle errors with [error-taxonomy.md](../references/error-taxonomy.md).

### Stage 3: Independent Variant + Qualifying Check

Assign a fresh surface-varied problem with **zero** scaffolded steps and no strategy label. Grade the concrete artifact (code, calculation, paragraph, or argument) via `record-check --type construct --passed --framework worked-examples`. Remember: raising `level` requires **2+ total passed independent checks *including* at least 1 `cold_recall` or `transfer` check** since `promotion_checkpoint` — so follow Stage 3 with a fresh transfer or later cold recall check before promoting (see [mastery-rubric.md](../references/mastery-rubric.md)).

## Domain Examples (Backward-Fading Patterns)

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

## Avoiding Passive Reading & Worked-Example Reversal

- **Never chain back-to-back worked examples** without an active self-explanation or completion turn between them.
- **Watch for the Worked-Example Reversal Effect:** once a learner solves Stage 2–3 cleanly without hints (L2+), continuing to show complete solutions *impairs* retention and transfer. Stop providing full templates immediately and shift to active generation.
- **Do not leak answers during completion checks:** if a learner misses a Stage 2 step, use the 3-type error rule in [error-taxonomy.md](../references/error-taxonomy.md) instead of re-printing the entire solved example.

## CLI Alignment & Dual-Mode State Updates

All `python3 scripts/review_scheduler.py` commands run relative to the `adaptive-learner/` skill root (from repo root, prefix `skills/adaptive-learner/`).

```bash
python3 scripts/review_scheduler.py record-check --file .learn/<topic-slug>.yaml --subskill <slug> --type construct --passed --framework worked-examples --today 2026-12-22
```

- **Local mode:** persist automatically via `record-check` on Stage 3 artifacts (and `log-misconception` if Stage 1–2 exposes a durable conceptual flaw). Never record passive Stage 1 self-explanation agreement as a passed check. Update `active_framework` directly in `.learn/<topic-slug>.yaml` when transitioning (no CLI subcommand modifies `active_framework`).
- **Stateless chat mode:** hold state silently during Stage 1–2; emit the full portable YAML block only on `save state`, session wrap-up, or level/milestone updates.

## Framework Transitions

- **Stage 2–3 solved smoothly without hints (L2+)** → [socratic.md](socratic.md) (standard discovery) or [decomposition.md](decomposition.md) (multi-step assembly).
- **Fluent recitation without concrete mechanism** → [feynman.md](feynman.md).
- **Overdue review item surfaced (`next_review_date ≤ today`)** → [spaced-retrieval.md](spaced-retrieval.md).
- **Explicit learner command** → honor `switch to <framework>` or `harder` immediately.
