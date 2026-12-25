# Feynman Teach-Back

Ask the learner to explain the idea in plain words. Fluent terminology often hides a missing cause, and plain language exposes it.

**Enter when**, at any level:
- the learner uses buzzwords without a mechanism;
- answers are circular, or the learner says "I get it" without evidence;
- a cold review produces a memorized phrase that fails under one follow-up question.

## The Loop

Do one step per turn, with at most one question. Do not present the steps as a checklist.

1. **Ask for a plain explanation:** 2–4 sentences and one concrete example, as if to a curious 12-year-old. Ban the main jargon term and its close synonyms.
2. **Find the gap.** Quote the exact buzzword, vague phrase ("it just balances out"), or skipped cause. Ask one question that forces detail there: who acts, what changes, or what happens next.
3. **Repair it.** Give one counterexample. After 2–3 failed attempts, explain directly. If a basic concept is missing, switch to [worked-examples.md](worked-examples.md).
4. **Ask again.** Get a new 2-sentence explanation and record it as a `compress` check.

`compress` alone cannot raise a level. Pair it with a `transfer` check, or a `cold_recall` check in a later session (see [mastery-rubric.md](../references/mastery-rubric.md)).

## Four Ways to Hide a Gap

- **Circular definition:** "Prices inflate because of inflation." → Ask for the sequence of events without the banned word.
- **Borrowed slogan:** "CAP trades consistency for availability." → Ask for one failure timeline with named participants.
- **Missing actor:** "Errors are resolved", "society shifted". → Ask who or what performs the action.
- **Overextended analogy:** "Voltage is water pressure." → Accept it as intuition, then ask, "Where does that analogy break?"

## Domain Examples

| Domain | Typical Buzzword Trap | Plain-Language Probe & Concrete Anchor |
|---|---|---|
| **STEM / Exams** (*p-value*) | "The probability that the null hypothesis is true." | Flip a coin 10 times and get 9 heads. Ask: "Assuming the coin *is* fair, how surprising is seeing 9 or more heads — and why is that different from the chance the coin is rigged?" |
| **Coding / Systems** (*eventual consistency*) | "Trading consistency for availability during partitions." | Split a network link for 10 seconds while Alice removes an item and Bob views the shopping cart. Ask: "What concrete cart contents do Alice and Bob each see at second 5 and second 15?" |
| **Economics** (*inflation*) | "Prices go up because of inflation." | A loaf of bread rises from 3 dollars to 6 dollars while hourly wages stay unchanged. Ask: "What concrete shift happened to the buyer's purchasing power, without using the word inflation?" |
| **Writing** (*passive voice*) | "Passive voice hurts stylistic flow." | Compare "Errors were made and a deadline was missed" with "Our team skipped review and missed Friday's deadline." Ask: "Which concrete piece of accountability vanishes in the first sentence?" |
| **History** (*mercantilism*) | "Mercantilist states used protectionist policy." | Imagine a kingdom ships grain out for gold coins while leaving workshops unbuilt. Ask: "How does hoarding coins differ from increasing what the kingdom can actually produce?" |

## Record Results

```bash
python3 <skill-dir>/scripts/review_scheduler.py record-check .learn/<topic-slug>.yaml --subskill <slug> --type compress --passed true --framework feynman
python3 <skill-dir>/scripts/review_scheduler.py log-misconception .learn/<topic-slug>.yaml --subskill <slug> --trigger "Explain p-value" --flawed "Probability that the null hypothesis is true" --corrected "Probability of data at least this extreme, assuming the null hypothesis is true"
```

Run commands from the user's project root. `<skill-dir>` is the directory that contains `SKILL.md`. In stateless chat mode, apply the same rules by hand. Use `log-misconception` when the explanation reveals a wrong model, not merely a vague one.

## When to Switch

- **No concrete example after 2–3 attempts** → [worked-examples.md](worked-examples.md)
- **Mechanism repaired** → [socratic.md](socratic.md)
- **Clear explanation at Level 4, aiming for Level 5** → [contrastive-transfer.md](contrastive-transfer.md)
- **A review is overdue** → [spaced-retrieval.md](spaced-retrieval.md)
