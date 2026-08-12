from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
CAPABILITIES_ROOT = ROOT.parents[1]
# Built by concatenation so this test file never contains the literals it forbids.
PERSONAL_PATH_PATTERN = re.compile(
    "/" + "Users/" + "|" + "/" + "home/" + "|" + "/opt/" + "homebrew"
)


class MobileImplementContractTests(unittest.TestCase):
    def test_frontmatter_name_matches_directory(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(f"name: {ROOT.name}", skill)

    def test_referenced_files_exist(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for relative in ("references/mobile-implementation-conventions.md",):
            self.assertIn(relative, skill)
            self.assertTrue((ROOT / relative).is_file(), relative)

    def test_dependencies_resolve_to_capability_packages(self) -> None:
        dependencies = [
            line.strip()
            for line in (ROOT / "dependencies.txt").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertEqual(
            dependencies,
            ["sky-consult-knowledge-source", "sky-run-local-validation"],
        )
        for dependency in dependencies:
            matches = list(CAPABILITIES_ROOT.glob(f"*/{dependency}/SKILL.md"))
            self.assertTrue(matches, f"unresolved dependency: {dependency}")

    def test_no_personal_paths_in_contract_files(self) -> None:
        for path in (
            ROOT / "SKILL.md",
            ROOT / "references" / "mobile-implementation-conventions.md",
        ):
            content = path.read_text(encoding="utf-8")
            self.assertIsNone(
                PERSONAL_PATH_PATTERN.search(content),
                f"personal path found in {path.name}",
            )

    def test_implicit_invocation_is_disabled(self) -> None:
        openai_yaml = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("allow_implicit_invocation: false", openai_yaml)

    def test_boundaries_route_to_owning_capabilities(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for owner in (
            "sky-run-local-validation",
            "sky-run-mobile-app",
            "sky-write-code-tests",
            "sky-consult-knowledge-source",
        ):
            self.assertIn(owner, skill)

    def test_conventions_are_evidence_gated(self) -> None:
        conventions = (
            ROOT / "references" / "mobile-implementation-conventions.md"
        ).read_text(encoding="utf-8")
        self.assertIn("Verify in the current repo", conventions)
        self.assertIn("knowledge snapshot", conventions)


if __name__ == "__main__":
    unittest.main()
