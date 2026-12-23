import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import Mock, patch

from scripts import check as runner


class TestRunner(unittest.TestCase):

    def run_checks(self, checks):
        output = io.StringIO()

        with patch.object(runner, "CHECKS", checks):
            with redirect_stdout(output):
                result = runner.main()

        return result, output.getvalue()

    def test_all_checks_pass(self):
        checks = (
            ("First", Mock(return_value=[])),
            ("Second", Mock(return_value=[])),
        )

        result, output = self.run_checks(checks)

        self.assertEqual(result, 0)
        self.assertIn("Passed: 2", output)
        self.assertIn("Failed: 0", output)

    def test_failed_check(self):
        checks = (
            ("First", Mock(return_value=["Test error"])),
        )

        result, output = self.run_checks(checks)

        self.assertEqual(result, 1)
        self.assertIn("Failed: 1", output)
        self.assertIn("[ERROR] Test error", output)

    def test_multiple_errors(self):
        checks = (
            ("First", Mock(return_value=["Error A", "Error B"])),
            ("Second", Mock(return_value=["Error C"])),
        )

        result, output = self.run_checks(checks)

        self.assertEqual(result, 1)
        self.assertIn("Errors: 3", output)
        self.assertIn("Failed: 2", output)

    def test_unexpected_exception(self):
        checks = (
            (
                "First",
                Mock(side_effect=RuntimeError("Private detail")),
            ),
        )

        result, output = self.run_checks(checks)

        self.assertEqual(result, 1)
        self.assertIn("Unexpected error: RuntimeError", output)
        self.assertNotIn("Private detail", output)

    def test_continues_after_failure(self):
        first = Mock(side_effect=ValueError("Test error"))
        second = Mock(return_value=[])

        checks = (
            ("First", first),
            ("Second", second),
        )

        result, output = self.run_checks(checks)

        self.assertEqual(result, 1)
        second.assert_called_once_with(runner.ROOT)
        self.assertIn("Passed: 1", output)
        self.assertIn("Failed: 1", output)


if __name__ == "__main__":
    unittest.main()
