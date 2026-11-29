import io
import json
import unittest
from contextlib import redirect_stdout

import tool


class RetryGuardTests(unittest.TestCase):
    def test_bounded_exponential_without_jitter(self):
        schedule = tool.build_schedule(
            attempts=4, base=0.5, factor=3, cap=2, jitter="none", seed=None
        )
        self.assertEqual([row["delay_seconds"] for row in schedule], [0.5, 1.5, 2, 2])
        self.assertEqual(schedule[-1]["elapsed_seconds"], 6.0)

    def test_seeded_full_jitter_is_reproducible_and_bounded(self):
        one = tool.build_schedule(3, 1, 2, 10, "full", seed=123)
        two = tool.build_schedule(3, 1, 2, 10, "full", seed=123)
        self.assertEqual(one, two)
        for row in one:
            self.assertGreaterEqual(row["delay_seconds"], 0)
            self.assertLessEqual(row["delay_seconds"], row["max_delay_seconds"])

    def test_unsafe_method_warning(self):
        warnings = tool.warnings_for("post", "none", None)
        self.assertEqual(len(warnings), 1)
        self.assertIn("POST", warnings[0])
        self.assertEqual(tool.warnings_for("GET", "none", None), [])

    def test_cli_emits_json_document(self):
        out = io.StringIO()
        with redirect_stdout(out):
            rc = tool.main([
                "--attempts", "2", "--base", "1", "--factor", "2",
                "--cap", "5", "--method", "PATCH"
            ])
        doc = json.loads(out.getvalue())
        self.assertEqual(rc, 0)
        self.assertTrue(doc["offline"])
        self.assertEqual(doc["total_wait_seconds"], 3.0)
        self.assertEqual(doc["schedule"][1]["delay_seconds"], 2.0)
        self.assertIn("not generally safe", doc["warnings"][0])


if __name__ == "__main__":
    unittest.main()
