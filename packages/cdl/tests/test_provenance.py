"""CDL provenance binds maintained CXF and its lock, excluding replay artifacts."""

from pathlib import Path
import shutil
import tempfile
import unittest

from conformance.provenance import corpus_digest


def digest(root):
    return corpus_digest(root, "cdl")


PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parents[1]


class Provenance(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "conformance").mkdir()
        shutil.copy2(ROOT / "conformance/provenance.py", self.root / "conformance/provenance.py")
        from conformance.schedule_runtime import copy_context

        copy_context(ROOT, self.root)
        self.package = self.root / "packages/cdl"
        self.package.mkdir(parents=True)

    def test_cxf_lock_and_runtime_source_changes_invalidate_evidence(self):
        for name in ["rules/fc01.jsonld", "Cargo.lock", "src/main.rs", "runner.py"]:
            with self.subTest(name=name):
                path = self.package / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("before")
                before = digest(self.root)
                path.write_text("after")
                self.assertNotEqual(digest(self.root), before)

    def test_generated_replay_cxf_does_not_change_its_own_digest(self):
        before = digest(self.root)
        path = self.package / "build/replay/graph.jsonld"
        path.parent.mkdir(parents=True)
        path.write_text("generated")
        self.assertEqual(digest(self.root), before)


if __name__ == "__main__":
    unittest.main()
