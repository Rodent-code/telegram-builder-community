import tempfile
import unittest
from pathlib import Path

from scripts.qa import documents, links


class QATestCase(unittest.TestCase):

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

        for filename in documents.REQUIRED_DOCUMENTS:
            path = self.root / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                "# Test document\n",
                encoding="utf-8",
            )

    def write(self, filename, content):
        path = self.root / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


class TestDocuments(QATestCase):

    def test_valid_documents(self):
        self.assertEqual(documents.check(self.root), [])

    def test_missing_document(self):
        (self.root / "README.md").unlink()

        self.assertIn(
            "Missing document: README.md",
            documents.check(self.root),
        )

    def test_empty_document(self):
        self.write("README.md", "")

        self.assertIn(
            "Empty document: README.md",
            documents.check(self.root),
        )

    def test_whitespace_document(self):
        self.write("README.md", " \n\t")

        self.assertIn(
            "Empty document: README.md",
            documents.check(self.root),
        )

    def test_missing_heading(self):
        self.write("README.md", "Plain text")

        self.assertIn(
            "Missing heading: README.md",
            documents.check(self.root),
        )

    def test_invalid_utf8(self):
        (self.root / "README.md").write_bytes(b"\xff")

        self.assertIn(
            "Invalid UTF-8: README.md",
            documents.check(self.root),
        )

    def test_symbolic_link(self):
        path = self.root / "README.md"
        path.unlink()
        path.symlink_to(self.root / "CONTRIBUTING.md")

        self.assertIn(
            "Symbolic link: README.md",
            documents.check(self.root),
        )


class TestLinks(QATestCase):

    def test_valid_documents(self):
        self.assertEqual(links.check(self.root), [])

    def test_valid_relative_link(self):
        self.write(
            "README.md",
            "# Test\n[About](docs/en/ABOUT.md)\n",
        )

        self.assertEqual(links.check(self.root), [])

    def test_parent_relative_link(self):
        self.write(
            "docs/ru/README.md",
            "# Test\n[Home](../../README.md)\n",
        )

        self.assertEqual(links.check(self.root), [])

    def test_broken_link(self):
        self.write(
            "README.md",
            "# Test\n[Missing](missing.md)\n",
        )

        self.assertIn(
            "README.md: Broken link: missing.md",
            links.check(self.root),
        )

    def test_unsafe_link(self):
        self.write(
            "README.md",
            "# Test\n[Outside](../outside.md)\n",
        )

        self.assertIn(
            "README.md: Unsafe link: ../outside.md",
            links.check(self.root),
        )

    def test_external_link(self):
        self.write(
            "README.md",
            "# Test\n[GitHub](https://github.com)\n",
        )

        self.assertEqual(links.check(self.root), [])

    def test_fragment_link(self):
        self.write(
            "README.md",
            "# Test\n[Section](#test)\n",
        )

        self.assertEqual(links.check(self.root), [])

    def test_encoded_path(self):
        self.write("test file.md", "# Test")

        self.write(
            "README.md",
            "# Test\n[File](test%20file.md)\n",
        )

        self.assertEqual(links.check(self.root), [])

    def test_broken_image(self):
        self.write(
            "README.md",
            "# Test\n![Logo](assets/logo.png)\n",
        )

        self.assertIn(
            "README.md: Broken link: assets/logo.png",
            links.check(self.root),
        )

    def test_missing_document(self):
        (self.root / "README.md").unlink()

        self.assertIn(
            "Unavailable document: README.md",
            links.check(self.root),
        )


if __name__ == "__main__":
    unittest.main()
