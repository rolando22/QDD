from __future__ import annotations

import re
import unittest
from pathlib import Path


TEMPLATE = Path(__file__).parents[1] / "assets" / "explainer-template.html"
QUALITY = Path(__file__).parents[1] / "references" / "html-quality.md"


class ExplainerTemplateTests(unittest.TestCase):
    def test_template_is_local_and_has_accessibility_landmarks(self) -> None:
        content = TEMPLATE.read_text(encoding="utf-8")

        self.assertIn('<html lang="es">', content)
        self.assertIn("<main", content)
        self.assertEqual(content.count("<h1>"), 1)
        self.assertNotRegex(content, re.compile(r"(?:src|href)=[\"']https?://"))
        self.assertIn("prefers-reduced-motion", content)

    def test_quality_contract_keeps_deterministic_diagram_rules(self) -> None:
        content = QUALITY.read_text(encoding="utf-8")

        for marker in (
            "theme: 'base'",
            "flowchart TD",
            "18–20 px",
            "Ctrl/Cmd-scroll",
            "page-level `.node`",
            "stateDiagram-v2",
        ):
            self.assertIn(marker, content)


if __name__ == "__main__":
    unittest.main()
