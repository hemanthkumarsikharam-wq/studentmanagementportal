import os
import subprocess
import sys
import unittest

from validators import validate_marks


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class MainProgramTestCase(unittest.TestCase):
    def test_main_menu_starts_and_exits(self):
        result = subprocess.run(
            [sys.executable, os.path.join(PROJECT_ROOT, "main.py")],
            input="9\n",
            capture_output=True,
            cwd=PROJECT_ROOT,
            text=True,
            timeout=10,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("STUDENT MANAGEMENT SYSTEM", result.stdout)
        self.assertIn("Thank you!", result.stdout)

    def test_validate_marks_preserves_numeric_input(self):
        marks = validate_marks(85.5)

        self.assertEqual(marks, 85.5)
        self.assertIsInstance(marks, float)


if __name__ == "__main__":
    unittest.main()
