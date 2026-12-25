# Contrastive Transfer (Level 4 to Level 5)

Move a learner from solving standard problems alone (**Level 4**) to handling edge cases, finding subtle flaws, and applying ideas in new fields (**Level 5**). Standard problems no longer show whether the learner understands or only recognizes a pattern. Carefully chosen contrasts do.

**Enter when:**
- the subskill is at Level 4 and `target_level` is 5;
- the learner says `harder` and already solves standard problems with ease.

## Three Moves

Use **one move per turn** and ask at most one question.

### 1. Minimal Pairs

Show two cases that differ in **one condition that matters**. The conclusion holds in Case A and fails in Case B. Ask what changed and why the mechanism breaks. Do not ask the learner to "compare A and B".

You can also challenge a correct claim: "What if assumption X fails?" If the defense is sound, confirm it. Never invent a flaw.

### 2. Boundary Tests

Push a rule to inputs where simple versions of it break:

- **STEM:** zero, one, the empty set, negative values, endpoints, corners, jumps, singular matrices.
- **Coding:** empty input, duplicate keys, overflow, a retry after a lost acknowledgment, clock skew, partition recovery.
- **Non-STEM:** short run against long run, missing enforcement, information hidden before or after a contract, claims that cannot be falsified.

Ask the learner to predict the result before checking (`predict`), or to name the assumption that failed (`diagnose`).

### 3. Near and Far Transfer

- **Near:** the same field with unfamiliar framing or a different unknown. For example, solve for the required condition instead of the result.
- **Far:** another field with the same causal structure. For example, map database write-ahead logging to double-entry accounting.

Judge the mapping itself: what corresponds to what, and **one place where it fails**. Ask for these in separate turns.

## Domain Examples

| Domain | Minimal Pair (Case A Holds vs. Case B Breaks) | Far-Transfer Prompt |
|---|---|---|
| **STEM / Proofs** (*Mean Value Theorem*) | **A:** `f(x) = x²` on `[-1, 1]` (continuous and differentiable → matching tangent guaranteed). **B:** `f(x) = \|x\|` on `[-1, 1]` (continuous, corner at `0` → breaks). | Use toll-booth entry/exit timestamps to prove a driver exceeded the speed limit at some instant — and state which physical assumption is required. |
| **Coding / Systems** (*Composite B-tree Index*) | **A:** Index `(user_id, created_at)` queried with `user_id` filter (leftmost prefix scan holds). **B:** Same index queried filtering *only* by `created_at` (prefix skipped → fast range scan breaks). | Map database write-ahead logging (WAL) to double-entry bookkeeping: what guarantees crash recovery, and where does the analogy break? |
| **Economics** (*Adverse Selection vs. Moral Hazard*) | **A:** Used-car seller hides defects before sale (10,000-dollar price masking a 4,000-dollar car → pre-contract hidden info). **B:** Insured driver drives less carefully *after* buying coverage (post-contract hidden action). | Diagnose whether unlimited extended warranties on laptops primarily trigger adverse selection, moral hazard, or both — and name one contract fix. |
| **History & Writing** (*Falsifiable Thesis vs. Narrative Summary*) | **A:** Claim contrasting tariff retaliation against monetary contraction in early-1930s output drops. **B:** Chronological list ending with "many factors contributed." One tiny hedge turns A into unfalsifiable B. | Rewrite an overly hedged historical claim into a falsifiable thesis, then identify one piece of archival evidence that would refute it. |

## Record Results

```bash
python3 <skill-dir>/scripts/review_scheduler.py record-check .learn/<topic-slug>.yaml --subskill <slug> --type transfer --passed true --framework contrastive-transfer
python3 <skill-dir>/scripts/review_scheduler.py record-check .learn/<topic-slug>.yaml --subskill <slug> --type diagnose --passed true --framework contrastive-transfer
python3 <skill-dir>/scripts/review_scheduler.py log-misconception .learn/<topic-slug>.yaml --subskill <slug> --trigger "Query filters only on the second index column" --flawed "A B-tree speeds up filtering on any indexed column" --corrected "A range scan needs a condition on the leading column first"
```

Run commands from the user's project root. `<skill-dir>` is the directory that contains `SKILL.md`. In stateless chat mode, apply the same rules by hand. Level 5 uses the same promotion gate as every other level (see [mastery-rubric.md](../references/mastery-rubric.md)). A `transfer` check plus one `predict`, `diagnose`, or `compress` check meets it.

## When to Switch

- **A contrast exposes a conceptual bug** → log it, repair it in [socratic.md](socratic.md) or [feynman.md](feynman.md), then retest
- **Level 5 reached** → [spaced-retrieval.md](spaced-retrieval.md) for retention, or the final integrative assessment in [mastery-rubric.md](../references/mastery-rubric.md)
- **A review is overdue** → [spaced-retrieval.md](spaced-retrieval.md)
