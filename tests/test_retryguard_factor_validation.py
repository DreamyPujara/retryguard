import subprocess
import sys
import unittest
from pathlib import Path

import tool


class FactorValidationTests(unittest.TestCase):
    def test_build_schedule_rejects_decreasing_factor(self):
        with self.assertRaisesRegex(ValueError, "factor must be at least 1"):
            tool.build_schedule(attempts=3, base=1.0, factor=0.5, cap=10.0)

    def test_cli_rejects_decreasing_factor_before_json_output(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, str(root / "tool.py"), "--factor", "0.5"],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("must be at least 1", result.stderr)


if __name__ == "__main__":
    unittest.main()
