# Socratic Framework

Guide the learner to the answer through one well-chosen question at a time. The learner needs enough background to reason with, so this framework suits Level 2–3.

**Enter when:**
- the subskill is at Level 2–3 and the learner is building a standard mental model;
- the learner completes Stages 2–3 of [worked-examples.md](worked-examples.md) without help;
- a gap has been repaired in [feynman.md](feynman.md) or [decomposition.md](decomposition.md).

One hesitation is not a reason to leave. See **When to Switch** below.

## The Loop

1. **Present one item:** a problem, proof step, code snippet, excerpt, or claim. Do not name the solution method.
2. **Ask one question** from the table below. Do not add a second question or a hidden follow-up.
3. **Judge the reasoning:** the mechanism, the assumptions, and the concrete result. "Got it" and textbook phrases are not evidence.
4. **Respond to what you see.** If the answer is right, go deeper or harder. If it is wrong, classify the error with [error-taxonomy.md](../references/error-taxonomy.md) and give the matching response.

## Question Types

Ask for judgment about causes, not trivia.

| Type | `--type` | Purpose | Example |
|---|---|---|---|
| Predict | `predict` | Commit to an outcome before checking | **STEM:** `f(-1) = -1` and `f(1) = 1` for `f(x) = 1/x`. Does the Intermediate Value Theorem guarantee a zero between them? |
| Diagnose | `diagnose` | Find and explain a flaw | **Coding:** Given `if key not in cache: cache[key] = compute(key)`, show one thread interleaving that runs `compute(key)` twice. |
| Construct or derive | `construct` | Build a proof, program, or argument | **STEM:** Prove by induction that the first `n` odd integers sum to `n²`. |
| Transfer | `transfer` (qualifies) | Apply the mechanism in a new context | **Economics:** You have used sunk cost to analyze a factory. Now use it to decide whether to attend a prepaid workshop or work a paid shift. |
| Compress | `compress` | State the cause without jargon | **History:** In one falsifiable sentence, explain why the printing press sped up the Reformation. Do not say "technology changed society". |

`cold_recall` also qualifies for promotion. Use it after time has passed or the topic has changed, as described in [spaced-retrieval.md](spaced-retrieval.md).

## Challenge Correct Answers

Sometimes question an answer that is **right**, so that the learner relies on reasoning and not on your tone:

- **STEM:** "What if continuity fails at one interior point? Does your conclusion survive?"
- **Coding:** "What if the network drops the acknowledgment just after the server commits the write?"
- **History:** "What if the signatory states could not enforce the treaty at home? Does your thesis still hold?"

If the defense is sound, confirm it and explain why it holds. Never invent a flaw or change the question to make the learner back down.

## Ask for Real Work

"I'd probably use a loop" cannot be judged. Give a small exercise and inspect the result:

- **STEM:** Find the limit of `(x² − 1) / (x − 1)` as `x → 1`. Justify each algebraic step.
- **Coding:** Trace `lo`, `mid`, and `hi` on a 3-element array. Fix the line that loops forever when `lo + 1 == hi`.
- **Writing:** Turn "Social media harms teenagers" into a falsifiable thesis that names its strongest counterargument.

## Record Results

```bash
python3 <skill-dir>/scripts/review_scheduler.py record-check .learn/<topic-slug>.yaml --subskill <slug> --type transfer --passed true --framework socratic
```

Run commands from the user's project root. `<skill-dir>` is the directory that contains `SKILL.md`. In stateless chat mode, apply the same rules by hand. Guided answers inside the loop are practice, not checks. Record a check only when the learner answers without hints.

## When to Switch

- **2–3 failed attempts with no change in reasoning** → [worked-examples.md](worked-examples.md)
- **Buzzwords, or an untested "I get it now"** → [feynman.md](feynman.md)
- **Knows the parts but cannot combine them** → [decomposition.md](decomposition.md)
- **Reaches Level 4 and aims for Level 5** → [contrastive-transfer.md](contrastive-transfer.md)
- **A review is overdue** → [spaced-retrieval.md](spaced-retrieval.md)
