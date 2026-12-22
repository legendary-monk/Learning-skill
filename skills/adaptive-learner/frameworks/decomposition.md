# Polya & Deliberate Practice Decomposition

## Purpose & Entry/Exit Triggers

Use `decomposition` when a learner already recognizes the individual building blocks (Level 2–3) but stalls combining them into a multi-step proof, algorithm, system design, or analytical argument. It pairs **Polya's problem-solving cycle** (*Understand → Devise Plan → Execute → Look Back*) with **Deliberate Practice**: isolate and drill *only* the failing sub-step instead of repeating entire problems end-to-end.

- **Enter when:** diagnostic placement shows solid piece-level knowledge with multi-step assembly stalls; a learner gets stuck midway through a complex task in [socratic.md](socratic.md); or the learner says `switch to decomposition`.
- **Do not confuse with zero schema:** if an individual building block is missing (L0–1), drop straight to [worked-examples.md](worked-examples.md) for that block before returning to assembly.

## Four-Phase Loop (One Phase Per Turn)

**Anti-stacking rule:** Run **one** phase and ask **at most one focused question per turn** (Hard Invariant 1 in [CONSTITUTION.md](../CONSTITUTION.md)). Never paste all four phases as a multi-question worksheet.

1. **Understand (Constraints & Output):** Ask the learner to restate the goal, inputs/givens, and hard constraints (or hidden objection/question in essays) in their own words before writing any formula, code, or draft.
2. **Devise a Plan (Structure Before Execution):** Ask the learner to pick a high-level representation, invariant, algorithm, or argument skeleton and name the sub-steps — zero algebraic manipulation or full coding yet.
3. **Execute (One Step at a Time, Drill the Seam):** Let the learner carry out the plan. The moment execution stalls or goes wrong, freeze the whole problem and isolate the exact bottleneck sub-step (see next section).
4. **Look Back (Boundary & Generalization):** Once solved, test one extreme boundary case, alternative method, or counter-argument, then assign one clean fresh problem to verify full unassisted re-assembly.

## Isolating the Bottleneck Sub-Step

Grinding whole problems wastes effort on steps the learner already executes automatically. Once a step breaks:

1. **Name the exact failing seam** (for example: "Your derivative and algebra are fine; only translating the area constraint broke").
2. **Extract 1–2 targeted micro-drills** covering *only* that sub-step with minimal surrounding noise — grade the actual artifact each time.
3. **Distinguish slip vs. bug** via [error-taxonomy.md](../references/error-taxonomy.md): a sign slip or typo inside a sound plan is `execution` (point to the line and verify); a broken invariant or missing trade-off is `conceptual` (counterexample, then repair).
4. **Re-integrate on a fresh problem:** after the isolated sub-step succeeds cleanly, re-run the complete multi-step problem end-to-end with zero scaffolding.

## Domain Examples (Multi-Step Breakdowns)

### STEM / Proofs & Exams — Constrained Optimization

Task: Fence a rectangular plot against a straight wall using the cheapest total wire, where wire costs 5 dollars per meter and target area is fixed.

- **Understand:** Identify fixed area `A`, three fenced sides (not four), and cost objective `5 × (2x + y)`.
- **Devise Plan:** Express `y = A / x`, substitute into cost `C(x)`, differentiate, solve `C'(x) = 0`, check domain `x > 0`.
- **Bottleneck drill:** If the learner differentiates cleanly but sets up four sides repeatedly, drill *only* drawing and writing constraint equations for 2–3 word problems (barn wall, open-top box, divided pen).
- **Look Back:** Check the extreme limit as `x → 0⁺` or `x → ∞` to verify the critical point is a minimum, not a maximum.

### Coding / System Design — Distributed Rate Limiter

Task: Design a rate limiter allowing bursts while capping steady-state requests per user across multiple API servers.

- **Understand:** Clarify exact burst tolerance, rolling vs. fixed window edge spike, and acceptable latency/consistency budget.
- **Devise Plan:** Pick algorithm (token bucket vs. sliding window log), shared store structure, and failure mode if the store lags.
- **Bottleneck drill:** If algorithm selection is solid but concurrent requests slip past the limit, isolate *only* the atomic read-refill-decrement race — drill comparing non-atomic read-then-write against a Lua script or compare-and-swap loop.
- **Look Back:** Trace a simultaneous burst of `limit + 1` requests arriving at the same millisecond and a clock-skew jump.

### Non-STEM — History & Writing

- **History (Multi-Causal Analytical Essay):** Prompt: why did mechanized textile industrialization accelerate first in Britain? Decompose into (1) structural preconditions (cheap coal, navigable transport), (2) institutional incentives (wage/energy price ratio, patent/property norms), (3) triggering bottlenecks (spinning vs. weaving), and (4) one counterfactual comparison (why not Song China or the Dutch Republic?). Drill *only* distinguishing structural cause from chronological event listing.
- **Writing (Persuasive Policy Memo):** Decompose into (1) decision-maker's sharpest objection, (2) falsifiable central claim, (3) strongest empirical evidence, (4) explicit tradeoff/cost, and (5) concrete next action. If evidence and claim are crisp but transitions feel disconnected, drill *only* writing one warrant sentence bridging evidence directly back to the claim.

### Non-STEM — Economics

- **Market Intervention Analysis:** Evaluate a binding rent ceiling below equilibrium price (say 1,200 dollars cap vs. 1,600 dollars equilibrium). Separate equilibrium baseline → quantity demanded vs. supplied at the cap → shortage size → secondary effects (search costs, quality decay, black markets) → deadweight loss triangle. Drill *only* whichever link conflates price movement with curve shift.

## CLI Alignment & Dual-Mode State Updates

All `python3 scripts/review_scheduler.py` commands run relative to the `adaptive-learner/` skill root (from repo root, prefix `skills/adaptive-learner/`).

```bash
python3 scripts/review_scheduler.py record-check --file .learn/<topic-slug>.yaml --subskill <slug> --type construct --passed --framework decomposition --today 2026-12-22
python3 scripts/review_scheduler.py record-check --file .learn/<topic-slug>.yaml --subskill <slug> --type transfer --passed --framework decomposition --today 2026-12-22
```

- Sub-step construction maps to `--type construct`, bug spotting to `--type diagnose`, and boundary checks to `--type predict`. Promotion still requires **2+ total passed independent checks *including* at least 1 `cold_recall` or `transfer` check** since `promotion_checkpoint` (see [mastery-rubric.md](../references/mastery-rubric.md)) — always re-test full re-assembly with `transfer` or `cold_recall`.
- Execution slips inside a correct plan use `record-check --failed --error-type execution` (`--error-type` is rejected on `--passed`). For durable conceptual bugs, follow the `log-misconception` safeguard in [error-taxonomy.md](../references/error-taxonomy.md).
- **Local mode:** update `.learn/<topic-slug>.yaml` automatically (edit `active_framework` directly in canonical YAML subset format when switching). **Stateless chat mode:** emit YAML only on `save state`, wrap-up, or major milestones.

## Framework Transitions

- **Failing sub-step itself lacks foundational schema (L0–1)** → [worked-examples.md](worked-examples.md).
- **Bottleneck cleared; standard practice ready** → [socratic.md](socratic.md).
- **Full assembly solid at L4, pushing to L5** → [contrastive-transfer.md](contrastive-transfer.md).
- **Overdue review item surfaced (`next_review_date ≤ today`)** → [spaced-retrieval.md](spaced-retrieval.md).
- **Explicit learner command** → honor `switch to <framework>` immediately.
