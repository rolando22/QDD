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
EXECUTION_VOCABULARY = "PASS | FAIL | BLOCKED | NOT_RUN"
VERDICT_VOCABULARY = "CLEAR | GAPS_FOUND | NOT_EVALUABLE"


class MobileRunContractTests(unittest.TestCase):
    def test_frontmatter_name_matches_directory(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(f"name: {ROOT.name}", skill)

    def test_referenced_files_exist(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for relative in (
            "references/mobile-run-recipes.md",
            "references/mobile-mcp-recipes.md",
            "agent/mobile-evidence-auditor/AGENT.md",
        ):
            self.assertIn(relative, skill)
            self.assertTrue((ROOT / relative).is_file(), relative)

    def test_dependencies_resolve_to_capability_packages(self) -> None:
        dependencies = [
            line.strip()
            for line in (ROOT / "dependencies.txt").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertEqual(dependencies, ["sky-consult-knowledge-source"])
        for dependency in dependencies:
            matches = list(CAPABILITIES_ROOT.glob(f"*/{dependency}/SKILL.md"))
            self.assertTrue(matches, f"unresolved dependency: {dependency}")

    def test_no_personal_paths_anywhere(self) -> None:
        for path in (
            ROOT / "SKILL.md",
            ROOT / "references" / "mobile-run-recipes.md",
            ROOT / "references" / "mobile-mcp-recipes.md",
            ROOT / "agent" / "mobile-evidence-auditor" / "AGENT.md",
        ):
            content = path.read_text(encoding="utf-8")
            self.assertIsNone(
                PERSONAL_PATH_PATTERN.search(content),
                f"personal path found in {path.name}",
            )

    def test_implicit_invocation_is_disabled(self) -> None:
        openai_yaml = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("allow_implicit_invocation: false", openai_yaml)

    def test_execution_vocabulary_is_identical_in_skill(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(EXECUTION_VOCABULARY, skill)

    def test_agent_contract_is_read_only_with_verdict_vocabulary(self) -> None:
        agent = (ROOT / "agent" / "mobile-evidence-auditor" / "AGENT.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("name: mobile_evidence_auditor", agent)
        self.assertIn("mode: read-only", agent)
        self.assertIn(VERDICT_VOCABULARY, agent)
        for section in (
            "Cobertura confirmada",
            "Contradicciones",
            "Brechas",
            "Inferencias sin respaldo",
        ):
            self.assertIn(section, agent)

    def test_sensitive_effects_are_classified_and_gated(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")

        self.assertIn("sensitive effect", skill)
        for effect in ("payment", "cancellation", "reservation", "fixture"):
            self.assertIn(effect, skill)
        self.assertIn("exact authorization", skill)
        # An unauthorized effect blocks only its own case, not the safe scenarios.
        self.assertIn("never block the whole run", skill)

    def test_boundaries_route_to_owning_capabilities(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for owner in ("sky-assess-qa-evidence", "sky-publish-qa-evidence"):
            self.assertIn(owner, skill)


if __name__ == "__main__":
    unittest.main()
