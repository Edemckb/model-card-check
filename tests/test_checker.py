from pathlib import Path
import tempfile
import unittest

from model_card_check import check_model_card
from model_card_check.cli import main


VALID_CARD = """---
license: apache-2.0
language:
- en
tags:
- text-generation
pipeline_tag: text-generation
---

# Example Model

## Model Details
This model demonstrates a complete card maintained by Example Author.

## Intended Uses
Use it for local testing and educational examples.

## Limitations
It may produce inaccurate output and should be reviewed.

## Evaluation
The example reports task-specific accuracy on a held-out set.

## Contact
Open an issue at https://github.com/example/project.
"""


class CheckerTests(unittest.TestCase):
    def write_card(self, content: str) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "README.md"
        path.write_text(content, encoding="utf-8")
        return path

    def test_complete_card_passes(self) -> None:
        report = check_model_card(self.write_card(VALID_CARD))
        self.assertEqual(report.errors, 0)
        self.assertTrue(report.passed)

    def test_missing_front_matter_fails(self) -> None:
        report = check_model_card(self.write_card("# Model\n\nTODO"))
        self.assertGreater(report.errors, 0)
        self.assertIn("missing-front-matter", {item.code for item in report.findings})

    def test_strict_mode_fails_on_warnings(self) -> None:
        path = self.write_card(VALID_CARD.replace("pipeline_tag: text-generation\n", ""))
        self.assertEqual(main([str(path)]), 0)
        self.assertEqual(main(["--strict", str(path)]), 1)


if __name__ == "__main__":
    unittest.main()

