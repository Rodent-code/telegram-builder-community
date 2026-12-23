import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.qa.privacy import check, find_sensitive


class TestSensitivePatterns(unittest.TestCase):

    def test_clean_text(self):
        self.assertEqual(
            find_sensitive("Telegram Builder"),
            [],
        )

    def test_telegram_token(self):
        value = "123456789:" + "A" * 35
        self.assertIn(
            "Telegram token",
            find_sensitive(value),
        )

    def test_github_token(self):
        value = "ghp_" + "A" * 36
        self.assertIn(
            "GitHub token",
            find_sensitive(value),
        )

    def test_private_key(self):
        value = "-----BEGIN " + "PRIVATE KEY-----"
        self.assertIn(
            "Private key",
            find_sensitive(value),
        )

    def test_email(self):
        value = "test" + "@" + "example.invalid"
        self.assertIn(
            "Email address",
            find_sensitive(value),
        )

    def test_private_path(self):
        value = "/" + "home" + "/example"
        self.assertIn(
            "Private filesystem path",
            find_sensitive(value),
        )


class TestPrivacyChecker(unittest.TestCase):

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.git("init", "-q")

    def git(self, *args):
        subprocess.run(
            ["git", *args],
            cwd=self.root,
            check=True,
            capture_output=True,
        )

    def write(self, content):
        path = self.root / "README.md"
        path.write_text(content, encoding="utf-8")

    def test_clean_repository(self):
        self.write("# Test project")
        self.git("add", "README.md")
        self.assertEqual(check(self.root), [])

    def test_untracked_secret(self):
        self.write("123456789:" + "A" * 35)
        self.assertTrue(check(self.root))

    def test_staged_secret(self):
        self.write("ghp_" + "A" * 36)
        self.git("add", "README.md")
        self.assertTrue(
            check(self.root, staged=True)
        )

    def test_index_isolation(self):
        self.write("# Safe content")
        self.git("add", "README.md")

        self.write("ghp_" + "A" * 36)

        self.assertEqual(
            check(self.root, staged=True),
            [],
        )
        self.assertTrue(check(self.root))

    def test_secret_not_disclosed(self):
        secret = "ghp_" + "A" * 36
        self.write(secret)

        errors = check(self.root)

        self.assertTrue(errors)
        self.assertNotIn(secret, str(errors))


if __name__ == "__main__":
    unittest.main()
