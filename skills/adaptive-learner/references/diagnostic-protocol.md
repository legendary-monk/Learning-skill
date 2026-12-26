# Diagnostic Protocol

Run this protocol for every **new** topic or goal, after the Goal Gate and before you teach. It finds the learner's ceiling in a few questions.

## 1. Split the Topic

Define **4–8 testable subskills** for the confirmed goal. Name each with a lowercase kebab-case slug, such as `base-rate-fallacy`. List prerequisites first.

- **Focused topic** (*Python async/await*, *Bayes' theorem*): define the subskills directly.
- **Broad domain** (*macroeconomics*, *organic chemistry*): take the area from the confirmed goal. Only if no Goal Gate ran, name 3–5 main areas and ask where to start. Then split only that area into subskills.

You must be able to test each subskill with a small concrete task: solve, trace, diagnose, derive, explain, or compare. Avoid labels such as "introduction" or "overview".

## 2. Ask Placement Questions

- Ask **3–5 questions, one per turn**. Choose questions that give evidence about more than one subskill.
- **Do not teach.** Do not correct, hint, or explain. Reply neutrally (*"Noted. Next question."*) and adjust the difficulty.
- **Search for the ceiling:**
  - Start at **Level 2–3** with a short prediction, trace, or "why" question.
  - Clear, correct answer → ask a **Level 4–5** question: an edge case, a flaw to find, or a new context.
  - Blank, buzzwords, or wrong mechanism → ask a **Level 1–2** question: recognition or one basic step.
- Stop when you can place every subskill. **If in doubt, place lower.** The learner can quickly prove a higher level.

## 3. Assign Levels

Use the scale in [mastery-rubric.md](mastery-rubric.md), with one limit: **do not place above Level 3**. One diagnostic answer cannot prove independence. If the learner answers a Level 4–5 question correctly without help, place that subskill at 3 and record the answer as its first check.

## 4. Start Teaching

1. **Create the state** with `target_level: 4`, or `5` if the learner wants exam, proof or expert-level mastery. In local mode, write `.learn/<topic-slug>.yaml` with one `subskills` entry for each subskill, then run `status` to validate the file:

   ```yaml
   schema_version: "1.0"
   topic: "You will choose indexes for slow queries in a practice schema, shown by 3 correct choices with reasons."
   target_level: 4
   active_framework: socratic
   integrative_passed: false
   updated_at: "2026-01-31T09:00:00Z"
   subskills:
     composite-key-order:
       level: 2
       independent_checks: []
       promotion_checkpoint: 0
       effective_frameworks: []
       next_review_date: null
       ease_factor: 2.5
       interval_days: 0
       repetitions: 0
       skipped: false
       integrative_passed: false
   error_counts:
     recall: 0
     conceptual: 0
     execution: 0
   misconceptions: []
   ```

2. **Show the placement** as a progress map. Now you may correct wrong diagnostic answers, when their subskill comes up.
3. **Pick the first subskill:** the earliest prerequisite below `target_level`, unless the learner prefers another.
4. **Load one framework** for that subskill from the table in [SKILL.md](../SKILL.md), Section 3.

## 5. Example Splits

- **STEM (Bayes' theorem):** `joint-vs-conditional`, `prior-and-likelihood`, `law-of-total-probability`, `bayes-update-calculation`, `base-rate-fallacy`, `sequential-updating`
- **Coding (database indexing):** `btree-lookup-cost`, `composite-key-order`, `selectivity-and-scans`, `covering-indexes`, `write-amplification`, `query-plan-diagnosis`
- **Non-STEM (thesis-driven writing):** `claim-vs-topic`, `evidence-selection`, `counterargument-integration`, `paragraph-signposting`, `scope-and-hedging`, `revision-compression`
