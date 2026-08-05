import importlib.util
import sys
import unittest
from pathlib import Path


SCRIPT_PATH = Path(__file__).resolve().parents[1] / 'scripts' / 'release-unit-audit.py'


def load_module():
    sys.path.insert(0, str(SCRIPT_PATH.parent))
    spec = importlib.util.spec_from_file_location('release_unit_audit', SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class ReleaseUnitAuditTest(unittest.TestCase):
    def test_normalize_release_unit_removes_ru_prefix_case_insensitively(self):
        module = load_module()

        self.assertEqual(module.normalize_release_unit('RU-vc-772-rpp-v1'), 'VC-772-RPP-V1')
        self.assertEqual(module.normalize_release_unit('ru-vc-772-rpp-v1'), 'VC-772-RPP-V1')

    def test_filter_commits_matches_jira_release_id(self):
        module = load_module()
        commits = [
            {
                'trailers': {
                    'Jira-Release': '[VENTAS] Reservas pendientes de pago',
                    'Jira-Release-Id': '20548',
                },
            },
            {'trailers': {'Jira-Release': 'Other Release', 'Jira-Release-Id': '99999'}},
        ]

        selected = module.filter_commits(commits, None, '20548', None)

        self.assertEqual(len(selected), 1)
        self.assertEqual(
            selected[0]['trailers']['Jira-Release'],
            '[VENTAS] Reservas pendientes de pago',
        )

    def test_output_manifest_preserves_manual_base_tag_metadata(self):
        module = load_module()
        selected = [
            {
                'short': 'abc12345',
                'trailers': {
                    'Config-Change': 'false',
                    'RabbitMQ-Change': 'true',
                    'DB-Change': 'false',
                },
            }
        ]

        manifest = module.output_manifest(
            Path('/tmp/example-repo'),
            'v1.0.0..HEAD',
            '[VENTAS] Reservas pendientes de pago',
            '20548',
            'https://skyagile.atlassian.net/projects/VC/versions/20548/tab/release-report-all-issues',
            selected,
            'v1.2.3',
            'v1.0.1-stage',
            'stage-candidate',
            'expected-before-this-release',
        )

        self.assertIn('tagVersion: v1.2.3', manifest)
        self.assertIn('id: "20548"', manifest)
        self.assertIn('name: "[VENTAS] Reservas pendientes de pago"', manifest)
        self.assertIn('releasesPageUrl: "https://skyagile.atlassian.net/projects/VC?', manifest)
        self.assertIn('baseTag: v1.0.1-stage', manifest)
        self.assertIn('baseTagSource: stage-candidate', manifest)
        self.assertIn('baseTagStatus: expected-before-this-release', manifest)
        self.assertIn('rabbitmq: true', manifest)


if __name__ == '__main__':
    unittest.main()
