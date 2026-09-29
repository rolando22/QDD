from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8")


class BudgetModeContractTests(unittest.TestCase):
    def test_every_complete_workflow_can_load_the_standard_in_source_and_install(self) -> None:
        workflows = (
            "sky-take-ticket",
            "sky-investigate-issue",
            "sky-verify-change",
            "sky-fix-qa-findings",
            "sky-prepare-release",
        )
        for workflow in workflows:
            skill = read(f"workflows/{workflow}/SKILL.md")
            with self.subTest(workflow=workflow):
                self.assertIn("If `low`, load", skill)
                self.assertIn("../../docs/standards/budget-mode.md", skill)
                self.assertIn("../_qdd-docs/standards/budget-mode.md", skill)

    def test_mode_selection_and_required_mr_gates_are_explicit(self) -> None:
        standard = " ".join(read("docs/standards/budget-mode.md").split())
        preferences = read("templates/preferences.md")
        delivery = read("workflows/sky-take-ticket/SKILL.md")

        self.assertIn("budget_mode: standard", preferences)
        self.assertIn("per-request choice overrides", standard)
        self.assertIn("do not rewrite preferences", standard)
        for required in (
            "exact output templates",
            "authority gates",
            "immediate-consumer compatibility",
            "one coherent diff review",
            "one consolidated required validation",
            "commit, push, read back the source, and create the",
        ):
            with self.subTest(required=required):
                self.assertIn(required, standard)
        self.assertIn("does not change `MR_READY` gates", delivery)

    def test_optional_tsts_check_does_not_block_unrelated_delivery(self) -> None:
        standard = read("docs/standards/budget-mode.md")
        delivery = read("workflows/sky-take-ticket/SKILL.md")

        self.assertIn("Skip advisory TSTS diff/configuration review", standard)
        self.assertIn("non-blocking", standard)
        self.assertIn("Explicit TSTS acceptance retains its required checks", standard)
        self.assertIn("Do not run an advisory TSTS comparison", delivery)


if __name__ == "__main__":
    unittest.main()
