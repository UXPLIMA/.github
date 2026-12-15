import tempfile
import unittest
from pathlib import Path

import sync


class SyncTest(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.target = Path(self._dir.name)

    def tearDown(self):
        self._dir.cleanup()

    def test_write_creates_docs_internals(self):
        self.assertEqual(sync.main(["--write", str(self.target)]), 0)
        page = self.target / "docs/internals/uxm-conventions.md"
        self.assertEqual(page.read_bytes(), (sync.SOURCE_ROOT / "docs/internals/uxm-conventions.md").read_bytes())
        self.assertTrue((self.target / ".editorconfig").is_file())

    def test_write_then_check_is_clean(self):
        sync.main(["--write", str(self.target)])
        self.assertEqual(sync.drifted(self.target), [])
        self.assertEqual(sync.main(["--check", str(self.target)]), 0)

    def test_check_reports_drift(self):
        sync.main(["--write", str(self.target)])
        page = self.target / "docs/internals/uxm-conventions.md"
        page.write_text(page.read_text(encoding="utf-8") + "local edit\n", encoding="utf-8")
        self.assertEqual(sync.drifted(self.target), ["docs/internals/uxm-conventions.md"])
        self.assertEqual(sync.main(["--check", str(self.target)]), 1)

    def test_plugin_writes_the_shared_plugin_files(self):
        self.assertEqual(sync.main(["--write", "--plugin", str(self.target)]), 0)
        self.assertEqual((self.target / "CLAUDE.md").read_text(encoding="utf-8"), "@AGENTS.md\n")
        self.assertTrue((self.target / "docs/operations/development.md").is_file())
        self.assertEqual(sync.main(["--check", "--plugin", str(self.target)]), 0)

    def test_plugin_files_stay_out_without_the_flag(self):
        sync.main(["--write", str(self.target)])
        self.assertFalse((self.target / "AGENTS.md").exists())
        self.assertIn("AGENTS.md", sync.drifted(self.target, plugin=True))

    def test_check_reports_missing_file(self):
        self.assertIn(".editorconfig", sync.drifted(self.target))


if __name__ == "__main__":
    unittest.main()
