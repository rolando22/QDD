from __future__ import annotations

import importlib.util
import io
import os
import unittest
import urllib.error
from pathlib import Path
from unittest import mock


SCRIPT = Path(__file__).parents[1] / "scripts" / "jira-version-related-work.py"
SPEC = importlib.util.spec_from_file_location("jira_related_work", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class RelatedWorkHelperTests(unittest.TestCase):
    def test_build_base_url_uses_exactly_one_destination(self) -> None:
        self.assertEqual(
            MODULE.build_base_url(None, "cloud-123"),
            "https://api.atlassian.com/ex/jira/cloud-123",
        )
        with self.assertRaisesRegex(SystemExit, "Ambiguous Jira destination"):
            MODULE.build_base_url("https://jira.example.invalid", "cloud-123")

    def test_build_base_url_requires_explicit_destination(self) -> None:
        with self.assertRaisesRegex(SystemExit, "Missing Jira destination"):
            MODULE.build_base_url(None, None)

    def test_build_base_url_rejects_non_https_site(self) -> None:
        with self.assertRaisesRegex(SystemExit, "must use HTTPS"):
            MODULE.build_base_url("http://jira.example.invalid", None)

    def test_explicit_destination_is_not_overridden_by_environment(self) -> None:
        with mock.patch.dict(
            os.environ,
            {
                "ATLASSIAN_SITE": "https://environment.example.invalid",
                "ATLASSIAN_CLOUD_ID": "environment-cloud",
            },
            clear=True,
        ):
            self.assertEqual(
                MODULE.resolve_destination("https://explicit.example.invalid", None),
                ("https://explicit.example.invalid", None),
            )
            with self.assertRaisesRegex(SystemExit, "both configured"):
                MODULE.resolve_destination(None, None)

    def test_auth_mode_selects_one_exact_credential_set(self) -> None:
        with mock.patch.dict(
            os.environ,
            {
                "ATLASSIAN_EMAIL": "user@example.invalid",
                "ATLASSIAN_API_TOKEN": "basic-token",
                "ATLASSIAN_OAUTH_ACCESS_TOKEN": "oauth-token",
                "JIRA_EMAIL": "ignored@example.invalid",
                "JIRA_API_TOKEN": "ignored-token",
            },
            clear=True,
        ):
            self.assertEqual(
                MODULE.load_credentials("basic"),
                ("user@example.invalid", "basic-token", "basic"),
            )
            self.assertEqual(
                MODULE.load_credentials("bearer"),
                (None, "oauth-token", "bearer"),
            )

        with mock.patch.dict(
            os.environ,
            {"JIRA_EMAIL": "alias@example.invalid", "JIRA_API_TOKEN": "alias-token"},
            clear=True,
        ):
            with self.assertRaisesRegex(SystemExit, "ATLASSIAN_EMAIL"):
                MODULE.load_credentials("basic")
            with self.assertRaisesRegex(SystemExit, "Missing authentication mode"):
                MODULE.load_credentials(None)

    def test_payload_requires_every_public_field(self) -> None:
        with self.assertRaises(ValueError):
            MODULE.build_payload("Implementación", "", "https://example.invalid/doc")

    def test_duplicate_detection_matches_url_or_title_case_insensitively(self) -> None:
        existing = [
            {
                "category": "Support",
                "title": "Release Summary",
                "url": "https://example.invalid/release",
            }
        ]
        self.assertTrue(
            MODULE.related_work_exists(
                existing,
                {
                    "category": "Support",
                    "title": "another title",
                    "url": "HTTPS://EXAMPLE.INVALID/RELEASE",
                },
            )
        )
        self.assertTrue(
            MODULE.related_work_exists(
                existing,
                {
                    "category": "Support",
                    "title": "release summary",
                    "url": "https://example.invalid/other",
                },
            )
        )

    def test_http_error_response_body_is_redacted(self) -> None:
        client = MODULE.JiraClient(
            "https://jira.example.invalid",
            "user@example.invalid",
            "api-token",
            "basic",
        )
        leaked = b"customer@example.invalid token=secret-value"
        error = urllib.error.HTTPError(
            "https://jira.example.invalid/rest/api/3/version/1/relatedwork",
            403,
            "Forbidden",
            {},
            io.BytesIO(leaked),
        )

        with mock.patch.object(MODULE.urllib.request, "urlopen", side_effect=error):
            with self.assertRaises(SystemExit) as caught:
                client.list_related_work("1")

        message = str(caught.exception)
        self.assertIn("Response body redacted", message)
        self.assertNotIn("customer@example.invalid", message)
        self.assertNotIn("secret-value", message)


if __name__ == "__main__":
    unittest.main()
