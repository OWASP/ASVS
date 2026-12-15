import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent


class ValidateTranslationCLITest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)
        dst = self.repo / "5.0" / "tools" / "translation_validation"
        dst.mkdir(parents=True)
        for name in (
            "validate_translation.py",
            "req_check.py",
            "structural_check.py",
        ):
            shutil.copy2(TOOLS / name, dst / name)
        self.script = dst / "validate_translation.py"

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, folder="xx"):
        return subprocess.run(
            [sys.executable, str(self.script), "--translated-folder", folder],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def test_missing_translated_directory_fails(self):
        (self.repo / "5.0" / "en").mkdir(parents=True)
        result = self.run_cli("missing")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Translated directory not found", result.stdout)

    def test_missing_original_directory_fails(self):
        (self.repo / "5.0" / "xx").mkdir(parents=True)
        result = self.run_cli("xx")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Original directory not found", result.stdout)

    def test_empty_source_directory_fails(self):
        (self.repo / "5.0" / "en").mkdir(parents=True)
        (self.repo / "5.0" / "xx").mkdir(parents=True)
        result = self.run_cli("xx")
        self.assertEqual(result.returncode, 1)
        self.assertIn("No source Markdown chapters found", result.stdout)


if __name__ == "__main__":
    unittest.main()
