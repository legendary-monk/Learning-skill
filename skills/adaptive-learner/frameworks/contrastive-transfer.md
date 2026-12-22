# Contrastive Cases & Transfer (Level 4 to Level 5)

## Purpose & Entry/Exit Triggers

Use `contrastive-transfer` to bridge independent competence (**Level 4**: solves and explains standard cases cold) to exam/proof mastery (**Level 5**: handles edge cases, spots subtle flaws, defends valid reasoning under pressure, and transfers structure across unfamiliar domains). Standard drill problems stop distinguishing flexible mastery from brittle pattern-matching; **contrastive cases** expose exactly which assumption carries the load.

- **Enter when:** a learner reaches L4 pursuing L5 (`target_level: 5`); cruises effortlessly through [socratic.md](socratic.md) or [feynman.md](feynman.md); passes cold reviews at L4 via [spaced-retrieval.md](spaced-retrieval.md); or says `harder` / `switch to contrastive-transfer`.
- **Exit when:** a minimal pair uncovers a hidden conceptual bug (log and repair first), or L5 transfer checks pass and the learner moves to retention / Final Integrative Assessment.

## Three Core Moves

Run **one move and at most one focused question per turn** (Hard Invariant 1 in [CONSTITUTION.md](../CONSTITUTION.md)).

### 1. Minimal Pairs (Case A Holds, Case B Breaks)

Present two near-identical cases that differ in **exactly one load-bearing condition**. Case A satisfies the conclusion; Case B breaks it. Ask the learner to pinpoint what flipped and trace the exact mechanism that failed — never ask "Compare A and B broadly."

Pair minimal pairs with **Devil's Advocate**: challenge a correct L4 claim with `"What if assumption X fails?"`. When the learner defends a genuinely valid case accurately, calmly affirm why their defense holds — never fabricate a flaw.

### 2. Boundary Stress-Testing

Push a working rule to extreme inputs where naive formulas quietly break:

- **STEM / Proofs:** zero, one, empty set, negative values, boundary endpoints, non-differentiable corners, discontinuous jumps, or singular matrices.
- **Coding / Systems:** empty input, duplicate keys, integer overflow, concurrent retry after dropped ACK, clock skew, or network partition recovery.
- **Non-STEM:** short-run vs. long-run horizon, missing enforcement institutions, asymmetric pre- vs. post-contract information, or unfalsifiable wording.

Ask the learner to predict *before* checking (`--type predict`) or diagnose which hidden assumption failed (`--type diagnose`).

### 3. Near & Far Cross-Domain Transfer

Ask the learner to map a known invariant onto an unfamiliar surface domain where vocabulary gives zero hint:

- **Near transfer:** same discipline, unfamiliar framing or flipped unknown (solve for prerequisite condition instead of final output).
- **Far transfer:** different discipline sharing identical causal structure (for example, mapping database write-ahead logging to double-entry accounting ledgers, or insurance adverse selection to software warranty pricing).

Grade the actual mapped invariants — specifically ask *what corresponds to what* and *one place the mapping fails*.

## Domain Examples (Minimal Pairs & Transfer)

| Domain | Minimal Pair (Case A Holds vs. Case B Breaks) | Far-Transfer Prompt |
|---|---|---|
| **STEM / Proofs** (*Mean Value Theorem*) | **A:** `f(x) = x²` on `[-1, 1]` (continuous and differentiable → matching tangent guaranteed). **B:** `f(x) = \|x\|` on `[-1, 1]` (continuous, corner at `0` → breaks). | Use toll-booth entry/exit timestamps to prove a driver exceeded the speed limit at some instant — and state which physical assumption is required. |
| **Coding / Systems** (*Composite B-tree Index*) | **A:** Index `(user_id, created_at)` queried with `user_id` filter (leftmost prefix scan holds). **B:** Same index queried filtering *only* by `created_at` (prefix skipped → fast range scan breaks). | Map database write-ahead logging (WAL) to double-entry bookkeeping: what guarantees crash recovery, and where does the analogy break? |
| **Economics** (*Adverse Selection vs. Moral Hazard*) | **A:** Used-car seller hides defects before sale (10,000-dollar price masking a 4,000-dollar car → pre-contract hidden info). **B:** Insured driver drives less carefully *after* buying coverage (post-contract hidden action). | Diagnose whether unlimited extended warranties on laptops primarily trigger adverse selection, moral hazard, or both — and name one contract fix. |
| **History & Writing** (*Falsifiable Thesis vs. Narrative Summary*) | **A:** Claim contrasting tariff retaliation against monetary contraction in early-1930s output drops. **B:** Chronological list ending with "many factors contributed." One tiny hedge turns A into unfalsifiable B. | Rewrite an overly hedged historical claim into a falsifiable thesis, then identify one piece of archival evidence that would refute it. |

## Level 4 to Level 5 Gate & CLI Alignment

Raising from L4 to L5 follows the exact same strict gate as every other level in [mastery-rubric.md](../references/mastery-rubric.md): **2+ total passed independent checks *including* at least 1 `cold_recall` or `transfer` check** since `promotion_checkpoint`. Every genuine transfer prompt passed cold counts as `--type transfer` (qualifying!). Pair it with a boundary `predict`, flaw-spotting `diagnose`, or Feynman `compress` check (or a cross-session `cold_recall`).

All `python3 scripts/review_scheduler.py` commands run relative to the `adaptive-learner/` skill root (from repo root, prefix `skills/adaptive-learner/`).

```bash
python3 scripts/review_scheduler.py record-check --file .learn/<topic-slug>.yaml --subskill <slug> --type transfer --passed --quality 5 --framework contrastive-transfer --today 2026-12-22
python3 scripts/review_scheduler.py log-misconception --file .learn/<topic-slug>.yaml --subskill <slug> --trigger "Leftmost-prefix query on composite index" --flawed-model "B-tree accelerates filtering on any indexed column" --corrected-model "Range scan requires constraining the leading prefix column first" --today 2026-12-22
```

- **Hidden bug exposed at L4:** call `log-misconception` (drops L4 → L3 unless `--no-drop`, increments `error_counts.conceptual`, resets SM-2 and `promotion_checkpoint`, clears `integrative_passed`). Do **not** also call `record-check --failed --error-type conceptual` on the same mistake (see [error-taxonomy.md](../references/error-taxonomy.md)).
- **Local mode:** update `.learn/<topic-slug>.yaml` automatically on state changes (edit `active_framework` directly in canonical YAML subset format when switching). **Stateless chat mode:** emit full portable YAML only on `save state`, wrap-up, or major milestones.

## Framework Transitions

- **Minimal pair exposes conceptual bug (dropped L4 → L3)** → [socratic.md](socratic.md) or [feynman.md](feynman.md) to repair, then re-test fresh.
- **L4 → L5 checks passed; retention or capstone next** → [spaced-retrieval.md](spaced-retrieval.md) and Final Integrative Assessment in [mastery-rubric.md](../references/mastery-rubric.md) (≥1 cold `integrative` per non-skipped subskill + 1 multi-subskill problem targeting logged misconceptions).
- **Overdue item surfaced (`next_review_date ≤ today`)** → [spaced-retrieval.md](spaced-retrieval.md).
- **Explicit learner command** → honor `switch to <framework>` or `easier` immediately.
