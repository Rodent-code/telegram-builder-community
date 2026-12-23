import unittest

from PIL import Image, PngImagePlugin

from scripts.qa import translations, assets
from tests.test_qa import QATestCase


class TestTranslations(QATestCase):

    def setUp(self):
        super().setUp()

        for en_name, ru_name in translations.DOCUMENT_PAIRS:
            if en_name in translations.TABLE_DOCUMENTS:
                content = (
                    "# Test\n\n"
                    "| Name | Status |\n"
                    "| --- | --- |\n"
                    "| Core | Completed |\n"
                )

                self.write(en_name, content)
                self.write(ru_name, content)

    def test_valid_translations(self):
        self.assertEqual(translations.check(self.root), [])

    def test_heading_mismatch(self):
        self.write(
            "docs/ru/README.md",
            "# Test\n## Extra section\n",
        )

        self.assertIn(
            "Heading mismatch: README.md / docs/ru/README.md",
            translations.check(self.root),
        )

    def test_heading_level_mismatch(self):
        self.write("README.md", "# Test\n## Section\n")
        self.write("docs/ru/README.md", "# Test\n### Section\n")

        self.assertIn(
            "Heading mismatch: README.md / docs/ru/README.md",
            translations.check(self.root),
        )

    def test_missing_translation(self):
        (self.root / "docs/ru/README.md").unlink()

        self.assertIn(
            "Cannot compare: README.md / docs/ru/README.md",
            translations.check(self.root),
        )

    def test_invalid_utf8(self):
        path = self.root / "docs/ru/README.md"
        path.write_bytes(b"\xff")

        self.assertIn(
            "Cannot compare: README.md / docs/ru/README.md",
            translations.check(self.root),
        )

    def test_missing_table(self):
        self.write("docs/ru/ROADMAP.md", "# Test\n")

        self.assertIn(
            "Missing table: docs/en/ROADMAP.md / docs/ru/ROADMAP.md",
            translations.check(self.root),
        )

    def test_table_mismatch(self):
        self.write(
            "docs/ru/ROADMAP.md",
            "# Test\n\n"
            "| Name | Status |\n"
            "| --- | --- |\n"
            "| Core | Planned |\n",
        )

        self.assertIn(
            "Table mismatch: docs/en/ROADMAP.md / docs/ru/ROADMAP.md",
            translations.check(self.root),
        )


class TestAssets(QATestCase):

    def setUp(self):
        super().setUp()

        for filename, rules in assets.REQUIRED_ASSETS.items():
            self.create_image(filename, rules["size"])

    def create_image(
        self,
        filename,
        size,
        mode="RGB",
        image_format="PNG",
        **options,
    ):
        path = self.root / filename
        path.parent.mkdir(parents=True, exist_ok=True)

        with Image.new(mode, size) as image:
            image.save(
                path,
                format=image_format,
                **options,
            )

    def test_valid_assets(self):
        self.assertEqual(assets.check(self.root), [])

    def test_missing_asset(self):
        (self.root / "assets/logo.png").unlink()

        self.assertIn(
            "Missing asset: assets/logo.png",
            assets.check(self.root),
        )

    def test_invalid_dimensions(self):
        self.create_image("assets/logo.png", (64, 64))

        self.assertIn(
            "Invalid dimensions: assets/logo.png",
            assets.check(self.root),
        )

    def test_invalid_color_mode(self):
        self.create_image(
            "assets/logo.png",
            (512, 512),
            mode="RGBA",
        )

        self.assertIn(
            "Invalid color mode: assets/logo.png",
            assets.check(self.root),
        )

    def test_invalid_format(self):
        self.create_image(
            "assets/logo.png",
            (512, 512),
            image_format="JPEG",
        )

        self.assertIn(
            "Invalid format: assets/logo.png",
            assets.check(self.root),
        )

    def test_corrupted_asset(self):
        path = self.root / "assets/logo.png"
        path.write_bytes(b"Invalid image")

        self.assertIn(
            "Invalid or unreadable asset: assets/logo.png",
            assets.check(self.root),
        )

    def test_oversized_asset(self):
        limit = assets.REQUIRED_ASSETS[
            "assets/logo.png"
        ]["max_bytes"]

        path = self.root / "assets/logo.png"
        path.write_bytes(b"\x00" * (limit + 1))

        self.assertIn(
            "Asset too large: assets/logo.png",
            assets.check(self.root),
        )

    def test_metadata(self):
        metadata = PngImagePlugin.PngInfo()
        metadata.add_text("Comment", "Test metadata")

        self.create_image(
            "assets/logo.png",
            (512, 512),
            pnginfo=metadata,
        )

        self.assertIn(
            "Metadata detected: assets/logo.png",
            assets.check(self.root),
        )

    def test_exif(self):
        exif = Image.Exif()
        exif[270] = "Test description"

        self.create_image(
            "assets/logo.png",
            (512, 512),
            exif=exif,
        )

        self.assertIn(
            "EXIF detected: assets/logo.png",
            assets.check(self.root),
        )

    def test_symbolic_link(self):
        path = self.root / "assets/logo.png"
        path.unlink()
        path.symlink_to(self.root / "assets/banner.png")

        self.assertIn(
            "Symbolic link: assets/logo.png",
            assets.check(self.root),
        )


if __name__ == "__main__":
    unittest.main()
