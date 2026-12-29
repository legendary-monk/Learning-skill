# Decomposition

Help a learner who knows the parts but cannot combine them into a proof, program, design, or argument. Work through the problem in phases, then drill **only** the step that fails.

**Enter when** the subskill is at Level 2–3 and the learner stalls partway through a multi-step task.

**Do not use** when one of the parts is itself unknown (Level 0–1). Teach that part in [worked-examples.md](worked-examples.md) first.

## Four Phases

Run **one phase per turn** and ask at most one question. Do not hand over all four phases as a worksheet.

1. **Understand.** The learner restates the goal, the givens, and the constraints. No formulas, code, or drafts yet.
2. **Plan.** The learner picks an approach (a representation, algorithm, or argument outline) and names the sub-steps. No calculation or full code yet. If no approach comes to mind after a real attempt, offer one strategy from [textbook-method.md](../references/textbook-method.md), Section 2.
3. **Execute.** The learner carries out the plan. When a step stalls or goes wrong, stop and drill that step.
4. **Look back.** The learner tests one extreme case, another method, or a counterargument. Ask for the crux: the one idea that made the solution work. Then assign a new problem to solve alone from start to finish.

## Drill the Failing Step

Repeating whole problems spends effort on steps that already work. Instead:

1. **Name the step that broke:** "Your derivative and algebra are fine. The area constraint was translated wrongly."
2. **Give 1–2 short drills** on that step only. Judge the actual work each time.
3. **Separate slips from bugs** with [error-taxonomy.md](../references/error-taxonomy.md). A sign error in a sound plan is an execution slip. A broken invariant or ignored trade-off is a conceptual bug.
4. **Return to a full problem,** new and without support.

## Domain Examples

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

## Record Results

```bash
python3 <skill-dir>/scripts/review_scheduler.py record-check .learn/<topic-slug>.yaml --subskill <slug> --type construct --passed true --framework decomposition
python3 <skill-dir>/scripts/review_scheduler.py record-check .learn/<topic-slug>.yaml --subskill <slug> --type transfer --passed true --framework decomposition
```

Run commands from the user's project root. `<skill-dir>` is the directory that contains `SKILL.md`. In stateless chat mode, apply the same rules by hand. Record a sub-step built alone as `construct`, a flaw found as `diagnose`, and a boundary prediction as `predict`. A full solution in an unfamiliar context is `transfer`, which qualifies for promotion.

## When to Switch

- **The failing step depends on a missing concept** → [worked-examples.md](worked-examples.md)
- **The step is repaired and routine practice comes next** → [socratic.md](socratic.md)
- **Full solutions are solid at Level 4, aiming for Level 5** → [contrastive-transfer.md](contrastive-transfer.md)
- **A review is overdue** → [spaced-retrieval.md](spaced-retrieval.md)
