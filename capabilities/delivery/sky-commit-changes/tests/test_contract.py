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

    def test_strict_rules_remain_explicit_and_verbatim(self) -> None:
        content = SKILL.read_text(encoding="utf-8")
        section = content.split("## Critical Rules\n", 1)[-1].split("## Reference Loading", 1)[0].strip()
        expected = (
            '- The description is short, concrete, imperative, and no longer than 72\n'
            '  characters.\n'
            '- The body explains why the change is necessary; it does not narrate the diff.\n'
            '- Jira Release trailers are emitted only from a confirmed record. Never use\n'
            '  `TBD`, a guessed ID, or an inferred operational flag as a real trailer.\n'
            '- `Refs` contains implementation tickets, not the epic.\n'
            '- A release-metadata-only commit belongs to the release owner, not this\n'
            '  feature/fix commit capability.\n'
            '- A failed hook, signature, or repository policy is a blocker. Do not bypass it.'
        )
        self.assertEqual(section, expected)


if __name__ == "__main__":
    unittest.main()
