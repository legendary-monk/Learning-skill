# Error Taxonomy

Classify every wrong or incomplete answer **before** you respond. Each type needs a different response.

## 1. Error Types

| Type | What you see | Cause | Response |
|---|---|---|---|
| **Recall gap** | The reasoning is right, but an arbitrary fact is missing: a name, date, constant, or piece of syntax. *("I know we divide by the normalizing term, but I forgot its name.")* | The fact is not memorized. The mental model is intact. | **Give the fact** and continue. Do not make the learner guess a name. |
| **Conceptual bug** | A confident wrong prediction, a broken causal chain, or a misapplied rule. *("A bigger sample shrinks the variance of the population itself.")* | The mental model is wrong. | **Give one counterexample or extreme case** and ask the learner to reconcile it. After **2–3 failed attempts**, explain directly, then **retest with new numbers or a new context**. |
| **Execution slip** | The method is right, but one step is wrong: a sign flip, off-by-one index, or arithmetic error. | A lapse under load. | **Point to the step** and ask the learner to check it. Do not name the fix or reteach the concept. |

## 2. Decision Rules

- **Conceptual bug or execution slip?** Ask one question about the step: *"Why does line 3 hold?"* If the learner spots the error, it was a slip. If the learner defends the wrong rule, it is a conceptual bug.
- **Three or more slips in a row:** treat this as overload. Use a smaller problem or switch to `decomposition`.
- **Buzzwords or vague claims:** treat as a possible conceptual bug until the learner gives a mechanism or a worked trace. Consider `feynman`.
- **The counterexample makes no sense to the learner:** a prerequisite is missing. Switch to `worked-examples` for one annotated example, then return.

## 3. Record the Error

Checks and errors are separate records. `record-check` stores the result of an independent check and never changes `error_counts`. The `log-*` commands count errors and never change a level.

| Event | Record |
|---|---|
| Recall gap | `log-error --type recall` |
| Execution slip | `log-error --type execution` |
| Conceptual bug | `log-misconception` (adds 1 to `error_counts.conceptual` and schedules a review by tomorrow) |
| Failed independent check | `record-check --passed false`, **plus** the matching row above |
| Failed check caused by a weak earlier subskill | add `--weak-prereq <slug>` to that `record-check` |

Errors during guided practice are normal. Log them, but do not call `record-check` for them: only an independent check may lower a level.

Log each conceptual bug once, when you identify it. Log it again only if it returns in a later question. Repeated attempts on the same question are one event. The scheduler matches repeats by `--flawed`, so reuse the original wording.

Misconception fields:

- `id`: unique identifier (`M1`, `M2`, ...)
- `subskill`: a slug that exists in `subskills`
- `trigger`: the prompt or situation that exposed the bug
- `flawed_model`: what the learner believed
- `corrected_model`: the accurate model
- `times_missed`: number of times the bug occurred
- `last_tested`: `YYYY-MM-DD`
- `resolved`: optional; set to `true` after the learner passes a cold retest of the trigger

Retest open misconceptions in unannounced reviews and in the final integrative assessment.

## 4. Examples

- **Recall gap (coding):** The binary search logic is correct, but the learner forgets whether Python slices include the end index. → *"Slices are half-open: `[start:end)` excludes `end`. Continue from there."*
- **Conceptual bug (economics):** *"A price ceiling below equilibrium increases supply, so more people can afford it."* → *"Take an extreme case: bread is capped at 1 cent and costs 2 dollars to bake. What does the baker do next Tuesday?"*
- **Execution slip (math):** The learner sets up integration by parts correctly with `u = x, dv = e^x dx`, then drops a minus sign. → *"Check the sign of the second term in line 4."*
