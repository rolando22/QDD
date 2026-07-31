from __future__ import annotations

import unittest
from pathlib import Path


SKILL = Path(__file__).parents[1] / "SKILL.md"


class CommitChangesContractTests(unittest.TestCase):
    def test_identity_is_required_but_never_configured(self) -> None:
        content = SKILL.read_text(encoding="utf-8")

        for marker in (
            "git config --get user.name",
            "git config --get user.email",
            "never write Git config",
            "never supply a personal fallback",
            "return `BLOCKED`",
        ):
            self.assertIn(marker, content)


if __name__ == "__main__":
    unittest.main()
