from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]


class PresentationContractTests(unittest.TestCase):
    def test_exact_brief_preserves_certainty_and_evidence(self) -> None:
        quality = (ROOT / "references" / "presentation-quality-contract.md").read_text(
            encoding="utf-8"
        )
        delivery = (ROOT / "references" / "delivery-contract.md").read_text(
            encoding="utf-8"
        )

        for field in (
            "Type:",
            "Audience:",
            "Decision / learning outcome:",
            "Claims: EXISTING | INFERRED | PROPOSED",
            "Evidence inventory:",
            "Narrative constraints:",
            "Visual constraints:",
        ):
            self.assertIn(field, quality)
        self.assertIn("Publication: NOT_REQUESTED", delivery)
        self.assertIn("Narrative review: PASS | FAIL | NOT_RUN", delivery)


if __name__ == "__main__":
    unittest.main()
