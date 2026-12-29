import contextlib
import importlib.util
import io
import json
import re
import shlex
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEDULER_PATH = REPO_ROOT / "skills" / "adaptive-learner" / "scripts" / "review_scheduler.py"

spec = importlib.util.spec_from_file_location("review_scheduler", SCHEDULER_PATH)
rs = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(rs)


def _sample_state() -> dict:
    return {
        "schema_version": "1.0",
        "topic": "Database Indexing",
        "target_level": 4,
        "active_framework": "socratic",
        "integrative_passed": False,
        "updated_at": "2026-12-20T00:00:00Z",
        "subskills": {
            "btree-lookup-cost": {
                "level": 2,
                "independent_checks": [],
                "promotion_checkpoint": 0,
                "effective_frameworks": [],
                "next_review_date": "2026-12-19",
                "ease_factor": 2.5,
                "interval_days": 1,
                "repetitions": 1,
                "skipped": False,
                "integrative_passed": False,
            },
            "covering-indexes": {
                "level": 0,
                "independent_checks": [],
                "promotion_checkpoint": 0,
                "effective_frameworks": [],
                "next_review_date": None,
                "ease_factor": 2.5,
                "interval_days": 0,
                "repetitions": 0,
                "skipped": True,
                "integrative_passed": False,
            },
        },
        "error_counts": {"recall": 0, "conceptual": 0, "execution": 0},
        "misconceptions": [],
    }


class TestReviewScheduler(unittest.TestCase):
    def test_yaml_roundtrip_and_validation(self):
        state = _sample_state()
        self.assertEqual(rs.validate_state(state), [])
        text = rs.dump_yaml_canonical(state)
        parsed = rs.parse_yaml_subset(text)
        self.assertEqual(parsed, state)
        self.assertEqual(rs.validate_state(parsed), [])

    def test_promotion_gate_requires_two_checks_and_qualifying_type(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "state.yaml"
            p.write_text(rs.dump_yaml_canonical(_sample_state()) + "\n", encoding="utf-8")

            # Two non-qualifying checks (predict, construct) must NOT promote
            rs.main(["record-check", str(p), "--subskill", "btree-lookup-cost", "--type", "predict", "--passed", "true", "--framework", "socratic", "--today", "2026-12-20"])
            rs.main(["record-check", str(p), "--subskill", "btree-lookup-cost", "--type", "construct", "--passed", "true", "--framework", "socratic", "--today", "2026-12-21"])
            s, _ = rs.load_state(p)
            self.assertEqual(s["subskills"]["btree-lookup-cost"]["level"], 2)

            # Adding one qualifying cold_recall check promotes 2 -> 3 and advances checkpoint
            rs.main(["record-check", str(p), "--subskill", "btree-lookup-cost", "--type", "cold_recall", "--passed", "true", "--framework", "spaced-retrieval", "--today", "2026-12-22"])
            s, _ = rs.load_state(p)
            self.assertEqual(s["subskills"]["btree-lookup-cost"]["level"], 3)
            self.assertEqual(s["subskills"]["btree-lookup-cost"]["promotion_checkpoint"], 3)

    def test_failure_drops_level_unless_no_drop(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "state.yaml"
            p.write_text(rs.dump_yaml_canonical(_sample_state()) + "\n", encoding="utf-8")

            rs.main(["record-check", str(p), "--subskill", "btree-lookup-cost", "--type", "cold_recall", "--passed", "false", "--framework", "socratic", "--no-drop", "--today", "2026-12-20"])
            s, _ = rs.load_state(p)
            self.assertEqual(s["subskills"]["btree-lookup-cost"]["level"], 2)
            self.assertEqual(s["subskills"]["btree-lookup-cost"]["repetitions"], 0)

            rs.main(["record-check", str(p), "--subskill", "btree-lookup-cost", "--type", "transfer", "--passed", "false", "--framework", "socratic", "--today", "2026-12-21"])
            s, _ = rs.load_state(p)
            self.assertEqual(s["subskills"]["btree-lookup-cost"]["level"], 1)

    def test_json_fallback_and_misconception_and_render(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "state.json"
            p.write_text(json.dumps(_sample_state(), indent=2), encoding="utf-8")

            rs.main(["log-misconception", str(p), "--subskill", "btree-lookup-cost", "--trigger", "height calc", "--flawed", "linear scan", "--corrected", "O(log N)", "--today", "2026-12-20"])
            rs.main(["log-misconception", str(p), "--subskill", "btree-lookup-cost", "--trigger", "height calc", "--flawed", "linear scan", "--corrected", "O(log N)", "--today", "2026-12-21"])
            s, is_json = rs.load_state(p)
            self.assertTrue(is_json)
            self.assertEqual(s["error_counts"]["conceptual"], 2)
            self.assertEqual(len(s["misconceptions"]), 1)
            self.assertEqual(s["misconceptions"][0]["times_missed"], 2)

            rendered = rs.render_map_text(s, rs.dt.date(2026, 12, 22))
            self.assertIn("████░░░░░░", rendered)
            self.assertIn("40% (2/5)", rendered)
            self.assertIn("[skipped]", rendered)

    def test_validation_rejects_bad_state(self):
        bad = _sample_state()
        bad["subskills"]["btree-lookup-cost"]["level"] = True  # bool rejected
        errs = rs.validate_state(bad)
        self.assertTrue(any("level" in e for e in errs))

    def _record(self, path, *extra, subskill="btree-lookup-cost"):
        return rs.main(["record-check", str(path), "--subskill", subskill, "--framework", "socratic", "--today", "2026-12-22", *extra])

    def _write(self, td, state):
        p = Path(td) / "state.yaml"
        p.write_text(rs.dump_yaml_canonical(state) + "\n", encoding="utf-8")
        return p

    def test_integrative_pass_survives_simultaneous_promotion(self):
        with tempfile.TemporaryDirectory() as td:
            state = _sample_state()
            state["subskills"]["btree-lookup-cost"]["level"] = 4
            p = self._write(td, state)
            self._record(p, "--type", "cold_recall", "--passed", "true")
            self._record(p, "--type", "integrative", "--passed", "true")
            s, _ = rs.load_state(p)
            self.assertEqual(s["subskills"]["btree-lookup-cost"]["level"], 5)
            self.assertTrue(s["subskills"]["btree-lookup-cost"]["integrative_passed"])
            self.assertFalse(s["integrative_passed"])  # needs the combined problem

            self.assertEqual(self._record(p, "--type", "integrative", "--passed", "true", "--integrative-topic-passed"), 0)
            self.assertTrue(rs.load_state(p)[0]["integrative_passed"])

    def test_topic_pass_rejected_until_every_subskill_is_ready(self):
        with tempfile.TemporaryDirectory() as td:
            state = _sample_state()
            state["subskills"]["btree-lookup-cost"]["level"] = 4
            state["subskills"]["covering-indexes"]["skipped"] = False
            p = self._write(td, state)
            before = p.read_text(encoding="utf-8")
            self.assertEqual(self._record(p, "--type", "integrative", "--passed", "true", "--integrative-topic-passed"), 1)
            self.assertEqual(self._record(p, "--type", "transfer", "--passed", "true", "--integrative-topic-passed"), 1)
            self.assertEqual(p.read_text(encoding="utf-8"), before)

    def test_demotion_below_target_clears_completion(self):
        with tempfile.TemporaryDirectory() as td:
            state = _sample_state()
            state["integrative_passed"] = True
            state["subskills"]["btree-lookup-cost"].update(level=4, integrative_passed=True)
            p = self._write(td, state)
            self._record(p, "--type", "cold_recall", "--passed", "false")
            s, _ = rs.load_state(p)
            self.assertFalse(s["integrative_passed"])
            self.assertFalse(s["subskills"]["btree-lookup-cost"]["integrative_passed"])

    def test_error_logging_keeps_level_and_schedules_review(self):
        with tempfile.TemporaryDirectory() as td:
            state = _sample_state()
            state["subskills"]["btree-lookup-cost"]["next_review_date"] = "2027-02-01"
            p = self._write(td, state)
            self.assertEqual(rs.main(["log-error", str(p), "--type", "recall"]), 0)
            self.assertEqual(rs.main(["log-error", str(p), "--type", "execution"]), 0)
            rs.main(["log-misconception", str(p), "--subskill", "btree-lookup-cost", "--trigger", "t", "--flawed", "f", "--corrected", "c", "--today", "2026-12-22"])
            s, _ = rs.load_state(p)
            self.assertEqual(s["error_counts"], {"recall": 1, "conceptual": 1, "execution": 1})
            self.assertEqual(s["subskills"]["btree-lookup-cost"]["level"], 2)
            self.assertEqual(s["subskills"]["btree-lookup-cost"]["next_review_date"], "2026-12-23")

    def test_only_a_due_pass_lengthens_the_interval(self):
        with tempfile.TemporaryDirectory() as td:
            p = self._write(td, _sample_state())
            for _ in range(4):  # Due on the first pass only.
                self._record(p, "--type", "predict", "--passed", "true")
            ss = rs.load_state(p)[0]["subskills"]["btree-lookup-cost"]
            self.assertEqual((ss["interval_days"], ss["repetitions"], ss["next_review_date"]), (6, 2, "2026-12-28"))
            self.assertEqual(len(ss["independent_checks"]), 4)

            self._record(p, "--type", "predict", "--passed", "true", "--today", "2026-12-28")
            self.assertEqual(rs.load_state(p)[0]["subskills"]["btree-lookup-cost"]["interval_days"], 15)

            # An early fail still counts, and a pass on the same day does not undo it.
            self._record(p, "--type", "predict", "--passed", "false", "--today", "2026-12-30")
            self._record(p, "--type", "predict", "--passed", "true", "--today", "2026-12-30")
            ss = rs.load_state(p)[0]["subskills"]["btree-lookup-cost"]
            self.assertEqual((ss["repetitions"], ss["next_review_date"]), (0, "2026-12-31"))

    def test_weak_prerequisite_is_retested_without_growth(self):
        with tempfile.TemporaryDirectory() as td:
            state = _sample_state()
            other = state["subskills"]["covering-indexes"]
            other.update(skipped=False, level=3, interval_days=15, repetitions=3, next_review_date="2027-01-05")
            p = self._write(td, state)
            weak = ("--weak-prereq", "covering-indexes")
            self.assertEqual(self._record(p, "--type", "transfer", "--passed", "false", *weak), 0)
            ss = rs.load_state(p)[0]["subskills"]["covering-indexes"]
            self.assertEqual((ss["level"], ss["next_review_date"]), (3, "2026-12-23"))
            self._record(p, "--type", "cold_recall", "--passed", "true", "--today", "2026-12-23", subskill="covering-indexes")
            ss = rs.load_state(p)[0]["subskills"]["covering-indexes"]
            self.assertEqual((ss["interval_days"], ss["repetitions"]), (15, 3))

            before = p.read_text(encoding="utf-8")
            self.assertEqual(self._record(p, "--type", "transfer", "--passed", "true", *weak), 1)
            self.assertEqual(self._record(p, "--type", "transfer", "--passed", "false", "--weak-prereq", "nope"), 1)
            self.assertEqual(self._record(p, "--type", "transfer", "--passed", "false", "--weak-prereq", "btree-lookup-cost"), 1)
            self.assertEqual(p.read_text(encoding="utf-8"), before)

    def test_due_reviews_shows_the_last_three_notes(self):
        with tempfile.TemporaryDirectory() as td:
            p = self._write(td, _sample_state())
            for i in range(4):
                self._record(p, "--type", "predict", "--passed", "true", "--note", f"question {i}")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rs.main(["due-reviews", str(p), "--today", "2026-12-28", "--json"])
            self.assertEqual(json.loads(out.getvalue())["due"][0]["recent_notes"], ["question 1", "question 2", "question 3"])

    def test_yaml_parser_edge_cases(self):
        parse = rs.parse_yaml_subset
        self.assertEqual(parse("a:\n- x: 1\n  y: 2\nb: 3"), {"a": [{"x": 1, "y": 2}], "b": 3})
        self.assertEqual(parse("- a:\n  b: 2"), [{"a": None, "b": 2}])
        self.assertEqual(parse("a: don't know # note"), {"a": "don't know"})
        self.assertEqual(parse("a: 1\r\nb: 2\r\n"), {"a": 1, "b": 2})
        with self.assertRaisesRegex(ValueError, "Duplicate key"):
            parse("level: 1\nlevel: 5")
        for text in ("x\u2028y", "x\x85y", "- item", "it's # 1", 'q"\\', "2026-01-01", "yes"):
            for obj in ({"k": text}, {"k": [{"n": text}]}, {"k": [text]}):
                self.assertEqual(parse(rs.dump_yaml_canonical(obj)), obj)

    def test_validation_reports_unhashable_values(self):
        bad = _sample_state()
        bad["subskills"]["btree-lookup-cost"]["effective_frameworks"] = [{}]
        self.assertTrue(any("effective_frameworks" in e for e in rs.validate_state(bad)))

    def test_documented_commands_match_cli(self):
        docs = [REPO_ROOT / "README.md", *sorted((REPO_ROOT / "skills").rglob("*.md"))]
        parser = rs.build_parser()
        seen = 0
        for doc in docs:
            text = doc.read_text(encoding="utf-8").replace("\\\n", " ")
            for line in text.splitlines():
                if not re.match(r"python3 \S+review_scheduler\.py ", line):
                    continue
                for placeholder, value in (("<true|false>", "true"), ("<check-type>", "transfer"), ("<framework>", "socratic"), ("<recall|execution>", "recall")):
                    line = line.replace(placeholder, value)
                argv = shlex.split(re.sub(r"[<>]", "", line))[2:]
                with self.subTest(doc=doc.name, command=line):
                    parser.parse_args(argv)
                seen += 1
        self.assertGreater(seen, 10)

    def test_documented_state_template_is_valid(self):
        text = (REPO_ROOT / "skills/adaptive-learner/references/diagnostic-protocol.md").read_text(encoding="utf-8")
        block = re.search(r"```yaml\n(.*?)```", text, re.DOTALL).group(1)
        self.assertEqual(rs.validate_state(rs.parse_yaml_subset(block)), [])


if __name__ == "__main__":
    unittest.main()
