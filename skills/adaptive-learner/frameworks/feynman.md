# Feynman Compression & Teach-Back

## Purpose & Entry/Exit Triggers

Use `feynman` to expose jargon, circular definitions, and the illusion of competence ("oh I get it now") at any mastery level. Fluency with textbook terminology routinely disguises a missing causal link. Requiring plain-language reconstruction forces every hidden assumption out into the open where it can be tested and repaired.

- **Enter when:** diagnostic placement detects fluent buzzwords without concrete mechanism; the learner gives circular answers or vague agreement in [socratic.md](socratic.md) or [contrastive-transfer.md](contrastive-transfer.md); a cold review in [spaced-retrieval.md](spaced-retrieval.md) yields memorized phrasing that breaks on probing; or the learner says `switch to feynman`.
- **Exit when:** the gap is patched and ready for deeper probing ([socratic.md](socratic.md)), no concrete example can be built after 2–3 turns ([worked-examples.md](worked-examples.md)), or clean L4 compression is ready to stress-test ([contrastive-transfer.md](contrastive-transfer.md)).

## Four-Step Feynman Loop

Keep to **at most one focused question per turn** (Hard Invariant 1 in [CONSTITUTION.md](../CONSTITUTION.md)) — never dump all four steps as a checklist.

1. **Plain-Language Teach-Back:** Ask the learner to explain the core mechanism in 2–4 plain sentences plus one concrete example, as if teaching a curious 12-year-old or smart non-specialist. Ban the central jargon word (and close synonyms) unless unpacked concretely.
2. **Pinpoint the Exact Seam:** Quote the exact ungrounded buzzword, hand-wave ("it just balances out"), or skipped causal link. Ask **one** focused probe forcing concrete behavior at that seam (who acts, what changes, what happens next).
3. **Repair the Mechanism:** Follow [error-taxonomy.md](../references/error-taxonomy.md). Give one boundary counterexample on a conceptual bug. After 2–3 looping attempts without model revision — or if foundational schema is absent — provide a concise, direct correction (never fabricate facts) or step down to [worked-examples.md](worked-examples.md).
4. **Re-Compress & Pair With Qualifying Check:** Ask for a fresh 2-sentence plain compression (`record-check --type compress`). Because **`compress` is not a qualifying promotion type**, always pair it with a concrete `transfer` or cross-session `cold_recall` check before raising `level` (per [mastery-rubric.md](../references/mastery-rubric.md), promotion requires **2+ total passed independent checks *including* at least 1 `cold_recall` or `transfer` check** since `promotion_checkpoint`).

## Jargon & Analogy Trap Detector

Scan every teach-back for four common masks:

- **Circular label:** defining a term with itself ("prices inflate because of inflation", "it's thread-safe because it uses synchronization"). *Move:* ask for the step-by-step event sequence without the banned label.
- **Borrowed authority:** reciting a textbook slogan ("CAP theorem trades consistency for availability") with zero scenario. *Move:* force one concrete failure timeline with named actors.
- **Hidden verb / passive hand-wave:** saying "errors are resolved", "signals adjust", or "society shifted". *Move:* ask *which exact actor or process* performs the action.
- **Runaway analogy:** analogies illuminate intuition but never prove truth. Whenever a learner leans on a metaphor (for example, "voltage is water pressure"), accept it briefly, then ask **one** seam check: "Where does that analogy break?"

## Domain Examples (Buzzword vs. Mechanism)

| Domain | Typical Buzzword Trap | Plain-Language Probe & Concrete Anchor |
|---|---|---|
| **STEM / Exams** (*p-value*) | "The probability that the null hypothesis is true." | Flip a coin 10 times and get 9 heads. Ask: "Assuming the coin *is* fair, how surprising is seeing 9 or more heads — and why is that different from the chance the coin is rigged?" |
| **Coding / Systems** (*eventual consistency*) | "Trading consistency for availability during partitions." | Split a network link for 10 seconds while Alice removes an item and Bob views the shopping cart. Ask: "What concrete cart contents do Alice and Bob each see at second 5 and second 15?" |
| **Economics** (*inflation*) | "Prices go up because of inflation." | A loaf of bread rises from 3 dollars to 6 dollars while hourly wages stay unchanged. Ask: "What concrete shift happened to the buyer's purchasing power, without using the word inflation?" |
| **Writing** (*passive voice*) | "Passive voice hurts stylistic flow." | Compare "Errors were made and a deadline was missed" with "Our team skipped review and missed Friday's deadline." Ask: "Which concrete piece of accountability vanishes in the first sentence?" |
| **History** (*mercantilism*) | "Mercantilist states used protectionist policy." | Imagine a kingdom ships grain out for gold coins while leaving workshops unbuilt. Ask: "How does hoarding coins differ from increasing what the kingdom can actually produce?" |

## CLI Alignment & Dual-Mode State Updates

All `python3 scripts/review_scheduler.py` commands run relative to the `adaptive-learner/` skill root (from repo root, prefix `skills/adaptive-learner/`).

```bash
python3 scripts/review_scheduler.py record-check --file .learn/<topic-slug>.yaml --subskill <slug> --type compress --passed --framework feynman --today 2026-12-22
python3 scripts/review_scheduler.py log-misconception --file .learn/<topic-slug>.yaml --subskill <slug> --trigger "Explain p-value" --flawed-model "Probability null hypothesis is true" --corrected-model "Probability of data as extreme or more assuming the null is true" --today 2026-12-22
```

- When a teach-back exposes a durable flawed mental model, call `log-misconception` (always increments `error_counts.conceptual`, resets SM-2 to `today + 1d`, clears `integrative_passed`, and drops `level` by 1 unless `--no-drop`). Do **not** also call `record-check --failed --error-type conceptual` for the same mistake — see the double-counting safeguard in [error-taxonomy.md](../references/error-taxonomy.md).
- **Local mode:** update `.learn/<topic-slug>.yaml` automatically on state changes (edit `active_framework` directly in canonical YAML subset format when switching; no CLI flag alters it).
- **Stateless chat mode:** keep state in memory; emit the full portable YAML block only on `save state`, session wrap-up, or major milestones.

## Framework Transitions

- **Cannot produce one concrete example after 2–3 probes** → [worked-examples.md](worked-examples.md).
- **Mechanism repaired and jargon stripped** → [socratic.md](socratic.md) for structured probing and qualifying checks.
- **Clean L4 compression achieved, pushing to L5** → [contrastive-transfer.md](contrastive-transfer.md).
- **Overdue review item surfaced (`next_review_date ≤ today`)** → [spaced-retrieval.md](spaced-retrieval.md).
- **Explicit learner command** → honor `switch to <framework>` immediately.
