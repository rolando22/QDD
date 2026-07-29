from __future__ import annotations

import re
import unittest
from pathlib import Path


TEMPLATE = Path(__file__).parents[1] / "assets" / "explainer-template.html"


class ExplainerTemplateTests(unittest.TestCase):
    def test_template_is_local_and_has_accessibility_landmarks(self) -> None:
        content = TEMPLATE.read_text(encoding="utf-8")

        self.assertIn('<html lang="es">', content)
        self.assertIn("<main", content)
        self.assertEqual(content.count("<h1>"), 1)
        self.assertNotRegex(content, re.compile(r"(?:src|href)=[\"']https?://"))
        self.assertIn("prefers-reduced-motion", content)


if __name__ == "__main__":
    unittest.main()
