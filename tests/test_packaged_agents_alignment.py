from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]

# Underscore form used by README.md, docs/ARCHITECTURE.md, and docs/CATALOG.md.
UNDERSCORE_AGENT = re.compile(r"`([a-z]+(?:_[a-z]+)*_auditor)`")
# Hyphenated directory form used by INSTALL.md (…/agent/<name>).
INSTALL_AGENT = re.compile(r"agent/([a-z]+(?:-[a-z]+)*)")


class PackagedAgentAlignmentTests(unittest.TestCase):
    def packaged_agents_on_disk(self) -> set[str]:
        agents = {
            path.parent.name.replace("-", "_")
            for path in ROOT.glob("capabilities/**/agent/*/AGENT.md")
        }
        self.assertTrue(agents, "no packaged agent/*/AGENT.md found on disk")
        return agents

    def test_every_documentation_source_lists_the_same_packaged_agents(self) -> None:
        on_disk = self.packaged_agents_on_disk()

        sources = {
            "README.md": set(
                UNDERSCORE_AGENT.findall((ROOT / "README.md").read_text(encoding="utf-8"))
            ),
            "docs/ARCHITECTURE.md": set(
                UNDERSCORE_AGENT.findall(
                    (ROOT / "docs" / "ARCHITECTURE.md").read_text(encoding="utf-8")
                )
            ),
            "docs/CATALOG.md": set(
                UNDERSCORE_AGENT.findall(
                    (ROOT / "docs" / "CATALOG.md").read_text(encoding="utf-8")
                )
            ),
            "INSTALL.md": {
                name.replace("-", "_")
                for name in INSTALL_AGENT.findall(
                    (ROOT / "INSTALL.md").read_text(encoding="utf-8")
                )
            },
        }

        for source, listed in sources.items():
            self.assertEqual(
                listed,
                on_disk,
                f"{source} does not enumerate the packaged agents that exist on disk",
            )


if __name__ == "__main__":
    unittest.main()
