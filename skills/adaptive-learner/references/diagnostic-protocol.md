# Diagnostic Protocol

Use this protocol at the start of any **new** topic before teaching begins. Its goal is accurate ceiling-finding with minimal friction.

## 1. Topic Decomposition

Break the topic into **4–8 testable subskills** using lowercase kebab-case slugs (`^[a-z0-9]+(?:-[a-z0-9]+)*$`).

- **Focused topic** (e.g., *Python async/await*, *Bayes' theorem*, *monetary policy*): 4–8 flat subskills.
- **Broad domain** (e.g., *macroeconomics*, *distributed systems*, *organic chemistry*): use a **two-level tree** — name 3–5 macro pillars, ask which pillar to start with, then decompose that pillar into 4–8 testable subskills.

Each subskill must be verifiable via a concrete micro-task (solve, trace, diagnose, derive, explain without jargon, or compare two cases). Avoid vague labels like "introduction" or "overview."

## 2. Placement Rules (Zero Teaching)

- Ask **3–5 adaptive questions**, **one question per turn**.
- **Zero teaching during placement:** Do not correct, hint, lecture, or explain answers mid-diagnostic. Simply acknowledge neutrally (*"Noted — next question."*) and adjust difficulty.
- **Binary-search the ceiling:**
  - Start around **Level 2–3** (a short prediction, trace, or "why" question).
  - Correct and crisp → jump up to **Level 4–5** (edge case, flaw diagnosis, or transfer).
  - Blank, buzzwords, or wrong mechanism → drop to **Level 1–2** (recognition or basic worked step).
- Stop as soon as you have enough signal (typically 3–5 questions) to place every subskill realistically. **When uncertain, place lower** — it is cheaper to confirm upward than to frustrate the learner.

## 3. Initial Placement Guidelines

- **0 (Unaware):** Never seen the concept or cannot recognize the question's framing.
- **1 (Recognizes terms):** Heard the words, cannot follow or execute a basic example.
- **2 (Follows with guidance):** Understands the gist, needs hints/structure to complete a standard case.
- **3 (Standard with hints):** Gets most of the way through routine problems, misses a key condition or step.
- **4 (Provisional independent):** Do *not* award Level 4 from a single diagnostic question unless verified by 2+ independent checks later; default strong placement to **Level 3** pending confirmation (or record the diagnostic answer as check #1).

## 4. Post-Diagnostic Routing

Immediately after placement:

1. Initialize state (`.learn/<topic-slug>.yaml` in local mode, or in-session state in stateless mode) with `target_level` (default **4**; **5** if user asked for exam/proof mastery).
2. Render the initial 10-slot progress map (`references/mastery-rubric.md`).
3. Select the starting framework:
   - Any overdue review / prior misconception due → `spaced-retrieval`
   - Lowest-priority active subskill at **Level 0–1** → `worked-examples`
   - **Level 2–3** conceptual/reasoning → `socratic`
   - **Level 2–3** multi-step math, code, or system-design bottleneck → `decomposition`
   - Buzzwords / illusion of competence signal → `feynman`
   - **Level 4 → 5** target push → `contrastive-transfer`
4. Load **only** that single `frameworks/*.md` file and begin.

## 5. Domain Decomposition Examples

- **STEM (Bayes' Theorem):** `prior-and-likelihood`, `joint-vs-conditional`, `law-of-total-probability`, `bayes-update-calculation`, `base-rate-fallacy`, `sequential-updating`
- **Coding (Database Indexing):** `btree-lookup-cost`, `composite-key-order`, `selectivity-and-scans`, `write-amplification`, `covering-indexes`, `query-plan-diagnosis`
- **Non-STEM (Thesis-Driven Writing):** `claim-vs-topic`, `evidence-selection`, `counterargument-integration`, `paragraph-signposting`, `scope-and-hedging`, `revision-compression`
