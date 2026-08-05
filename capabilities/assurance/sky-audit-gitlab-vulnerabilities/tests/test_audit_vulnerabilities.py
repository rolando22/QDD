from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).parents[1] / "scripts" / "audit_vulnerabilities.py"
SPEC = importlib.util.spec_from_file_location("audit_vulnerabilities", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class AuditVulnerabilitiesTests(unittest.TestCase):
    def test_cli_defaults_to_critical_sast_table_source(self) -> None:
        args = MODULE.build_parser().parse_args([])

        self.assertEqual(args.report_type, "sast")
        self.assertEqual(args.severity, "critical")

    def test_filters_actionable_findings_and_sorts_by_severity(self) -> None:
        findings = [
            {"id": 2, "severity": "medium", "state": "detected", "report_type": "sast"},
            {"id": 3, "severity": "critical", "state": "resolved", "report_type": "sast"},
            {"id": 1, "severity": "critical", "state": "confirmed", "report_type": "sast"},
        ]

        selected = MODULE.filter_findings(findings, "all", {"detected", "confirmed"})

        self.assertEqual([item["id"] for item in selected], [1, 2])
        self.assertEqual(MODULE.summarize(selected), {"critical": 1, "medium": 1})

    def test_glab_failure_is_not_written_as_json(self) -> None:
        failed = subprocess.CompletedProcess(
            ["glab"],
            returncode=1,
            stdout="",
            stderr="access denied",
        )
        with patch.object(MODULE.subprocess, "run", return_value=failed):
            with self.assertRaisesRegex(MODULE.AuditError, "access denied"):
                MODULE.run_glab(["api", "projects/1/vulnerabilities"])

    def test_normalized_output_is_json_serializable(self) -> None:
        result = MODULE.normalize_finding(
            {
                "id": 7,
                "severity": "high",
                "state": "detected",
                "report_type": "dependency_scanning",
                "finding": {
                    "location": {
                        "dependency": {
                            "package": {"name": "library"},
                            "version": "1.0.0",
                        }
                    }
                },
            }
        )

        self.assertEqual(json.loads(json.dumps(result))["location"]["package"], "library")

    def test_output_contract_declares_stable_json_metadata(self) -> None:
        contract = SCRIPT.parents[1] / "references" / "output-contract.md"
        text = contract.read_text(encoding="utf-8")

        for field in (
            '"report_timestamp"',
            '"scanner_coverage"',
            '"access_limitations"',
        ):
            self.assertIn(field, text)


if __name__ == "__main__":
    unittest.main()
