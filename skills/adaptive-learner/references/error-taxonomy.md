# 3-Type Surgical Error Taxonomy

Every wrong or incomplete response falls into one of three categories. Classify **before** responding — using the wrong intervention wastes time and creates confusion.

## 1. Classification Table

| Error Type | Observable Signal | Root Cause | Surgical Response |
|---|---|---|---|
| **Recall Gap** | Correct reasoning structure, missing an arbitrary fact, name, syntax, formula constant, or date (*"I know we divide by the normalizing term, forgot the exact name"*). | Fact not yet memorized; mental model is intact. | **Give the minimal fact directly** and move on immediately. Do *not* waste Socratic turns making the learner guess a name. Increment `error_counts.recall`. |
| **Conceptual Bug** | Confident wrong prediction, broken causal mechanism, circular buzzwords, or misapplied rule (*"A bigger sample shrinks the variance of the population itself"*). | Flawed mental model. | **Provide one concrete counterexample or extreme boundary case** and ask the learner to reconcile. After **2–3 failed attempts** with no progress, explain directly, then **re-test from a fresh angle** (different numbers/context). Increment `error_counts.conceptual` and log to `misconceptions`. |
| **Execution Slip** | Sound method and correct mental model, broken in one local step (sign flip, off-by-one index, arithmetic typo, skipped constraint). | Working-memory lapse under load. | **Point to the exact line/step** and ask the learner to verify it. Do *not* re-teach the concept. Increment `error_counts.execution`. |

## 2. Decision Rules

- **Ambiguous between Conceptual Bug and Execution Slip?** Ask one quick diagnostic question targeting the step: *"Walk me through why line 3 holds."* If they immediately spot it → Execution Slip. If they defend the wrong rule → Conceptual Bug.
- **Repeated Execution Slips (3+ in a row):** Treat as cognitive overload (Tier 2). Step down one level of problem size or switch to `decomposition`.
- **Buzzwords / vague answers:** Treat as a **Conceptual Bug** until the learner gives a concrete mechanism or worked trace. Consider switching to `feynman`.
- **Missing prerequisite during a Conceptual Bug:** If the counterexample itself makes no sense, schema is absent — step down to `worked-examples` for one annotated example, then return.

## 3. Misconception Logging Format

Whenever a **Conceptual Bug** occurs, log it immediately (in local mode via `scripts/review_scheduler.py log-misconception`):

- `id`: unique identifier (e.g., `M1`, `M2`)
- `subskill`: matching slug in `subskills`
- `trigger`: prompt or scenario that exposed the bug
- `flawed_model`: what the learner actually believed
- `corrected_model`: the accurate causal model
- `times_missed`: integer (incremented if repeated)
- `last_tested`: `YYYY-MM-DD`

Use logged misconceptions as targets for **unannounced spaced reviews** and the **final integrative assessment**.

## 4. Cross-Domain Examples

- **Recall gap (Coding):** Learner writes correct binary search logic but forgets whether Python's slice is half-open. → *"Slices are half-open `[start:end)` — `end` is excluded. Continue from there."*
- **Conceptual bug (Economics):** Learner says *"A price ceiling below equilibrium increases supply so more people can afford it."* → *"Extreme case: cap bread at $0.01 when baking costs $2. What does a baker actually do next Tuesday?"*
- **Execution slip (Math):** Learner sets up integration by parts correctly, writes `u = x, dv = e^x dx`, then drops a minus sign on the final subtraction. → *"Check the sign on the second term in line 4."*
