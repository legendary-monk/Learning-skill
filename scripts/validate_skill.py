#!/usr/bin/env python3
"""Zero-dependency validator for skills/adaptive-learner/."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "adaptive-learner"

REQUIRED_FILES = [
    "SKILL.md",
    "CONSTITUTION.md",
    "frameworks/socratic.md",
    "frameworks/worked-examples.md",
    "frameworks/feynman.md",
    "frameworks/decomposition.md",
    "frameworks/spaced-retrieval.md",
    "frameworks/contrastive-transfer.md",
    "references/diagnostic-protocol.md",
    "references/error-taxonomy.md",
    "references/grader.md",
    "references/mastery-rubric.md",
    "references/source-reading.md",
    "references/textbook-method.md",
    "schemas/state.schema.yaml",
    "scripts/review_scheduler.py",
    "evals/scenarios.yaml",
]

REQUIRED_SCHEMA_KEYS = [
    "schema_version",
    "topic",
    "target_level",
    "active_framework",
    "integrative_passed",
    "updated_at",
    "subskills",
    "error_counts",
    "misconceptions",
]

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")
DOLLAR_NUM_RE = re.compile(r"(?<!\\)\$[0-9]+")


def validate(skill_dir: Path = SKILL_DIR) -> list[str]:
    errors: list[str] = []

    for rel in REQUIRED_FILES:
        if not (skill_dir / rel).is_file():
            errors.append(f"Missing required file: {rel}")

    skill_md = skill_dir / "SKILL.md"
    if skill_md.is_file():
        text = skill_md.read_text(encoding="utf-8")
        lines = text.splitlines()
        if len(lines) >= 150:
            errors.append(f"SKILL.md must be < 150 lines (got {len(lines)})")

        # YAML frontmatter
        if not text.startswith("---\n"):
            errors.append("SKILL.md missing YAML frontmatter start '---'")
        else:
            end = text.find("\n---\n", 4)
            if end == -1:
                errors.append("SKILL.md missing YAML frontmatter closing '---'")
            else:
                fm = text[4:end]
                name_m = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE)
                desc_m = re.search(r"^description:\s*(.+)$", fm, re.MULTILINE)
                if not name_m or name_m.group(1).strip().strip('"\'') != "adaptive-learner":
                    errors.append("SKILL.md frontmatter 'name' must be 'adaptive-learner'")
                if not desc_m:
                    errors.append("SKILL.md frontmatter missing 'description'")
                else:
                    desc = desc_m.group(1).strip().strip('"\'')
                    if len(desc) >= 1000:
                        errors.append(f"SKILL.md description must be < 1000 chars (got {len(desc)})")
                    if "do not use" not in desc.lower() and "don't use" not in desc.lower():
                        errors.append("SKILL.md description missing explicit negative trigger")
                    if "use when" not in desc.lower():
                        errors.append("SKILL.md description missing explicit positive trigger")

        # Unescaped $N safety
        bad_dollars = DOLLAR_NUM_RE.findall(text)
        if bad_dollars:
            errors.append(f"SKILL.md contains unescaped $N placeholders: {bad_dollars}")

    # Relative links in every Markdown file
    for md in sorted(skill_dir.rglob("*.md")):
        for m in LINK_RE.finditer(md.read_text(encoding="utf-8")):
            target = m.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            if not (md.parent / target).exists():
                errors.append(f"{md.relative_to(skill_dir).as_posix()} broken relative link: {target}")

    const_md = skill_dir / "CONSTITUTION.md"
    if const_md.is_file():
        c_lines = const_md.read_text(encoding="utf-8").splitlines()
        if len(c_lines) >= 250:
            errors.append(f"CONSTITUTION.md must be < 250 lines (got {len(c_lines)})")

    schema_yaml = skill_dir / "schemas" / "state.schema.yaml"
    if schema_yaml.is_file():
        st = schema_yaml.read_text(encoding="utf-8")
        for key in REQUIRED_SCHEMA_KEYS:
            if not re.search(rf"\b{re.escape(key)}\b", st):
                errors.append(f"state.schema.yaml missing key: {key}")

    evals_yaml = skill_dir / "evals" / "scenarios.yaml"
    if evals_yaml.is_file():
        et = evals_yaml.read_text(encoding="utf-8")
        ids = re.findall(r"^\s*-\s*id:\s*(\S+)", et, re.MULTILINE)
        if len(ids) < 10:
            errors.append(f"evals/scenarios.yaml must have >= 10 scenarios (got {len(ids)})")
        for req_field in ("category:", "user_prompt:", "prior_state:", "expected_behavior:", "failure_conditions:"):
            count = len(re.findall(rf"^\s*{re.escape(req_field)}", et, re.MULTILINE))
            if count < len(ids):
                errors.append(f"evals/scenarios.yaml missing '{req_field}' in some scenario ({count}/{len(ids)})")

    return errors


def main() -> int:
    errs = validate()
    if errs:
        print("VALIDATION FAILED:", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        return 1
    skill_lines = len((SKILL_DIR / "SKILL.md").read_text(encoding="utf-8").splitlines())
    const_lines = len((SKILL_DIR / "CONSTITUTION.md").read_text(encoding="utf-8").splitlines())
    print(f"VALIDATION PASSED: SKILL.md={skill_lines} lines, CONSTITUTION.md={const_lines} lines, all {len(REQUIRED_FILES)} files valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
