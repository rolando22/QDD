from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/check_review_loop.py'
spec = importlib.util.spec_from_file_location('review_loop', SCRIPT)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class ReviewLoopTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.repo = self.root / 'api'
        self.repo.mkdir()
        self.git('init', '-b', 'main')
        self.git('config', 'user.name', 'Review contract fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'commit.gpgsign', 'false')
        (self.repo / 'price.txt').write_text('original source\n')
        self.git('add', 'price.txt')
        self.git('commit', '-m', 'base')
        self.git('checkout', '-b', 'feature/test')
        (self.repo / 'price.txt').write_text('corrected source\n')
        self.candidate = guard.candidates({'api': self.repo}, 'main')
        self.record = {
            'schema_version': 1,
            'implementer_id': 'implementation-instance',
            'reviewer_id': 'independent-review-instance',
            'reviewed_candidate': self.candidate,
            'review_verdict': 'APPROVED',
            'review_report': self.proof('review.md', 'Independent review disposition'),
            'contract_changed': False, 'contract_origins': [],
            'findings': [], 'reviewed_finding_ids': [],
            'validation': {'candidate': self.candidate, 'status': 'PASSED',
                           'report': self.proof('validation.json', 'Selected checks passed')},
        }

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.repo), *args], stderr=subprocess.DEVNULL)

    def proof(self, name, content):
        data = content.encode()
        (self.root / name).write_bytes(data)
        return {'path': name, 'sha256': hashlib.sha256(data).hexdigest()}

    def verdict(self, record=None, repositories=None):
        current = guard.candidates(repositories or {'api': self.repo}, 'main')
        return guard.check(record or self.record, current, self.root)

    def fixed_finding(self):
        finding = {'id': 'BUG-01', 'blocking': True, 'status': 'FIXED'}
        for key, status in [('before', 'FAIL'), ('after', 'PASS'), ('regression', 'PASS')]:
            finding[key] = {**self.proof(key + '.txt', key + ' actual evidence'), 'status': status}
        self.record['findings'] = [finding]
        self.record['reviewed_finding_ids'] = ['BUG-01']
        return finding

    def test_clean_candidate_with_independent_review_and_validation_passes(self):
        self.assertEqual(self.verdict()['status'], 'REVIEW_LOOP_ACCOUNTED')

    def test_self_review_or_missing_review_blocks(self):
        for reviewer in ['implementation-instance', ' implementation-instance ', '', None]:
            with self.subTest(reviewer=reviewer):
                record = deepcopy(self.record)
                record['reviewer_id'] = reviewer
                self.assertEqual(self.verdict(record)['status'], 'BLOCKED')

    def test_open_blocking_finding_blocks_even_with_green_validation(self):
        self.record['findings'] = [{'id': 'BUG-01', 'blocking': True, 'status': 'OPEN'}]
        self.assertEqual(self.verdict()['status'], 'BLOCKED')

    def test_fixed_finding_requires_reproduction_retest_regression_and_disposition(self):
        self.fixed_finding()
        self.assertEqual(self.verdict()['status'], 'REVIEW_LOOP_ACCOUNTED')
        for key in ['before', 'after', 'regression']:
            with self.subTest(missing=key):
                record = deepcopy(self.record)
                del record['findings'][0][key]
                self.assertEqual(self.verdict(record)['status'], 'BLOCKED')
        self.record['reviewed_finding_ids'] = []
        self.assertEqual(self.verdict()['status'], 'BLOCKED')

    def test_code_change_invalidates_both_review_and_validation(self):
        (self.repo / 'price.txt').write_text('another correction\n')
        errors = self.verdict()['errors']
        self.assertTrue(any('Review does not cover' in error for error in errors))
        self.assertTrue(any('Final validation' in error for error in errors))

    def test_base_change_requires_new_review_even_when_patch_content_is_same(self):
        self.git('update-ref', 'refs/heads/other-base', 'HEAD')
        self.git('add', 'price.txt')
        self.git('commit', '-m', 'candidate')
        self.git('update-ref', 'refs/heads/main', 'HEAD')
        self.assertEqual(self.verdict()['status'], 'BLOCKED')

    def test_ordinary_commit_with_identical_content_does_not_repeat_review(self):
        self.git('add', 'price.txt')
        self.git('commit', '-m', 'candidate')
        self.assertEqual(self.verdict()['status'], 'REVIEW_LOOP_ACCOUNTED')

    def assert_staging_and_commit_preserve_evidence(self, *paths):
        candidate = guard.candidates({'api': self.repo}, 'main')
        self.assertNotEqual(candidate, self.candidate)
        self.record['reviewed_candidate'] = candidate
        self.record['validation']['candidate'] = candidate
        self.assertEqual(self.verdict()['status'], 'REVIEW_LOOP_ACCOUNTED')
        self.git('add', *paths)
        self.assertEqual(self.verdict()['status'], 'REVIEW_LOOP_ACCOUNTED')
        self.git('commit', '-m', 'reviewed candidate')
        self.assertEqual(self.verdict()['status'], 'REVIEW_LOOP_ACCOUNTED')

    def test_reviewed_rename_preserves_evidence_through_staging_and_commit(self):
        (self.repo / 'price.txt').rename(self.repo / 'renamed-price.txt')
        self.assert_staging_and_commit_preserve_evidence('price.txt', 'renamed-price.txt')

    def test_reviewed_deletion_preserves_evidence_through_staging_and_commit(self):
        (self.repo / 'price.txt').unlink()
        self.assert_staging_and_commit_preserve_evidence('price.txt')

    def test_omitted_participating_repository_blocks(self):
        self.assertEqual(self.verdict(repositories={'api': self.repo, 'web': self.repo})['status'], 'BLOCKED')

    def test_artifact_tampering_and_failed_validation_block(self):
        (self.root / 'review.md').write_text('Rewritten review')
        self.assertEqual(self.verdict()['status'], 'BLOCKED')
        self.record['review_report'] = self.proof('review.md', 'Current report')
        self.record['validation']['status'] = 'FAILED'
        self.assertEqual(self.verdict()['status'], 'BLOCKED')

    def test_dismissal_requires_evidence_and_independent_disposition(self):
        self.record['findings'] = [{'id': 'BUG-01', 'blocking': True, 'status': 'DISMISSED'}]
        self.record['reviewed_finding_ids'] = ['BUG-01']
        self.assertEqual(self.verdict()['status'], 'BLOCKED')
        self.record['findings'][0]['rationale'] = self.proof('rationale.md', 'Source contradicts finding')
        self.assertEqual(self.verdict()['status'], 'REVIEW_LOOP_ACCOUNTED')

    def test_changed_contract_requires_explicit_source_semantics_and_consumer(self):
        self.record['contract_changed'] = True
        self.assertEqual(self.verdict()['status'], 'BLOCKED')
        self.record['contract_origins'] = [{
            'value': 'originalPrice', 'producer': 'booking-search',
            'meaning': 'Unit original total including taxes in quote currency',
            'source': self.proof('producer.txt', 'Pinned producer mapping'),
            'consumer': self.proof('consumer.txt', 'Pinned consumer mapping'),
        }]
        self.assertEqual(self.verdict()['status'], 'REVIEW_LOOP_ACCOUNTED')
        del self.record['contract_origins'][0]['meaning']
        self.assertEqual(self.verdict()['status'], 'BLOCKED')

    def test_cli_missing_record_is_not_readiness(self):
        result = subprocess.run(['python3', str(SCRIPT), 'check', '--repo', 'api=' + str(self.repo),
                                 '--base-ref', 'main'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('requires --record', result.stderr)

    def test_cli_snapshot_and_record_check(self):
        record = self.root / 'record.json'
        record.write_text(json.dumps(self.record))
        args = ['python3', str(SCRIPT), '--repo', 'api=' + str(self.repo), '--base-ref', 'main']
        snapshot = subprocess.run(args + ['snapshot'], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(snapshot.stdout), self.candidate)
        checked = subprocess.run(args + ['check', '--record', str(record)], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(checked.stdout)['status'], 'REVIEW_LOOP_ACCOUNTED')

    def test_cli_snapshot_and_check_use_each_repository_target(self):
        web = self.root / 'web'
        subprocess.run(['git', 'clone', '--quiet', '--branch', 'main', str(self.repo), str(web)],
                       capture_output=True, text=True, check=True)
        subprocess.run(['git', '-C', str(web), 'branch', '-m', 'main', 'master'],
                       capture_output=True, text=True, check=True)
        args = ['python3', str(SCRIPT), '--repo', 'api=' + str(self.repo),
                '--repo', 'web=' + str(web), '--base-ref', 'main', '--repo-base', 'web=master']
        snapshot = subprocess.run(args + ['snapshot'], capture_output=True, text=True, check=True)
        candidate = json.loads(snapshot.stdout)
        self.assertEqual(candidate[0], self.candidate[0])
        self.assertEqual(candidate[1]['repository'], 'web')
        target = subprocess.check_output(['git', '-C', str(web), 'rev-parse', 'master']).decode().strip()
        self.assertEqual(candidate[1]['base_sha'], target)
        record = deepcopy(self.record)
        record['reviewed_candidate'] = candidate
        record['validation']['candidate'] = candidate
        path = self.root / 'record.json'
        path.write_text(json.dumps(record))
        checked = subprocess.run(args + ['check', '--record', str(path)],
                                 capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(checked.stdout)['status'], 'REVIEW_LOOP_ACCOUNTED')


if __name__ == '__main__':
    unittest.main()
