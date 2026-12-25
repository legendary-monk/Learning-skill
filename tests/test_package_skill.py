import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PACKAGER_PATH = REPO_ROOT / "scripts" / "package_skill.py"
SKILL_DIR = REPO_ROOT / "skills" / "adaptive-learner"

spec = importlib.util.spec_from_file_location("package_skill", PACKAGER_PATH)
pk = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(pk)


class TestPackageSkill(unittest.TestCase):
    def test_zip_package_structure_and_exclusions(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "adaptive-learner.zip"
            pk.build_zip(SKILL_DIR, out)
            self.assertTrue(out.is_file())
            with zipfile.ZipFile(out, "r") as zf:
                names = zf.namelist()
            self.assertIn("adaptive-learner/SKILL.md", names)
            self.assertIn("adaptive-learner/CONSTITUTION.md", names)
            self.assertIn("adaptive-learner/scripts/review_scheduler.py", names)
            for n in names:
                self.assertNotIn("/.learn/", n)
                self.assertNotIn("/__pycache__/", n)
                self.assertFalse(n.endswith(".pyc"))

    def test_committed_zip_matches_sources(self):
        with zipfile.ZipFile(REPO_ROOT / "adaptive-learner.zip") as zf:
            packed = {n: zf.read(n) for n in zf.namelist()}
        expected = {
            f"adaptive-learner/{f.relative_to(SKILL_DIR).as_posix()}": f.read_bytes()
            for f in pk._collect_skill_files(SKILL_DIR)
        }
        self.assertEqual(sorted(packed), sorted(expected))
        stale = [n for n in expected if packed[n] != expected[n]]
        self.assertEqual(stale, [], "Rebuild: python3 scripts/package_skill.py --output adaptive-learner.zip")

    def test_single_file_export(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "single.md"
            pk.build_single_file(SKILL_DIR, out)
            text = out.read_text(encoding="utf-8")
            self.assertIn("<!-- SOURCE: SKILL.md -->", text)
            self.assertIn("<!-- SOURCE: CONSTITUTION.md -->", text)
            self.assertIn("<!-- SOURCE: frameworks/socratic.md -->", text)
            self.assertIn("<!-- SOURCE: schemas/state.schema.yaml -->", text)

    def test_compact_export_within_limit(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "compact.md"
            pk.build_compact(SKILL_DIR, out)
            text = out.read_text(encoding="utf-8")
            self.assertLessEqual(len(text), 8000)
            self.assertIn("**Honesty:**", text)
            self.assertIn("resume from:", text)


if __name__ == "__main__":
    unittest.main()
