from __future__ import annotations

import unittest
from pathlib import Path


PACKAGE = Path(__file__).parents[1]


class JiraStepRelatedWorkContractTests(unittest.TestCase):
    def test_step_uses_idempotent_relates_links(self) -> None:
        skill = (PACKAGE / "SKILL.md").read_text(encoding="utf-8")
        contract = (PACKAGE / "references" / "jira-step-contract.md").read_text(
            encoding="utf-8"
        )
        package_text = f"{skill}\n{contract}"

        for marker in (
            "relatedTicketKeys",
            "getIssueLinkTypes",
            'type = "Relates"',
            'getJiraIssue(fields=["issuelinks", "status"])',
            "createIssueLink",
            "Read `issuelinks` again",
            "Skip\n   keys already linked through `Relates`",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, package_text)

    def test_scope_excludes_inherited_and_inferred_tickets(self) -> None:
        contract = (PACKAGE / "references" / "jira-step-contract.md").read_text(
            encoding="utf-8"
        )

        self.assertIn("tickets merely inherited\n  from an older tag", contract)
        self.assertIn("keys inferred only from unrelated ancestry", contract)
        self.assertIn("exclude the configured QA parent, the Step itself", contract)

    def test_exact_draft_and_report_expose_related_work_outside_description(self) -> None:
        contract = (PACKAGE / "references" / "jira-step-contract.md").read_text(
            encoding="utf-8"
        )

        self.assertIn("Related work (Relates): <VC-123, VC-456 | none>", contract)
        self.assertIn("Related work:\n- Requested:", contract)
        self.assertIn("- State: COMPLETE | PARTIAL | BLOCKED | NOT_REQUESTED", contract)
        self.assertIn(
            "Send only the `Historias:` list and the table as\nthe Jira description",
            contract,
        )
        self.assertIn("`relatedTicketKeys` is also the description scope", contract)

    def test_link_failure_never_changes_step_status_or_shape(self) -> None:
        contract = (PACKAGE / "references" / "jira-step-contract.md").read_text(
            encoding="utf-8"
        )

        self.assertIn("does not authorize deleting\nor recreating the Step", contract)
        self.assertIn("changing its status", contract)
        self.assertIn("Do not\n   substitute `Blocks`", contract)
        self.assertIn("description text, or\n   comments", contract)


if __name__ == "__main__":
    unittest.main()
