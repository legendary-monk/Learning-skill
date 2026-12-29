# Adaptive Learner (`adaptive-learner`)

An adaptive tutoring skill that follows the open **Agent Skills** specification. It diagnoses the learner's level, teaches with one framework at a time, verifies mastery with independent checks, and schedules spaced reviews. It supports **Claude.ai**, **Claude Cowork**, **Claude Code**, **Google Antigravity / Gemini**, **OpenAI Codex**, and **ChatGPT**.

## How It Works

- **Loads only what it needs.** `SKILL.md` routes the session, `CONSTITUTION.md` sets the priorities, and one `frameworks/*.md` file guides each stage.
- **Runs in two modes.**
  - *Local mode* (Claude Code, Antigravity, Codex): saves learner state in `.learn/<topic-slug>.yaml` and runs the SM-2 scheduler `scripts/review_scheduler.py`.
  - *Stateless chat mode* (Claude.ai, ChatGPT): prints portable YAML for `save state` and `resume from:`.
- **Verifies before it promotes.** A level rises only after 2 or more passed checks since the last level change, including at least one `cold_recall` or `transfer` check. A topic is complete only after a final integrative assessment.
- **Grades high-stakes checks separately.** Where the platform allows it, an agent that never saw the lesson grades the checks for Levels 4 and 5 and the final assessment.
- **Rewards waiting, not cramming.** Only a pass on or after the due date lengthens a review interval.

```text
skills/adaptive-learner/
├── SKILL.md                         # Entry point: triggers, routing, commands
├── CONSTITUTION.md                  # Priorities, tension rules, hard rules
├── NOTICE.md                        # License of adapted third-party material
├── frameworks/
│   ├── socratic.md                  # One guiding question at a time
│   ├── worked-examples.md           # Full examples, then fading support
│   ├── feynman.md                   # Plain-language teach-back
│   ├── decomposition.md             # Phased problem solving & step drills
│   ├── spaced-retrieval.md          # Cold retrieval & misconception-targeted review
│   └── contrastive-transfer.md      # Minimal pairs & Level 4 -> 5 boundary stress tests
├── references/
│   ├── diagnostic-protocol.md       # Subskill split & placement questions
│   ├── error-taxonomy.md            # Error types, responses & logging
│   ├── grader.md                    # Separate grader for high-stakes checks & disputes
│   ├── mastery-rubric.md            # 0–5 scale, promotion gate, schedule & map
│   ├── source-reading.md            # Learning from a book, course or docs
│   └── textbook-method.md           # Chapter path (Verma) & problem solving (Zeitz)
├── schemas/
│   └── state.schema.yaml            # Strict schema for .learn/*.yaml & chat state blocks
├── scripts/
│   └── review_scheduler.py          # Stdlib-only SM-2 scheduler & state validator CLI
└── evals/
    └── scenarios.yaml               # 15 adversarial evaluation scenarios
```

## Installation

### 1. Claude.ai & Claude Cowork (ZIP Upload)

Download **[`adaptive-learner.zip`](./adaptive-learner.zip)** directly from the root of this repository and upload it in **Settings → Capabilities → Skills** (or Cowork skill upload). The archive is rooted at `adaptive-learner/SKILL.md` and excludes `.learn/` and `__pycache__/`.

Rebuild it after every change to `skills/adaptive-learner/`. A test fails if the archive is out of date:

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
python3 skills/adaptive-learner/scripts/review_scheduler.py log-error .learn/topic.yaml --type recall
python3 skills/adaptive-learner/scripts/review_scheduler.py due-reviews .learn/topic.yaml
python3 skills/adaptive-learner/scripts/review_scheduler.py render-map .learn/topic.yaml
```

## Credits

The teaching order and problem-solving method follow H. C. Verma, *Concepts of Physics*, and Paul Zeitz, *The Art and Craft of Problem Solving*. The skill describes their methods in its own words and contains no text or problems from the books.

The separate grader, source reading, and early-pass and weak-prerequisite rules are adapted from [learning-system-template](https://github.com/RammohanSharmaGit/learning-system-template) (MIT). See [NOTICE.md](skills/adaptive-learner/NOTICE.md).

## Validation & Tests

```bash
python3 scripts/validate_skill.py
python3 -m unittest discover -s tests -v
```
