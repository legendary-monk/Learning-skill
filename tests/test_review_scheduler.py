import importlib.util
import json
import sys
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


if __name__ == "__main__":
    unittest.main()
