from pathlib import Path
import unittest


PACKAGE = Path(__file__).parents[1]
PLAN_PACKAGE = PACKAGE.parent / "sky-plan-tests"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def assert_in_order(testcase: unittest.TestCase, text: str, values: list[str]) -> None:
    cursor = -1
    for value in values:
        position = text.find(value, cursor + 1)
        testcase.assertNotEqual(position, -1, f"Missing required value: {value}")
        testcase.assertGreater(position, cursor, f"Out-of-order value: {value}")
        cursor = position


class ExecutionContractTest(unittest.TestCase):
    def test_plan_template_keeps_current_skyskills_shape(self):
        template = read(PLAN_PACKAGE / "templates" / "test-plan.md")

        assert_in_order(
            self,
            template,
            [
                "# Test Plan - [Feature Name]",
                "## Environment Profile",
                "## Evidence Conventions",
                "## Test Data Setup",
                "## External Dependencies",
                "## Agent Capabilities",
                "## Case Summary",
                "## Group N - [Name]",
                "## Execution Checklist",
                "## Environment Variables",
            ],
        )
        self.assertNotIn("## Execution Setup", template)
        self.assertNotIn("## Cleanup and Regression Outputs", template)
        self.assertIn("| ID | Group | Case | Safety | Automation |", template)

    def test_qdd_lossless_adaptation_is_explicit_and_minimal(self):
        summary = read(PACKAGE / "templates" / "qa-summary.md")
        result_contract = read(PACKAGE / "references" / "result-contract.md")

        self.assertIn("| Execution status | Normalized QDD execution |", summary)
        self.assertIn("QDD PASS:", summary)
        self.assertNotIn("## Execution Artifacts", summary)
        self.assertIn("never collapse the\ntwo dimensions", result_contract)
        self.assertIn("current SkySkills `Execution status` column", result_contract)

    def test_summary_links_defect_regression_and_cleanup_outputs(self):
        summary = read(PACKAGE / "templates" / "qa-summary.md")

        self.assertIn("[BUG-TC-02](BUG-TC-02.md)", summary)
        self.assertIn("[regression-report.md](regression-report.md)", summary)
        self.assertIn("[rollback-report.md](rollback-report.md)", summary)

    def test_runner_requires_one_shared_setup_and_finalization(self):
        skill = read(PACKAGE / "SKILL.md")

        assert_in_order(
            self,
            skill,
            [
                "python3 scripts/resolve_test_plan.py",
                "## Shared Execution Setup, Mocks, and Fixtures",
                "Execute it exactly once",
                "## 3. Execute in Order",
                "For every demonstrated `FAIL`",
                "actionable handoff to\n`sky-fix-qa-findings`",
                "## Execution Finalization",
                "results/regression-report.md",
                "results/rollback-report.md",
                "## 5. Consolidated Execution Summary",
            ],
        )


if __name__ == "__main__":
    unittest.main()
