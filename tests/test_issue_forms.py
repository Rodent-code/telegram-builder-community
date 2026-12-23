import unittest

import yaml

from scripts.qa import issue_forms
from tests.test_qa import QATestCase


class TestIssueForms(QATestCase):

    def setUp(self):
        super().setUp()

        self.form = {
            "name": "Test form",
            "description": "Test description",
            "title": "[Test]: ",
            "body": [
                {
                    "type": "input",
                    "id": "test_input",
                    "attributes": {
                        "label": "Test input",
                    },
                    "validations": {
                        "required": True,
                    },
                },
            ],
        }

        for filename in issue_forms.REQUIRED_FORMS:
            self.write(
                filename,
                yaml.safe_dump(self.form),
            )

        self.config = {
            "blank_issues_enabled": False,
            "contact_links": [
                {
                    "name": "Support",
                    "url": "https://example.invalid",
                    "about": "Community support",
                },
            ],
        }

        self.write(
            issue_forms.CONFIG_FILE,
            yaml.safe_dump(self.config),
        )

    def test_valid_config(self):
        self.assertEqual(
            issue_forms.validate_config(self.config),
            [],
        )

    def test_invalid_config_root(self):
        self.assertTrue(
            issue_forms.validate_config([])
        )

    def test_blank_issues_enabled(self):
        self.config["blank_issues_enabled"] = True
        self.assertTrue(
            issue_forms.validate_config(self.config)
        )

    def test_empty_contact_links(self):
        self.config["contact_links"] = []
        self.assertTrue(
            issue_forms.validate_config(self.config)
        )

    def test_invalid_contact_link(self):
        self.config["contact_links"] = ["invalid"]
        self.assertTrue(
            issue_forms.validate_config(self.config)
        )

    def test_missing_contact_name(self):
        del self.config["contact_links"][0]["name"]
        self.assertTrue(
            issue_forms.validate_config(self.config)
        )

    def test_invalid_contact_url(self):
        self.config["contact_links"][0]["url"] = "invalid"
        self.assertTrue(
            issue_forms.validate_config(self.config)
        )

    def test_missing_config(self):
        (self.root / issue_forms.CONFIG_FILE).unlink()
        self.assertTrue(issue_forms.check(self.root))

    def test_invalid_config_yaml(self):
        self.write(issue_forms.CONFIG_FILE, "contact_links: [")
        self.assertTrue(issue_forms.check(self.root))

    def validate(self):
        return issue_forms.validate_form(self.form)

    def test_valid_forms(self):
        self.assertEqual(issue_forms.check(self.root), [])

    def test_valid_structure(self):
        self.assertEqual(self.validate(), [])

    def test_invalid_root(self):
        self.assertIn(
            "Expected a mapping",
            issue_forms.validate_form([]),
        )

    def test_missing_name(self):
        del self.form["name"]

        self.assertIn(
            "Invalid or missing field: name",
            self.validate(),
        )

    def test_empty_body(self):
        self.form["body"] = []

        self.assertIn(
            "Invalid form body",
            self.validate(),
        )

    def test_invalid_field(self):
        self.form["body"] = ["invalid"]

        self.assertIn(
            "Field 1: Expected a mapping",
            self.validate(),
        )

    def test_invalid_type(self):
        self.form["body"][0]["type"] = "unknown"

        self.assertIn(
            "Field 1: Invalid field type",
            self.validate(),
        )

    def test_invalid_attributes(self):
        self.form["body"][0]["attributes"] = []

        self.assertIn(
            "Field 1: Invalid attributes",
            self.validate(),
        )

    def test_invalid_id(self):
        self.form["body"][0]["id"] = "invalid id"

        self.assertIn(
            "Field 1: Invalid ID",
            self.validate(),
        )

    def test_duplicate_id(self):
        self.form["body"].append(
            self.form["body"][0].copy()
        )

        self.assertIn(
            "Field 2: Duplicate ID",
            self.validate(),
        )

    def test_missing_label(self):
        del self.form["body"][0]["attributes"]["label"]

        self.assertIn(
            "Field 1: Missing label",
            self.validate(),
        )

    def test_missing_markdown_value(self):
        self.form["body"] = [
            {
                "type": "markdown",
                "attributes": {},
            }
        ]

        self.assertIn(
            "Field 1: Missing markdown value",
            self.validate(),
        )

    def test_invalid_dropdown_options(self):
        field = self.form["body"][0]
        field["type"] = "dropdown"
        field["attributes"]["options"] = []

        self.assertIn(
            "Field 1: Invalid options",
            self.validate(),
        )

    def test_invalid_dropdown_option(self):
        field = self.form["body"][0]
        field["type"] = "dropdown"
        field["attributes"]["options"] = [123]

        self.assertIn(
            "Field 1: Invalid dropdown option",
            self.validate(),
        )

    def test_invalid_checkbox_option(self):
        field = self.form["body"][0]
        field["type"] = "checkboxes"
        field["attributes"]["options"] = ["invalid"]

        self.assertIn(
            "Field 1: Invalid checkbox option",
            self.validate(),
        )

    def test_invalid_checkbox_validation(self):
        field = self.form["body"][0]
        field["type"] = "checkboxes"
        field["attributes"]["options"] = [
            {
                "label": "Confirmation",
                "required": "yes",
            }
        ]

        self.assertIn(
            "Field 1: Invalid checkbox validation",
            self.validate(),
        )

    def test_invalid_validations(self):
        self.form["body"][0]["validations"] = []

        self.assertIn(
            "Field 1: Invalid validations",
            self.validate(),
        )

    def test_invalid_required_value(self):
        self.form["body"][0]["validations"]["required"] = 1

        self.assertIn(
            "Field 1: Invalid required value",
            self.validate(),
        )

    def test_missing_form(self):
        filename = issue_forms.REQUIRED_FORMS[0]
        (self.root / filename).unlink()

        self.assertIn(
            f"Missing form: {filename}",
            issue_forms.check(self.root),
        )

    def test_invalid_yaml(self):
        filename = issue_forms.REQUIRED_FORMS[0]
        self.write(filename, "body: [")

        self.assertIn(
            f"Invalid YAML: {filename}",
            issue_forms.check(self.root),
        )


if __name__ == "__main__":
    unittest.main()
