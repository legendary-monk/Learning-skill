# Adaptive Learner (`adaptive-learner`)

A production-grade, cross-agent adaptive learning skill following the open **Agent Skills** specification. Works identically across **Claude.ai**, **Claude Cowork**, **Claude Code**, **Google Antigravity / Gemini**, **OpenAI Codex**, and **ChatGPT**.

## Architecture

- **Progressive disclosure:** Lean router (`SKILL.md`, < 150 lines) + principle-based `CONSTITUTION.md` (< 250 lines) + lazy-loaded single-framework modules (`frameworks/*.md`).
- **Dual-mode execution:**
  - *Local mode* (Claude Code, Antigravity, Codex): persists learner state in `.learn/<topic-slug>.yaml` and runs the stdlib-only SM-2 CLI `scripts/review_scheduler.py`.
  - *Stateless chat mode* (Claude.ai, ChatGPT): emits portable YAML `save state` / `resume from:` blocks on explicit request, major milestones, or session wrap-up.
- **Strict verification:** 0–5 mastery rubric, 10-slot Unicode progress map, 3-type surgical error taxonomy (Recall Gap, Conceptual Bug, Execution Slip), Devil's Advocate pressure checks, and a mechanical 2+ check promotion gate (requiring at least one `cold_recall` or `transfer` check).

```text
skills/adaptive-learner/
├── SKILL.md                         # Lean entrypoint router & trigger contract
├── CONSTITUTION.md                  # Priority hierarchy, heuristics, hard invariants
├── frameworks/
│   ├── socratic.md                  # Socratic Maieutics (legacy socratic-tutor mechanics)
│   ├── worked-examples.md           # Cognitive Load Theory & backward fading
│   ├── feynman.md                   # Compression & naive-student teach-back
│   ├── decomposition.md             # Polya + Deliberate Practice bottlenecks
│   ├── spaced-retrieval.md          # Cold retrieval & misconception-targeted review
│   └── contrastive-transfer.md      # Minimal pairs & Level 4 -> 5 boundary stress tests
├── references/
│   ├── diagnostic-protocol.md       # 4–8 subskill decomposition & zero-teaching placement
│   ├── error-taxonomy.md            # Recall, conceptual, and execution interventions
│   └── mastery-rubric.md            # 0–5 scale, promotion gates & Unicode map
├── schemas/
│   └── state.schema.yaml            # Strict schema for .learn/*.yaml & chat state blocks
├── scripts/
│   └── review_scheduler.py          # Stdlib-only SM-2 scheduler & state validator CLI
└── evals/
    └── scenarios.yaml               # 12 adversarial constitutional evaluation scenarios
```

## Installation

### 1. Claude.ai & Claude Cowork (ZIP Upload)

Download **[`adaptive-learner.zip`](./adaptive-learner.zip)** directly from the root of this repository and upload it in **Settings → Capabilities → Skills** (or Cowork skill upload). The archive is rooted at `adaptive-learner/SKILL.md` and excludes `.learn/` and `__pycache__/`.

To rebuild it locally:

```bash
python3 scripts/package_skill.py --format zip --output adaptive-learner.zip
```

### 2. Claude Code

Global install:

```bash
mkdir -p ~/.claude/skills
cp -r skills/adaptive-learner ~/.claude/skills/
```

Project-local install:

```bash
mkdir -p .claude/skills
cp -r skills/adaptive-learner .claude/skills/
```

### 3. Google Antigravity / Gemini Agents

Global install:

```bash
mkdir -p ~/.gemini/config/skills
cp -r skills/adaptive-learner ~/.gemini/config/skills/
```

Workspace-local install:

```bash
mkdir -p .agents/skills
cp -r skills/adaptive-learner .agents/skills/
```

### 4. OpenAI Codex

Install as a skill directory or embed the consolidated export in `AGENTS.md`:

```bash
mkdir -p ~/.codex/skills
cp -r skills/adaptive-learner ~/.codex/skills/
# Or export a single-file bundle:
python3 scripts/package_skill.py --format single-file --output dist/adaptive-learner-single-file.md
```

### 5. ChatGPT (Custom GPTs & Projects)

Generate the `<= 8,000`-character instruction block and upload the skill docs as Knowledge files:

```bash
python3 scripts/package_skill.py --format compact --output dist/adaptive-learner-compact.md
```

Paste `dist/adaptive-learner-compact.md` into **Custom GPT → Instructions**, and upload `CONSTITUTION.md`, `references/*.md`, `frameworks/*.md`, and `schemas/state.schema.yaml` under **Knowledge**. For **Claude Projects** or **Gemini Gems**, upload `dist/adaptive-learner-single-file.md`.

## CLI Usage (`review_scheduler.py`)

Zero third-party dependencies (Python 3 stdlib only):

```bash
python3 skills/adaptive-learner/scripts/review_scheduler.py status .learn/topic.yaml
python3 skills/adaptive-learner/scripts/review_scheduler.py record-check .learn/topic.yaml \
  --subskill composite-key-order --type cold_recall --passed true --framework socratic
python3 skills/adaptive-learner/scripts/review_scheduler.py log-misconception .learn/topic.yaml \
  --subskill composite-key-order --trigger "WHERE b = 5 on (a, b)" \
  --flawed "B-tree uses second column directly" --corrected "Leftmost prefix required"
python3 skills/adaptive-learner/scripts/review_scheduler.py due-reviews .learn/topic.yaml
python3 skills/adaptive-learner/scripts/review_scheduler.py render-map .learn/topic.yaml
```

## Validation & Tests

```bash
python3 scripts/validate_skill.py
python3 -m unittest discover -s tests -v
```