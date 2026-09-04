from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock


SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
PACKAGE = SCRIPTS.parent


def load_script(name: str):
    sys.path.insert(0, str(SCRIPTS))
    path = SCRIPTS / name
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class SabreTriageTest(unittest.TestCase):
    def test_match_entry_detects_invalid_security_token(self):
        triage = load_script('sabre_triage_agent.py')
        entry = {
            'id': 'invalid-token',
            'category': 'session-token',
            'signatures': ['InvalidSecurityToken'],
            'confidence': 0.7,
            'weight': 2,
        }
        result = triage.match_entry(entry, 'SOAP fault: InvalidSecurityToken')
        self.assertIsNotNone(result)
        self.assertEqual(result['category'], 'session-token')
        self.assertEqual(result['matched_signatures'], ['InvalidSecurityToken'])

    def test_repo_candidates_uses_service_and_text_matches(self):
        triage = load_script('sabre_triage_agent.py')
        repo_index = {
            'local_repos': [{'name': 'send-receipt-ms'}],
            'remote_repos': [{'path_with_namespace': 'sky_airline/sabre/session-manager'}],
        }
        candidates = triage.repo_candidates(
            repo_index,
            'Failure in send-receipt-ms and session-manager',
            'booking-management',
        )
        self.assertEqual(candidates[:3], ['booking-management', 'send-receipt-ms', 'session-manager'])

    def test_discovery_defaults_to_workspace_work_dir_and_never_persists_absolute_paths_or_token(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            repo = workspace / 'sample-sabre-service'
            source = repo / 'src'
            source.mkdir(parents=True)
            (repo / 'package.json').write_text('{}\n', encoding='utf-8')
            secret = 'binary-token-value-must-not-survive'
            (source / 'client.ts').write_text(
                f'<wsse:BinarySecurityToken>{secret}</wsse:BinarySecurityToken>\n',
                encoding='utf-8',
            )

            environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
            environment.pop('SABRE_SKILL_ROOT', None)
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / 'sabre_discovery.py'),
                    '--workspace',
                    str(workspace),
                ],
                check=False,
                capture_output=True,
                text=True,
                env=environment,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            work_dir = workspace / '.sky-ai' / 'work' / 'sky-triage-sabre'
            index_path = work_dir / 'repo-index.json'
            self.assertTrue(index_path.is_file())
            self.assertTrue((work_dir / 'discovery-tasks.md').is_file())
            index_text = index_path.read_text(encoding='utf-8')
            index = json.loads(index_text)
            self.assertEqual(index['workspace'], '.')
            self.assertEqual(index['local_repos'][0]['path'], 'sample-sabre-service')
            self.assertNotIn(str(workspace), index_text)
            self.assertNotIn(secret, index_text)
            self.assertIn('BinarySecurityToken: PRESENTE/REDACTED', index_text)
            self.assertFalse((PACKAGE / '.sky-ai').exists())

    def test_remote_discovery_uses_only_configured_encoded_group(self):
        discovery = load_script('sabre_discovery.py')
        requested: list[str] = []

        def fake_api(path: str, _timeout: int):
            requested.append(path)
            return [], None

        with mock.patch.object(discovery, 'run_glab_api', side_effect=fake_api):
            discovery.remote_project_search('team/subgroup', 1)
            discovery.remote_blob_search('team/subgroup', 1, 0)

        self.assertTrue(requested)
        self.assertTrue(all(path.startswith('groups/team%2Fsubgroup/') for path in requested))
        self.assertTrue(all('sky_airline' not in path for path in requested))

    def test_remote_discovery_blocks_without_explicit_or_runtime_group(self):
        with tempfile.TemporaryDirectory() as tmp:
            environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
            environment.pop('SKY_GITLAB_GROUP_PATH', None)
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / 'sabre_discovery.py'),
                    '--workspace',
                    tmp,
                    '--remote',
                ],
                check=False,
                capture_output=True,
                text=True,
                env=environment,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn('--remote requires --gitlab-group', result.stderr)

    def test_catalog_accepts_explicit_repo_index_and_catalog_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            inputs = workspace / 'inputs'
            outputs = workspace / 'outputs'
            inputs.mkdir()
            index_path = inputs / 'custom-index.json'
            catalog_path = outputs / 'custom-catalog.json'
            index_path.write_text(
                json.dumps(
                    {
                        'generated_at': '2026-07-31T00:00:00+00:00',
                        'local_repos': [
                            {
                                'name': 'session-client',
                                'role': 'session-client',
                                'score': 10,
                                'category_counts': {'session-client': 2},
                                'pattern_counts': {'sabre-session-manager-client': 2},
                            }
                        ],
                        'remote_repos': [],
                    }
                ),
                encoding='utf-8',
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / 'sabre_catalog_builder.py'),
                    '--workspace',
                    str(workspace),
                    '--repo-index',
                    str(index_path),
                    '--catalog',
                    str(catalog_path),
                ],
                check=False,
                capture_output=True,
                text=True,
                env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'},
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            catalog = json.loads(catalog_path.read_text(encoding='utf-8'))
            ids = {entry['id'] for entry in catalog['entries']}
            self.assertIn('generated-session-client-usage', ids)
            self.assertFalse((workspace / '.sky-ai').exists())

    def test_triage_accepts_explicit_catalog_and_repo_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            catalog = workspace / 'catalog.json'
            repo_index = workspace / 'repo-index.json'
            catalog.write_text(
                json.dumps(
                    {
                        'entries': [
                            {
                                'id': 'custom-signal',
                                'status': 'confirmed',
                                'category': 'custom-category',
                                'signatures': ['CUSTOM-SABRE-SIGNAL'],
                                'confidence': 0.9,
                                'weight': 9,
                            }
                        ]
                    }
                ),
                encoding='utf-8',
            )
            repo_index.write_text(
                json.dumps({'generated_at': 'now', 'local_repos': [], 'remote_repos': []}),
                encoding='utf-8',
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / 'sabre_triage_agent.py'),
                    '--workspace',
                    str(workspace),
                    '--repo-index',
                    str(repo_index),
                    '--catalog',
                    str(catalog),
                    '--log-text',
                    'CUSTOM-SABRE-SIGNAL',
                    '--service',
                    'runtime-deployment',
                    '--trace-id',
                    'trace-123',
                    '--json',
                ],
                check=False,
                capture_output=True,
                text=True,
                env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'},
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(payload['category'], 'custom-category')
            owners = {item['name'] for item in payload['recommended_capabilities']}
            self.assertEqual(
                owners,
                {'sky-query-dynatrace', 'sky-inspect-k8s-workload'},
            )
            self.assertNotIn('dql', payload)
            self.assertNotIn('kubectl', payload)

    def test_triage_blocks_when_explicit_catalog_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / 'sabre_triage_agent.py'),
                    '--workspace',
                    tmp,
                    '--catalog',
                    str(Path(tmp) / 'missing.json'),
                    '--log-text',
                    'InvalidSecurityToken',
                ],
                check=False,
                capture_output=True,
                text=True,
                env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'},
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn('explicit catalog is not a file', result.stderr)

    def test_binary_security_token_value_is_never_extracted_or_rendered(self):
        triage = load_script('sabre_triage_agent.py')
        secret = 'actual-secret-token-value'
        text = (
            f'<wsse:BinarySecurityToken>{secret}</wsse:BinarySecurityToken> '
            f'{{"message":"Invalid or Expired binary security token: {secret}"}}'
        )
        report = triage.provider_report(text, 'booking-management')
        rendered = '\n'.join(triage.render_provider_report(report))
        serialized = json.dumps(report)

        self.assertEqual(report['binary_security_token'], 'PRESENTE/REDACTED')
        self.assertNotIn(secret, serialized)
        self.assertNotIn(secret, rendered)
        self.assertIn('BinarySecurityToken: PRESENTE/REDACTED', rendered)

    def test_runtime_reads_are_handed_to_their_owner_capabilities(self):
        triage = load_script('sabre_triage_agent.py')
        recommendations = triage.recommended_capabilities(
            SimpleNamespace(service='booking-management', trace_id='trace-123')
        )
        serialized = json.dumps(recommendations)

        self.assertIn('sky-query-dynatrace', serialized)
        self.assertIn('sky-inspect-k8s-workload', serialized)
        self.assertIn('trace-123', serialized)
        self.assertNotIn('fetch logs', serialized)
        self.assertNotIn('kubectl ', serialized)

    def test_packaged_resources_cannot_be_redirected_by_sabre_skill_root(self):
        for script in ('sabre_discovery.py', 'sabre_catalog_builder.py', 'sabre_triage_agent.py'):
            self.assertNotIn('SABRE_SKILL_ROOT', (SCRIPTS / script).read_text(encoding='utf-8'))

    def test_exact_output_contract_keeps_sections_and_redacted_token_status(self):
        contract = (PACKAGE / 'references' / 'output-contract.md').read_text(encoding='utf-8')
        markers = [
            'Hypothesis:',
            'Confidence:',
            'Evidence:',
            'Evidence map:',
            'Likely bucket:',
            'Next cuts:',
            'Recommended next skill:',
            'Provider/CERT report:',
            'BinarySecurityToken: PRESENTE/REDACTED | NO DETECTADO',
        ]
        positions = [contract.index(marker) for marker in markers]

        self.assertEqual(positions, sorted(positions))
        self.assertIn('does not alter source evidence', contract)
        self.assertIn('explicit user authority', contract)


if __name__ == '__main__':
    unittest.main()
