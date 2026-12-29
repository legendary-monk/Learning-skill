#!/usr/bin/env python3
"""Deterministic SM-2 spaced-review scheduler & state validator for adaptive-learner.

Stdlib-only Python 3 CLI (zero third-party pip dependencies).
Supports canonical YAML subset (matching schemas/state.schema.yaml) and JSON fallback.

Subcommands:
  status            Show overall mastery, error counts, misconceptions, and validation status
  record-check      Record an independent check, update SM-2 schedule, and enforce promotion/demotion
  log-misconception Log or increment a misconception, count it, and schedule a review by tomorrow
  log-error         Increment error_counts.recall or error_counts.execution
  due-reviews       List subskills due for review on or before --today
  render-map        Render the 10-slot Unicode progress map inside a fenced block
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"
VALID_FRAMEWORKS = (
    "worked-examples",
    "socratic",
    "feynman",
    "decomposition",
    "spaced-retrieval",
    "contrastive-transfer",
)
VALID_CHECK_TYPES = (
    "cold_recall",
    "transfer",
    "predict",
    "diagnose",
    "construct",
    "compress",
    "integrative",
)
QUALIFYING_CHECK_TYPES = ("cold_recall", "transfer")

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
TS_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}(?:T[0-9]{2}:[0-9]{2}:[0-9]{2}Z)?$")
ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")
BOOL_LIKE = {"true", "false", "yes", "no", "on", "off", "null", "~"}

TOP_REQUIRED = (
    "schema_version",
    "topic",
    "target_level",
    "active_framework",
    "integrative_passed",
    "updated_at",
    "subskills",
    "error_counts",
    "misconceptions",
)
SUBSKILL_REQUIRED = (
    "level",
    "independent_checks",
    "promotion_checkpoint",
    "effective_frameworks",
    "next_review_date",
    "ease_factor",
    "interval_days",
    "repetitions",
    "skipped",
    "integrative_passed",
)
CHECK_REQUIRED = ("type", "date", "passed", "framework")
MISCONCEPTION_REQUIRED = (
    "id",
    "subskill",
    "trigger",
    "flawed_model",
    "corrected_model",
    "times_missed",
    "last_tested",
)


# ---------------------------------------------------------------------------
# Minimal strict YAML subset parser & canonical serializer (stdlib only)
# ---------------------------------------------------------------------------

def _strip_comment(line: str) -> str:
    in_s = in_d = False
    esc = False
    for i, ch in enumerate(line):
        if esc:
            esc = False
            continue
        if in_d:
            if ch == "\\":
                esc = True
            elif ch == '"':
                in_d = False
        elif in_s:
            if ch == "'":
                in_s = False
        else:
            # A quote opens a string only at a token start; "don't" is plain text.
            at_token_start = i == 0 or line[i - 1].isspace() or line[i - 1] in "[{,"
            if ch == '"' and at_token_start:
                in_d = True
            elif ch == "'" and at_token_start:
                in_s = True
            elif ch == "#" and (i == 0 or line[i - 1].isspace()):
                return line[:i].rstrip()
    return line.rstrip()


def _parse_scalar(raw: str) -> Any:
    s = raw.strip()
    if s == "":
        return ""
    if s == "{}":
        return {}
    if s == "[]":
        return []
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(p) for p in _split_flow(inner)]
    if s.startswith("{") and s.endswith("}"):
        inner = s[1:-1].strip()
        if not inner:
            return {}
        out: dict[str, Any] = {}
        for part in _split_flow(inner):
            k, v = _split_key_val(part)
            if k in out:
                raise ValueError(f"Duplicate key: {k!r}")
            out[k] = _parse_scalar(v)
        return out
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        return json.loads(s)
    if len(s) >= 2 and s[0] == "'" and s[-1] == "'":
        return s[1:-1].replace("''", "'")
    low = s.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if low in ("null", "~"):
        return None
    if re.fullmatch(r"-?[0-9]+", s):
        return int(s)
    if re.fullmatch(r"-?[0-9]+\.[0-9]+(?:[eE][+-]?[0-9]+)?", s) or re.fullmatch(
        r"-?[0-9]+[eE][+-]?[0-9]+", s
    ):
        return float(s)
    return s


def _split_flow(s: str) -> list[str]:
    parts: list[str] = []
    cur: list[str] = []
    depth = 0
    in_s = in_d = esc = False
    for ch in s:
        if esc:
            cur.append(ch)
            esc = False
            continue
        if in_d:
            cur.append(ch)
            if ch == "\\":
                esc = True
            elif ch == '"':
                in_d = False
            continue
        if in_s:
            cur.append(ch)
            if ch == "'":
                in_s = False
            continue
        if ch == '"':
            in_d = True
        elif ch == "'":
            in_s = True
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append("".join(cur).strip())
            cur = []
            continue
        cur.append(ch)
    if "".join(cur).strip():
        parts.append("".join(cur).strip())
    return parts


def _split_key_val(text: str) -> tuple[str, str]:
    in_s = in_d = esc = False
    for i, ch in enumerate(text):
        if esc:
            esc = False
            continue
        if in_d:
            if ch == "\\":
                esc = True
            elif ch == '"':
                in_d = False
        elif in_s:
            if ch == "'":
                in_s = False
        else:
            if ch == '"':
                in_d = True
            elif ch == "'":
                in_s = True
            elif ch == ":" and (i + 1 == len(text) or text[i + 1].isspace()):
                key = text[:i].strip()
                if len(key) >= 2 and key[0] == '"' and key[-1] == '"':
                    key = json.loads(key)
                elif len(key) >= 2 and key[0] == "'" and key[-1] == "'":
                    key = key[1:-1].replace("''", "'")
                return key, text[i + 1 :].strip()
    raise ValueError(f"Invalid mapping entry: {text!r}")


def parse_yaml_subset(text: str) -> Any:
    # Not splitlines(): it also splits on characters such as U+2028 inside strings.
    raw_lines = [line.rstrip("\r") for line in text.split("\n")]
    tokens: list[tuple[int, str]] = []
    for raw in raw_lines:
        cleaned = _strip_comment(raw)
        if not cleaned.strip():
            continue
        if cleaned.strip() in ("---", "..."):
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        tokens.append((indent, cleaned.lstrip(" ")))
    if not tokens:
        raise ValueError("Empty YAML document")
    val, idx = _parse_block(tokens, 0, tokens[0][0])
    if idx != len(tokens):
        raise ValueError(f"Unexpected trailing content at: {tokens[idx][1]!r}")
    return val


def _parse_block(tokens: list[tuple[int, str]], idx: int, indent: int) -> tuple[Any, int]:
    cur_indent, content = tokens[idx]
    if cur_indent != indent:
        raise ValueError(f"Indentation mismatch at {content!r}")
    if content == "-" or content.startswith("- "):
        return _parse_seq(tokens, idx, indent)
    if ":" in content:
        try:
            _split_key_val(content)
        except ValueError:
            pass
        else:
            return _parse_map(tokens, idx, indent)
    return _parse_scalar(content), idx + 1


def _parse_seq(tokens: list[tuple[int, str]], idx: int, indent: int) -> tuple[list[Any], int]:
    items: list[Any] = []
    while idx < len(tokens):
        cur_indent, content = tokens[idx]
        if cur_indent < indent:
            break
        if cur_indent > indent or not (content == "-" or content.startswith("- ")):
            break
        rest = content[1:].lstrip(" ") if content.startswith("- ") else ""
        idx += 1
        if rest == "":
            if idx < len(tokens) and tokens[idx][0] > indent:
                val, idx = _parse_block(tokens, idx, tokens[idx][0])
                items.append(val)
            else:
                items.append(None)
            continue
        is_inline_map = False
        if not rest.startswith(("{", "[")):
            try:
                _split_key_val(rest)
                is_inline_map = True
            except ValueError:
                pass
        if is_inline_map:
            # Reparse "- key: value" as a mapping that starts at the key's column.
            key_indent = indent + len(content) - len(rest)
            tokens[idx - 1] = (key_indent, rest)
            mapping, idx = _parse_map(tokens, idx - 1, key_indent)
            items.append(mapping)
        else:
            items.append(_parse_scalar(rest))
    return items, idx


def _parse_map(tokens: list[tuple[int, str]], idx: int, indent: int) -> tuple[dict[str, Any], int]:
    mapping: dict[str, Any] = {}
    while idx < len(tokens):
        cur_indent, content = tokens[idx]
        if cur_indent < indent:
            break
        if cur_indent > indent:
            raise ValueError(f"Unexpected indentation at {content!r}")
        if content == "-" or content.startswith("- "):
            break
        key, rest = _split_key_val(content)
        if key in mapping:
            raise ValueError(f"Duplicate key: {key!r}")
        idx += 1
        if rest == "":
            # YAML lets a sequence sit at the same indent as its parent key.
            if idx < len(tokens) and (
                tokens[idx][0] > indent
                or (tokens[idx][0] == indent and (tokens[idx][1] == "-" or tokens[idx][1].startswith("- ")))
            ):
                val, idx = _parse_block(tokens, idx, tokens[idx][0])
                mapping[key] = val
            else:
                mapping[key] = None
        else:
            mapping[key] = _parse_scalar(rest)
    return mapping, idx


def _quote_key(key: str) -> str:
    if (
        re.fullmatch(r"[A-Za-z0-9_-]+", key)
        and key.lower() not in BOOL_LIKE
        and not re.fullmatch(r"[0-9]+(?:[eE][0-9]+)?", key)
        and not DATE_RE.fullmatch(key)
    ):
        return key
    return _quote(key)


def _quote(val: str) -> str:
    """Double-quote a string; escape line breaks that json.dumps leaves raw."""
    text = json.dumps(val, ensure_ascii=False)
    return re.sub(r"[\x7f-\x9f\u2028\u2029\ufeff]", lambda m: f"\\u{ord(m.group()):04x}", text)


def _format_scalar(val: Any) -> str:
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, int):
        return str(val)
    if isinstance(val, float):
        if math.isnan(val) or math.isinf(val):
            raise ValueError(f"Non-finite float not allowed: {val}")
        s = repr(val)
        return s
    if isinstance(val, str):
        # Always double-quote versions, dates, timestamps, bool-like, numeric-like, or special chars
        if (
            val == ""
            or val.lower() in BOOL_LIKE
            or DATE_RE.fullmatch(val)
            or TS_RE.fullmatch(val)
            or re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?", val)
            or any(c in val for c in ':#[]{},&*!|>\'"%@`\n\r\t')
            or val != val.strip()
            or val[0] in "-?"
            or val == "..."
            or not val.isprintable()
        ):
            return _quote(val)
        return val
    raise ValueError(f"Unsupported scalar type: {type(val).__name__}")


def dump_yaml_canonical(obj: Any, indent: int = 0) -> str:
    pad = " " * indent
    if isinstance(obj, dict):
        if not obj:
            return "{}"
        lines: list[str] = []
        for k, v in obj.items():
            ks = _quote_key(str(k))
            if isinstance(v, dict):
                if not v:
                    lines.append(f"{pad}{ks}: {{}}")
                else:
                    lines.append(f"{pad}{ks}:")
                    lines.append(dump_yaml_canonical(v, indent + 2))
            elif isinstance(v, list):
                if not v:
                    lines.append(f"{pad}{ks}: []")
                else:
                    lines.append(f"{pad}{ks}:")
                    lines.append(dump_yaml_canonical(v, indent + 2))
            else:
                lines.append(f"{pad}{ks}: {_format_scalar(v)}")
        return "\n".join(lines)
    if isinstance(obj, list):
        if not obj:
            return "[]"
        lines = []
        for item in obj:
            if isinstance(item, dict) and item:
                first = True
                for k, v in item.items():
                    ks = _quote_key(str(k))
                    prefix = f"{pad}- " if first else f"{pad}  "
                    first = False
                    if isinstance(v, (dict, list)) and v:
                        lines.append(f"{prefix}{ks}:")
                        lines.append(dump_yaml_canonical(v, indent + 4))
                    elif isinstance(v, dict):
                        lines.append(f"{prefix}{ks}: {{}}")
                    elif isinstance(v, list):
                        lines.append(f"{prefix}{ks}: []")
                    else:
                        lines.append(f"{prefix}{ks}: {_format_scalar(v)}")
            elif isinstance(item, (dict, list)):
                if item:
                    raise ValueError("Nested sequences are not supported")
                lines.append(f"{pad}- {'{}' if isinstance(item, dict) else '[]'}")
            else:
                lines.append(f"{pad}- {_format_scalar(item)}")
        return "\n".join(lines)
    return f"{pad}{_format_scalar(obj)}"


# ---------------------------------------------------------------------------
# Date / int / float helpers
# ---------------------------------------------------------------------------

def _is_strict_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def _is_strict_number(val: Any) -> bool:
    return (isinstance(val, (int, float)) and not isinstance(val, bool)) and math.isfinite(float(val))


def _valid_date(s: Any) -> bool:
    if not isinstance(s, str) or not DATE_RE.fullmatch(s):
        return False
    try:
        dt.date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _valid_timestamp(s: Any) -> bool:
    if not isinstance(s, str) or not TS_RE.fullmatch(s):
        return False
    try:
        if "T" in s:
            dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")
        else:
            dt.date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _parse_today(today_arg: str | None) -> tuple[dt.date, str]:
    if today_arg is None:
        now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        return now.date(), now.strftime("%Y-%m-%dT%H:%M:%SZ")
    if not _valid_date(today_arg):
        raise ValueError(f"--today must be a valid YYYY-MM-DD date, got {today_arg!r}")
    return dt.date.fromisoformat(today_arg), f"{today_arg}T00:00:00Z"


# ---------------------------------------------------------------------------
# Loading, normalization (legacy defaults), validation, atomic saving
# ---------------------------------------------------------------------------

def load_state(path: Path) -> tuple[dict[str, Any], bool]:
    """Return (state_dict, is_json)."""
    text = path.read_text(encoding="utf-8-sig")
    is_json = path.suffix.lower() == ".json"
    if is_json:
        data = json.loads(text)
    else:
        try:
            data = json.loads(text)
            is_json = True
        except json.JSONDecodeError:
            data = parse_yaml_subset(text)
    if not isinstance(data, dict):
        raise ValueError("State file root must be an object/mapping")
    return data, is_json


def _apply_legacy_defaults(state: dict[str, Any]) -> None:
    state.setdefault("schema_version", SCHEMA_VERSION)
    state.setdefault("integrative_passed", False)
    subskills = state.get("subskills")
    if isinstance(subskills, dict):
        for ss in subskills.values():
            if isinstance(ss, dict):
                ss.setdefault("promotion_checkpoint", 0)
                ss.setdefault("repetitions", 0)
                ss.setdefault("skipped", False)
                ss.setdefault("integrative_passed", False)
                ss.setdefault("effective_frameworks", [])
                ss.setdefault("independent_checks", [])
                ss.setdefault("next_review_date", None)
                ss.setdefault("ease_factor", 2.5)
                ss.setdefault("interval_days", 0)


def validate_state(state: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not isinstance(state, dict):
        return ["Root state must be a mapping"]

    extra_top = set(state.keys()) - set(TOP_REQUIRED)
    if extra_top:
        errors.append(f"Unexpected top-level keys: {sorted(extra_top)}")
    for req in TOP_REQUIRED:
        if req not in state:
            errors.append(f"Missing required top-level key: {req}")

    if state.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}, got {state.get('schema_version')!r}")

    topic = state.get("topic")
    if not isinstance(topic, str) or not topic.strip() or len(topic) > 200:
        errors.append("topic must be a non-empty string (<= 200 chars)")

    tl = state.get("target_level")
    if not _is_strict_int(tl) or not (1 <= tl <= 5):
        errors.append("target_level must be an integer 1..5")

    af = state.get("active_framework")
    if af is not None and af not in VALID_FRAMEWORKS:
        errors.append(f"Invalid active_framework: {af!r}")

    if not isinstance(state.get("integrative_passed"), bool):
        errors.append("integrative_passed must be a boolean")

    if not _valid_timestamp(state.get("updated_at")):
        errors.append(f"Invalid updated_at timestamp: {state.get('updated_at')!r}")

    # subskills
    subskills = state.get("subskills")
    if not isinstance(subskills, dict):
        errors.append("subskills must be a mapping")
        subskills = {}
    for slug, ss in subskills.items():
        if not isinstance(slug, str) or not SLUG_RE.fullmatch(slug) or len(slug) > 64:
            errors.append(f"Invalid subskill slug: {slug!r}")
            continue
        if not isinstance(ss, dict):
            errors.append(f"subskills.{slug} must be a mapping")
            continue
        allowed = set(SUBSKILL_REQUIRED) | {"title"}
        extra = set(ss.keys()) - allowed
        if extra:
            errors.append(f"subskills.{slug} unexpected keys: {sorted(extra)}")
        for req in SUBSKILL_REQUIRED:
            if req not in ss:
                errors.append(f"subskills.{slug} missing required key: {req}")
        if "title" in ss and (not isinstance(ss["title"], str) or not ss["title"].strip() or len(ss["title"]) > 120):
            errors.append(f"subskills.{slug}.title must be non-empty string <= 120 chars")
        lvl = ss.get("level")
        if not _is_strict_int(lvl) or not (0 <= lvl <= 5):
            errors.append(f"subskills.{slug}.level must be integer 0..5")
        checks = ss.get("independent_checks")
        if not isinstance(checks, list):
            errors.append(f"subskills.{slug}.independent_checks must be a list")
            checks = []
        for i, chk in enumerate(checks):
            if not isinstance(chk, dict):
                errors.append(f"subskills.{slug}.independent_checks[{i}] must be a mapping")
                continue
            c_allowed = set(CHECK_REQUIRED) | {"quality", "note"}
            c_extra = set(chk.keys()) - c_allowed
            if c_extra:
                errors.append(f"subskills.{slug}.independent_checks[{i}] unexpected keys: {sorted(c_extra)}")
            for cr in CHECK_REQUIRED:
                if cr not in chk:
                    errors.append(f"subskills.{slug}.independent_checks[{i}] missing {cr}")
            if chk.get("type") not in VALID_CHECK_TYPES:
                errors.append(f"subskills.{slug}.independent_checks[{i}] invalid type {chk.get('type')!r}")
            if not _valid_date(chk.get("date")):
                errors.append(f"subskills.{slug}.independent_checks[{i}] invalid date {chk.get('date')!r}")
            if not isinstance(chk.get("passed"), bool):
                errors.append(f"subskills.{slug}.independent_checks[{i}].passed must be boolean")
            if chk.get("framework") not in VALID_FRAMEWORKS:
                errors.append(f"subskills.{slug}.independent_checks[{i}] invalid framework {chk.get('framework')!r}")
            if "quality" in chk:
                q = chk["quality"]
                if not _is_strict_int(q) or not (0 <= q <= 5):
                    errors.append(f"subskills.{slug}.independent_checks[{i}].quality must be integer 0..5")
                elif isinstance(chk.get("passed"), bool) and ((q >= 3) != chk["passed"]):
                    errors.append(
                        f"subskills.{slug}.independent_checks[{i}] quality={q} conflicts with passed={chk['passed']}"
                    )
            if "note" in chk and (not isinstance(chk["note"], str) or len(chk["note"]) > 500):
                errors.append(f"subskills.{slug}.independent_checks[{i}].note must be string <= 500 chars")
        cp = ss.get("promotion_checkpoint")
        if not _is_strict_int(cp) or cp < 0 or cp > len(checks):
            errors.append(f"subskills.{slug}.promotion_checkpoint must be integer 0..{len(checks)}")
        efws = ss.get("effective_frameworks")
        if (
            not isinstance(efws, list)
            or any(f not in VALID_FRAMEWORKS for f in efws)
            or len(set(efws)) != len(efws)
        ):
            errors.append(f"subskills.{slug}.effective_frameworks must be unique list of valid frameworks")
        nrd = ss.get("next_review_date")
        if nrd is not None and not _valid_date(nrd):
            errors.append(f"subskills.{slug}.next_review_date invalid date {nrd!r}")
        ef = ss.get("ease_factor")
        if not _is_strict_number(ef) or float(ef) < 1.3:
            errors.append(f"subskills.{slug}.ease_factor must be finite number >= 1.3")
        iv = ss.get("interval_days")
        if not _is_strict_int(iv) or iv < 0:
            errors.append(f"subskills.{slug}.interval_days must be integer >= 0")
        reps = ss.get("repetitions")
        if not _is_strict_int(reps) or reps < 0:
            errors.append(f"subskills.{slug}.repetitions must be integer >= 0")
        if not isinstance(ss.get("skipped"), bool):
            errors.append(f"subskills.{slug}.skipped must be boolean")
        if not isinstance(ss.get("integrative_passed"), bool):
            errors.append(f"subskills.{slug}.integrative_passed must be boolean")

    # error_counts
    ec = state.get("error_counts")
    if not isinstance(ec, dict):
        errors.append("error_counts must be a mapping")
    else:
        expected_ec = {"recall", "conceptual", "execution"}
        if set(ec.keys()) != expected_ec:
            errors.append(f"error_counts must have exact keys {sorted(expected_ec)}")
        for k in expected_ec:
            if not _is_strict_int(ec.get(k)) or ec[k] < 0:
                errors.append(f"error_counts.{k} must be integer >= 0")

    # misconceptions
    miscs = state.get("misconceptions")
    if not isinstance(miscs, list):
        errors.append("misconceptions must be a list")
    else:
        seen_ids: set[str] = set()
        for i, m in enumerate(miscs):
            if not isinstance(m, dict):
                errors.append(f"misconceptions[{i}] must be a mapping")
                continue
            m_allowed = set(MISCONCEPTION_REQUIRED) | {"resolved"}
            m_extra = set(m.keys()) - m_allowed
            if m_extra:
                errors.append(f"misconceptions[{i}] unexpected keys: {sorted(m_extra)}")
            for mr in MISCONCEPTION_REQUIRED:
                if mr not in m:
                    errors.append(f"misconceptions[{i}] missing {mr}")
            mid = m.get("id")
            if not isinstance(mid, str) or not ID_RE.fullmatch(mid):
                errors.append(f"misconceptions[{i}].id invalid: {mid!r}")
            elif mid in seen_ids:
                errors.append(f"Duplicate misconception id: {mid!r}")
            else:
                seen_ids.add(mid)
            if not isinstance(m.get("subskill"), str) or m["subskill"] not in subskills:
                errors.append(f"misconceptions[{i}].subskill {m.get('subskill')!r} not in subskills")
            for text_key in ("trigger", "flawed_model", "corrected_model"):
                tv = m.get(text_key)
                if not isinstance(tv, str) or not tv.strip():
                    errors.append(f"misconceptions[{i}].{text_key} must be non-empty string")
            tm = m.get("times_missed")
            if not _is_strict_int(tm) or tm < 1:
                errors.append(f"misconceptions[{i}].times_missed must be integer >= 1")
            if not _valid_date(m.get("last_tested")):
                errors.append(f"misconceptions[{i}].last_tested invalid date {m.get('last_tested')!r}")
            if "resolved" in m and not isinstance(m["resolved"], bool):
                errors.append(f"misconceptions[{i}].resolved must be boolean")

    return errors


def save_state(path: Path, state: dict[str, Any], is_json: bool) -> None:
    content = (json.dumps(state, indent=2, ensure_ascii=False) if is_json else dump_yaml_canonical(state)) + "\n"
    path = path.resolve()  # Write through a symlink instead of replacing it.
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp_state_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        if path.exists():
            shutil.copymode(path, tmp_name)  # mkstemp creates 0600 files.
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def compute_overall(state: dict[str, Any]) -> tuple[float, int, int, int]:
    """Return (percent, sum_levels, max_points, active_count)."""
    active = [ss for ss in state["subskills"].values() if not ss["skipped"]]
    if not active:
        return 0.0, 0, 0, 0
    total = sum(ss["level"] for ss in active)
    denom = 5 * len(active)
    return (total / denom) * 100.0, total, denom, len(active)


def render_map_text(state: dict[str, Any], today: dt.date) -> str:
    pct, total, denom, active_count = compute_overall(state)
    af = state["active_framework"] or "unassigned"
    integ = "passed" if state["integrative_passed"] else "pending"
    slugs = list(state["subskills"].keys())
    name_w = max([len(s) for s in slugs] + [18])
    rule = "─" * max(74, name_w + 46)
    lines = [
        f"Topic: {state['topic']} (target: {state['target_level']}/5) | Framework: {af} | Integrative: {integ}",
        rule,
    ]
    for slug in slugs:
        ss = state["subskills"][slug]
        if ss["skipped"]:
            lines.append(f"{slug:<{name_w}}  ----------  ---  [skipped]")
            continue
        lvl = ss["level"]
        bar = "█" * (lvl * 2) + "░" * (10 - lvl * 2)
        nrd = ss["next_review_date"]
        if nrd is None:
            meta = "(unseen)"
        else:
            due_tag = " [DUE]" if dt.date.fromisoformat(nrd) <= today else ""
            meta = f"(next: {nrd}){due_tag}"
        lines.append(f"{slug:<{name_w}}  {bar}  {lvl}/5  {meta}")
    ec = state["error_counts"]
    open_misc = sum(1 for m in state["misconceptions"] if not m.get("resolved", False))
    lines.append(rule)
    lines.append(
        f"Overall: {pct:.0f}% ({total}/{denom}) | Active: {active_count} | "
        f"Errors: R={ec['recall']} C={ec['conceptual']} E={ec['execution']} | "
        f"Misconceptions: {open_misc} open"
    )
    return "```text\n" + "\n".join(lines) + "\n```"


def sm2_update(ease_factor: float, interval_days: int, repetitions: int, quality: int) -> tuple[float, int, int]:
    """Classic SM-2 interval and ease-factor update."""
    if quality < 3:
        new_reps = 0
        new_interval = 1
    else:
        if repetitions == 0:
            new_interval = 1
        elif repetitions == 1:
            new_interval = 6
        else:
            new_interval = max(1, round(interval_days * ease_factor))
        new_reps = repetitions + 1
    new_ef = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    new_ef = round(max(1.3, new_ef), 4)
    return new_ef, new_interval, new_reps


def pull_review_forward(ss: dict[str, Any], today: dt.date) -> bool:
    """Make a subskill due by tomorrow. Return True if its review date moved.

    A pass on a review that was pulled forward must not stretch the interval, because the
    learner did not wait for the old one. Undo one SM-2 step, so that a pass restores the
    earlier interval (within rounding) instead of growing it.
    """
    tomorrow = (today + dt.timedelta(days=1)).isoformat()
    nrd = ss["next_review_date"]
    if nrd is not None and nrd <= tomorrow:
        return False
    if nrd is not None and ss["repetitions"] > 0:
        ss["repetitions"] -= 1
        ss["interval_days"] = max(1, round(ss["interval_days"] / float(ss["ease_factor"])))
    ss["next_review_date"] = tomorrow
    return True


def _require_valid_state(path: Path) -> tuple[dict[str, Any], bool]:
    state, is_json = load_state(path)
    _apply_legacy_defaults(state)
    errs = validate_state(state)
    if errs:
        raise ValueError("State validation failed:\n  - " + "\n  - ".join(errs))
    return state, is_json


def _parse_bool_arg(val: str) -> bool:
    low = val.strip().lower()
    if low in ("true", "1", "yes"):
        return True
    if low in ("false", "0", "no"):
        return False
    raise argparse.ArgumentTypeError(f"Expected true or false, got {val!r}")


# ---------------------------------------------------------------------------
# Subcommand handlers
# ---------------------------------------------------------------------------

def cmd_status(args: argparse.Namespace) -> int:
    today, _ = _parse_today(args.today)
    state, _ = _require_valid_state(Path(args.state_file))
    pct, total, denom, active_count = compute_overall(state)
    due = [
        slug
        for slug, ss in state["subskills"].items()
        if not ss["skipped"]
        and ss["next_review_date"] is not None
        and dt.date.fromisoformat(ss["next_review_date"]) <= today
    ]
    open_misc = [m for m in state["misconceptions"] if not m.get("resolved", False)]
    summary = {
        "valid": True,
        "topic": state["topic"],
        "target_level": state["target_level"],
        "active_framework": state["active_framework"],
        "integrative_passed": state["integrative_passed"],
        "overall_percent": round(pct, 2),
        "points": f"{total}/{denom}",
        "active_subskills": active_count,
        "due_reviews": due,
        "error_counts": state["error_counts"],
        "open_misconceptions": len(open_misc),
        "updated_at": state["updated_at"],
    }
    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print(f"Status: VALID | Topic: {summary['topic']} | Target: {summary['target_level']}/5")
        print(f"Framework: {summary['active_framework'] or 'unassigned'} | Integrative: {'passed' if summary['integrative_passed'] else 'pending'}")
        print(f"Overall Mastery: {pct:.1f}% ({total}/{denom} across {active_count} active subskills)")
        print(f"Due Reviews ({today.isoformat()}): {', '.join(due) if due else 'none'}")
        ec = state["error_counts"]
        print(f"Errors: recall={ec['recall']}, conceptual={ec['conceptual']}, execution={ec['execution']}")
        print(f"Open Misconceptions: {len(open_misc)}")
    return 0


def cmd_record_check(args: argparse.Namespace) -> int:
    today, ts = _parse_today(args.today)
    path = Path(args.state_file)
    state, is_json = _require_valid_state(path)

    slug = args.subskill
    if slug not in state["subskills"]:
        raise ValueError(f"Unknown subskill: {slug!r}")
    ss = state["subskills"][slug]
    if ss["skipped"]:
        raise ValueError(f"Subskill {slug!r} is marked skipped; cannot record check")

    passed: bool = args.passed
    quality = args.quality if args.quality is not None else (4 if passed else 1)
    if (quality >= 3) != passed:
        raise ValueError(f"quality={quality} conflicts with passed={passed}")
    if args.integrative_topic_passed and not (passed and args.type == "integrative"):
        raise ValueError("--integrative-topic-passed requires --type integrative --passed true")

    weak_prereqs = list(dict.fromkeys(args.weak_prereq or []))
    if weak_prereqs and passed:
        raise ValueError("--weak-prereq requires --passed false")
    for prereq in weak_prereqs:
        if prereq == slug or prereq not in state["subskills"]:
            raise ValueError(f"--weak-prereq must name another subskill, got {prereq!r}")
        if state["subskills"][prereq]["skipped"]:
            raise ValueError(f"--weak-prereq {prereq!r} is marked skipped")

    check: dict[str, Any] = {
        "type": args.type,
        "date": today.isoformat(),
        "passed": passed,
        "framework": args.framework,
    }
    if args.quality is not None:
        check["quality"] = quality
    if args.note:
        check["note"] = args.note

    old_level = ss["level"]
    ss["independent_checks"].append(check)

    if passed and args.framework not in ss["effective_frameworks"]:
        ss["effective_frameworks"].append(args.framework)

    # A pass before the due date is practice: it does not change the review schedule.
    early_pass = (
        passed
        and ss["next_review_date"] is not None
        and today < dt.date.fromisoformat(ss["next_review_date"])
    )
    if not early_pass:
        new_ef, new_iv, new_reps = sm2_update(
            float(ss["ease_factor"]), int(ss["interval_days"]), int(ss["repetitions"]), quality
        )
        ss["ease_factor"] = new_ef
        ss["interval_days"] = new_iv
        ss["repetitions"] = new_reps
        ss["next_review_date"] = (today + dt.timedelta(days=new_iv)).isoformat()

    pulled = [p for p in weak_prereqs if pull_review_forward(state["subskills"][p], today)]

    event = "unchanged"
    if passed:
        since_cp = [
            c for c in ss["independent_checks"][ss["promotion_checkpoint"] :] if c["passed"]
        ]
        has_qualifying = any(c["type"] in QUALIFYING_CHECK_TYPES for c in since_cp)
        events: list[str] = []
        if args.type == "integrative":
            if old_level >= state["target_level"]:
                ss["integrative_passed"] = True
                events.append("integrative-subskill-passed")
            else:
                events.append("integrative-not-counted-below-target")
        if len(since_cp) >= 2 and has_qualifying and ss["level"] < 5:
            ss["level"] += 1
            ss["promotion_checkpoint"] = len(ss["independent_checks"])
            events.append(f"promoted {old_level}->{ss['level']}")
        if args.integrative_topic_passed:
            not_ready = [
                name
                for name, other in state["subskills"].items()
                if not other["skipped"]
                and (other["level"] < state["target_level"] or not other["integrative_passed"])
            ]
            if not_ready:
                raise ValueError(
                    "--integrative-topic-passed needs every active subskill at target_level "
                    f"with a passed integrative check; not ready: {', '.join(not_ready)}"
                )
            state["integrative_passed"] = True
            events.append("integrative-topic-passed")
        if events:
            event = ", ".join(events)
    else:
        if args.no_drop:
            event = "failed-no-drop"
        elif ss["level"] > 0:
            ss["level"] -= 1
            ss["promotion_checkpoint"] = len(ss["independent_checks"])
            event = f"demoted {old_level}->{ss['level']}"
        # A failed final check, or a level below target, voids earlier completion.
        if args.type == "integrative" or ss["level"] < state["target_level"]:
            ss["integrative_passed"] = False
            state["integrative_passed"] = False

    state["active_framework"] = args.framework
    state["updated_at"] = ts

    errs = validate_state(state)
    if errs:
        raise ValueError("Post-update validation failed: " + "; ".join(errs))
    save_state(path, state, is_json)
    print(
        f"Recorded {args.type} check ({'PASS' if passed else 'FAIL'}, q={quality}) for {slug}: "
        f"level={ss['level']}/5 ({event}), next={ss['next_review_date']}, "
        f"interval={ss['interval_days']}d, EF={ss['ease_factor']}"
        + (" (early pass: schedule unchanged)" if early_pass else "")
        + (f", prerequisites due tomorrow: {', '.join(pulled)}" if pulled else "")
    )
    return 0


def cmd_log_misconception(args: argparse.Namespace) -> int:
    today, ts = _parse_today(args.today)
    path = Path(args.state_file)
    state, is_json = _require_valid_state(path)

    slug = args.subskill
    if slug not in state["subskills"]:
        raise ValueError(f"Unknown subskill: {slug!r}")

    existing = next(
        (
            m
            for m in state["misconceptions"]
            if m["subskill"] == slug
            and m["flawed_model"].strip().lower() == args.flawed.strip().lower()
        ),
        None,
    )
    if existing is not None:
        existing["times_missed"] += 1
        existing["last_tested"] = today.isoformat()
        existing["resolved"] = False
        mid = existing["id"]
        times = existing["times_missed"]
    else:
        max_n = 0
        for m in state["misconceptions"]:
            mt = re.fullmatch(r"M([0-9]+)", m["id"])
            if mt:
                max_n = max(max_n, int(mt.group(1)))
        mid = f"M{max_n + 1}"
        times = 1
        state["misconceptions"].append(
            {
                "id": mid,
                "subskill": slug,
                "trigger": args.trigger,
                "flawed_model": args.flawed,
                "corrected_model": args.corrected,
                "times_missed": 1,
                "last_tested": today.isoformat(),
                "resolved": False,
            }
        )

    # Bring the next review forward so the misconception is retested soon.
    ss = state["subskills"][slug]
    pull_review_forward(ss, today)

    state["error_counts"]["conceptual"] += 1
    state["updated_at"] = ts

    errs = validate_state(state)
    if errs:
        raise ValueError("Post-update validation failed: " + "; ".join(errs))
    save_state(path, state, is_json)
    print(f"Logged misconception {mid} on {slug} (times_missed={times}, conceptual_errors={state['error_counts']['conceptual']}, next={ss['next_review_date']})")
    return 0


def cmd_log_error(args: argparse.Namespace) -> int:
    _, ts = _parse_today(args.today)
    path = Path(args.state_file)
    state, is_json = _require_valid_state(path)
    state["error_counts"][args.type] += 1
    state["updated_at"] = ts
    save_state(path, state, is_json)
    print(f"Logged {args.type} error (total={state['error_counts'][args.type]})")
    return 0


def cmd_due_reviews(args: argparse.Namespace) -> int:
    today, _ = _parse_today(args.today)
    state, _ = _require_valid_state(Path(args.state_file))
    due_items: list[dict[str, Any]] = []
    for slug, ss in state["subskills"].items():
        if ss["skipped"] and not args.include_skipped:
            continue
        nrd = ss["next_review_date"]
        if nrd is not None and dt.date.fromisoformat(nrd) <= today:
            days_overdue = (today - dt.date.fromisoformat(nrd)).days
            due_items.append(
                {
                    "subskill": slug,
                    "level": ss["level"],
                    "next_review_date": nrd,
                    "days_overdue": days_overdue,
                    "recent_notes": [c["note"] for c in ss["independent_checks"] if c.get("note")][-3:],
                    "misconceptions": [
                        m
                        for m in state["misconceptions"]
                        if m["subskill"] == slug and not m.get("resolved", False)
                    ],
                }
            )
    due_items.sort(key=lambda x: (-x["days_overdue"], x["level"], x["subskill"]))
    if args.json:
        print(json.dumps({"today": today.isoformat(), "due": due_items}, indent=2, ensure_ascii=False))
    elif not due_items:
        print(f"No reviews due as of {today.isoformat()}.")
    else:
        print(f"Due reviews as of {today.isoformat()}:")
        for it in due_items:
            print(
                f"  - {it['subskill']} (level {it['level']}/5, scheduled {it['next_review_date']}, "
                f"overdue {it['days_overdue']}d)"
            )
            for note in it["recent_notes"]:
                print(f"      asked before: {note}")
            for m in it["misconceptions"]:
                print(f"      {m['id']}: {m['flawed_model']} (trigger: {m['trigger']})")
    return 0


def cmd_render_map(args: argparse.Namespace) -> int:
    today, _ = _parse_today(args.today)
    state, _ = _require_valid_state(Path(args.state_file))
    print(render_map_text(state, today))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="SM-2 scheduler and validator for adaptive-learner.")
    sub = p.add_subparsers(dest="command", required=True)

    ps = sub.add_parser("status", help="Validate state and show summary.")
    ps.add_argument("state_file")
    ps.add_argument("--today", default=None, help="Override UTC date (YYYY-MM-DD).")
    ps.add_argument("--json", action="store_true", help="Emit JSON output.")
    ps.set_defaults(func=cmd_status)

    pr = sub.add_parser("record-check", help="Record an independent check and update SM-2 schedule.")
    pr.add_argument("state_file")
    pr.add_argument("--subskill", required=True)
    pr.add_argument("--type", required=True, choices=VALID_CHECK_TYPES)
    pr.add_argument("--passed", required=True, type=_parse_bool_arg)
    pr.add_argument("--framework", required=True, choices=VALID_FRAMEWORKS)
    pr.add_argument("--quality", type=int, choices=range(6), default=None)
    pr.add_argument("--note", default=None)
    pr.add_argument(
        "--weak-prereq",
        action="append",
        metavar="SLUG",
        help="Prerequisite that a failed check exposed as weak; makes it due by tomorrow. Repeatable.",
    )
    pr.add_argument("--no-drop", action="store_true", help="Do not decrement level on failed check.")
    pr.add_argument(
        "--integrative-topic-passed",
        action="store_true",
        help="Also mark the final multi-subskill problem as passed (requires --type integrative).",
    )
    pr.add_argument("--today", default=None, help="Override UTC date (YYYY-MM-DD).")
    pr.set_defaults(func=cmd_record_check)

    pm = sub.add_parser("log-misconception", help="Log a misconception and increment conceptual error count.")
    pm.add_argument("state_file")
    pm.add_argument("--subskill", required=True)
    pm.add_argument("--trigger", required=True)
    pm.add_argument("--flawed", required=True)
    pm.add_argument("--corrected", required=True)
    pm.add_argument("--today", default=None, help="Override UTC date (YYYY-MM-DD).")
    pm.set_defaults(func=cmd_log_misconception)

    pe = sub.add_parser("log-error", help="Count a recall gap or execution slip (no level change).")
    pe.add_argument("state_file")
    pe.add_argument("--type", required=True, choices=("recall", "execution"))
    pe.add_argument("--today", default=None, help="Override UTC date (YYYY-MM-DD).")
    pe.set_defaults(func=cmd_log_error)

    pd = sub.add_parser("due-reviews", help="List subskills due for spaced review.")
    pd.add_argument("state_file")
    pd.add_argument("--today", default=None, help="Override UTC date (YYYY-MM-DD).")
    pd.add_argument("--include-skipped", action="store_true")
    pd.add_argument("--json", action="store_true")
    pd.set_defaults(func=cmd_due_reviews)

    pmap = sub.add_parser("render-map", help="Render 10-slot Unicode progress map.")
    pmap.add_argument("state_file")
    pmap.add_argument("--today", default=None, help="Override UTC date (YYYY-MM-DD).")
    pmap.set_defaults(func=cmd_render_map)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
