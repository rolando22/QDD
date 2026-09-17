#!/usr/bin/env python3
"""Native import behavior using disposable memory roots, never personal stores."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import maintain_memory_seed
SCRIPTS = ROOT / 'capabilities/assurance/sky-seed-native-memory/scripts'
sys.path.insert(0, str(SCRIPTS))
import native_memory as native
import seed_memory


class NativeFileMemoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.seed = self.root / 'seed'
        shutil.copytree(ROOT / 'docs/memory', self.seed)
        self.destination = self.root / 'native'
        self.project = str(self.root / 'workspace')

    def plan(self, provider='claude'):
        return native.build_native_plan(self.seed, provider, self.destination, self.project)

    def apply(self, provider='claude'):
        plan = self.plan(provider)
        return native.apply_native(plan, plan['plan_id'])

    def codex_contract(self):
        contract = self.destination / 'extensions/ad_hoc/instructions.md'
        contract.parent.mkdir(parents=True)
        contract.write_text('# Ad-hoc notes\nThese ad-hoc notes must be consolidated.\nNever delete a note file.\n')

    def newer_seed(self):
        path = self.seed / 'qdd-sky.md'
        path.write_text(path.read_text().replace('Trace its exact key', 'Check its exact key'))
        manifest, sections = seed_memory.load_seed(self.seed)
        manifest['seed_version'] += 1
        maintain_memory_seed.write_checksums(self.seed, manifest, sections)

    def test_claude_first_install_native_index_and_reinstall(self):
        plan = self.plan()
        self.assertFalse(self.destination.exists())
        self.assertEqual(plan['counts']['ADD'], 18)
        result = native.apply_native(plan, plan['plan_id'])
        self.assertEqual(result['state'], 'ACTIVATED')
        self.assertEqual(result['recall'], 'NOT_TESTED')
        index = (self.destination / 'MEMORY.md').read_text()
        topics = [p for p in self.destination.glob('*.md') if p.name != 'MEMORY.md']
        self.assertEqual(len(topics), 18)
        for path in topics:
            self.assertIn(f']({path.name})', index)
            self.assertTrue(path.read_text().startswith('---\nname:'))
            metadata, payload = native.unpack(path.read_text())
            self.assertEqual(metadata['project'], self.project)
            self.assertIn('Imported QDD team learning', payload)
        before = {p: p.read_bytes() for p in self.destination.iterdir()}
        second = self.apply()
        self.assertEqual(second['state'], 'UNCHANGED')
        self.assertEqual(second['changed_paths'], [])
        self.assertEqual(before, {p: p.read_bytes() for p in self.destination.iterdir()})

    def test_personal_memory_and_index_survive_update(self):
        self.destination.mkdir()
        personal = self.destination / 'personal.md'
        personal.write_text('Personal experience\n')
        index = self.destination / 'MEMORY.md'
        index.write_text('# My memory\n- [Mine](personal.md)\n')
        self.apply()
        self.newer_seed()
        result = self.apply()
        self.assertEqual(result['counts']['UPDATE'], 1)
        self.assertEqual(result['counts']['UNCHANGED'], 17)
        self.assertEqual(personal.read_text(), 'Personal experience\n')
        self.assertTrue(index.read_text().startswith('# My memory\n- [Mine](personal.md)\n'))
        self.assertEqual(len(result['changed_paths']), 1)

    def test_existing_index_line_endings_are_preserved(self):
        self.destination.mkdir()
        index = self.destination / 'MEMORY.md'
        existing = b'# Personal\r\n- Keep this exact text\r\n'
        index.write_bytes(existing)
        self.apply()
        self.assertTrue(index.read_bytes().startswith(existing))
        self.assertEqual(self.apply()['state'], 'UNCHANGED')

    def test_body_and_frontmatter_edits_are_conflicts(self):
        self.apply()
        files = sorted(p for p in self.destination.glob('*.md') if p.name != 'MEMORY.md')
        files[0].write_text(files[0].read_text() + 'Personal correction\n')
        files[1].write_text(files[1].read_text().replace('type: feedback', 'type: project'))
        before = [p.read_bytes() for p in files[:2]]
        self.newer_seed()
        result = self.apply()
        self.assertEqual(result['state'], 'PARTIAL')
        self.assertEqual(result['counts']['CONFLICT'], 2)
        self.assertEqual(before, [p.read_bytes() for p in files[:2]])

    def test_stale_approval_changes_no_files(self):
        self.destination.mkdir()
        plan = self.plan()
        index = self.destination / 'MEMORY.md'
        index.write_text('New personal memory\n')
        with self.assertRaises(native.SeedError):
            native.apply_native(plan, plan['plan_id'])
        fresh = self.plan()
        with self.assertRaises(native.SeedError):
            native.apply_native(fresh, plan['plan_id'])
        self.assertEqual(list(self.destination.iterdir()), [index])

    def test_large_index_blocks_without_writes(self):
        self.destination.mkdir()
        index = self.destination / 'MEMORY.md'
        for value in ('personal\n' * 190, 'x' * 24999):
            with self.subTest(size=len(value)):
                index.write_text(value)
                result = self.apply()
                self.assertEqual(result['state'], 'BLOCKED')
                self.assertEqual(result['writes'], [])
                self.assertEqual(index.read_text(), value)
                self.assertEqual(list(self.destination.iterdir()), [index])

    def test_missing_index_links_are_repaired_without_rewriting_topics(self):
        self.apply()
        index = self.destination / 'MEMORY.md'
        index.write_text('Personal index\n')
        result = self.apply()
        self.assertEqual(result['counts']['UNCHANGED'], 18)
        self.assertEqual(result['changed_paths'], [str(index)])

    def test_other_project_is_preserved_in_shared_custom_root(self):
        self.apply()
        before = {p: p.read_bytes() for p in self.destination.glob('qdd-*.md')}
        self.project += '-other'
        result = self.apply()
        self.assertEqual(result['counts']['ADD'], 18)
        for path, content in before.items():
            self.assertEqual(path.read_bytes(), content)

    def test_partial_write_preserves_index_and_completes_independent_topics(self):
        original = native.write_verified
        def fail_one(path, content, expected):
            if 'feature-flag-boundary' in path.name:
                raise OSError('simulated write failure')
            return original(path, content, expected)
        with patch.object(native, 'write_verified', side_effect=fail_one):
            result = self.apply()
        self.assertEqual(result['state'], 'PARTIAL')
        self.assertEqual(len(result['changed_paths']), 17)
        self.assertFalse((self.destination / 'MEMORY.md').exists())
        self.assertEqual(self.apply()['state'], 'ACTIVATED')

    def test_concurrent_index_changes_are_preserved_without_publishing_stale_links(self):
        self.destination.mkdir()
        index = self.destination / 'MEMORY.md'
        index.write_text('Personal index\n')
        original = native.write_verified
        def edit_index_during_topics(path, content, expected):
            original(path, content, expected)
            index.write_text('Personal index\nNew personal learning\n')
        with patch.object(native, 'write_verified', side_effect=edit_index_during_topics):
            result = self.apply()
        self.assertEqual(result['state'], 'PARTIAL')
        self.assertEqual(index.read_text(), 'Personal index\nNew personal learning\n')
        self.assertEqual(len(result['changed_paths']), 18)
        self.assertEqual(result['readback_failures'][0]['path'], str(index))
        repaired = self.apply()
        self.assertEqual(repaired['changed_paths'], [str(index)])
        self.assertTrue(index.read_text().startswith('Personal index\nNew personal learning\n'))

    def test_index_growth_during_batch_does_not_exceed_native_limit(self):
        self.destination.mkdir()
        index = self.destination / 'MEMORY.md'
        index.write_text('Personal index\n')
        original = native.write_verified
        def grow_index(path, content, expected):
            original(path, content, expected)
            index.write_text('Personal learning\n' * 199)
        with patch.object(native, 'write_verified', side_effect=grow_index):
            result = self.apply()
        self.assertEqual(result['state'], 'PARTIAL')
        self.assertEqual(index.read_text(), 'Personal learning\n' * 199)
        self.assertEqual(self.plan()['state'], 'BLOCKED')

    def test_concurrent_pending_topic_edit_is_preserved_and_index_withheld(self):
        plan = self.plan()
        target = Path(plan['writes'][1]['path'])
        original = native.write_verified
        def edit_pending_topic(path, content, expected):
            original(path, content, expected)
            if str(path) == plan['writes'][0]['path']:
                target.write_text('Personal correction created during import\n')
        with patch.object(native, 'write_verified', side_effect=edit_pending_topic):
            result = native.apply_native(plan, plan['plan_id'])
        self.assertEqual(result['state'], 'PARTIAL')
        self.assertEqual(target.read_text(), 'Personal correction created during import\n')
        self.assertFalse((self.destination / 'MEMORY.md').exists())
        self.assertEqual(len(result['changed_paths']), 17)

    def test_concurrent_edit_of_existing_topic_is_preserved(self):
        self.apply()
        self.newer_seed()
        original = native.write_verified
        def edit_before_publish(path, content, expected):
            path.write_text(path.read_text() + 'Personal correction during update\n')
            original(path, content, expected)
        with patch.object(native, 'write_verified', side_effect=edit_before_publish):
            result = self.apply()
        self.assertEqual(result['state'], 'PARTIAL')
        self.assertEqual(result['changed_paths'], [])
        target = Path(result['readback_failures'][0]['path'])
        self.assertTrue(target.read_text().endswith('Personal correction during update\n'))

    def test_concurrent_create_after_last_check_is_not_replaced(self):
        self.destination.mkdir()
        path = self.destination / 'new-topic.md'
        original = native.os.link
        def concurrent_create(source, destination):
            destination.write_text('Created by another writer\n')
            original(source, destination)
        with patch.object(native.os, 'link', side_effect=concurrent_create):
            with self.assertRaises(FileExistsError):
                native.write_verified(path, 'QDD content\n', None)
        self.assertEqual(path.read_text(), 'Created by another writer\n')
        self.assertEqual(list(self.destination.iterdir()), [path])

    def test_symlink_topic_does_not_overwrite_personal_target(self):
        plan = self.plan()
        self.destination.mkdir()
        personal = self.root / 'personal.md'
        personal.write_text('untouched')
        Path(plan['writes'][0]['path']).symlink_to(personal)
        with self.assertRaises(native.SeedError):
            self.plan()
        self.assertEqual(personal.read_text(), 'untouched')

    def test_codex_requires_provider_contract(self):
        plan = self.plan('codex')
        self.assertEqual(plan['state'], 'NOT_ACTIVATED_UNSUPPORTED')
        self.assertEqual(plan['writes'], [])
        self.assertFalse(self.destination.exists())

    def test_codex_appends_one_native_note_preserving_generated_memory(self):
        self.codex_contract()
        generated = self.destination / 'MEMORY.md'
        generated.write_text('Provider generated; must stay intact\n')
        result = self.apply('codex')
        self.assertEqual(result['state'], 'SUBMITTED_PENDING_CONSOLIDATION')
        self.assertEqual(result['recall'], 'NOT_TESTED')
        self.assertEqual(len(result['changed_paths']), 1)
        first = Path(result['changed_paths'][0])
        old = first.read_bytes()
        self.assertEqual(first.read_text().count('## qdd-sky/'), 18)
        again = self.apply('codex')
        self.assertEqual(again['state'], 'UNCHANGED')
        self.assertEqual(again['consolidation'], 'PENDING')
        self.assertEqual(again['changed_paths'], [])
        self.newer_seed()
        result = self.apply('codex')
        self.assertEqual(result['state'], 'SUBMITTED_PENDING_CONSOLIDATION')
        self.assertNotEqual(result['changed_paths'][0], str(first))
        self.assertEqual(first.read_bytes(), old)
        self.assertEqual(generated.read_text(), 'Provider generated; must stay intact\n')

    def test_downgrade_and_modified_codex_note_are_preserved(self):
        self.codex_contract()
        self.apply('codex')
        self.newer_seed()
        latest = Path(self.apply('codex')['changed_paths'][0])
        self.seed = ROOT / 'docs/memory'
        result = self.apply('codex')
        self.assertEqual(result['state'], 'PARTIAL')
        self.assertEqual(result['changed_paths'], [])
        latest.write_text(latest.read_text() + 'Personal correction\n')
        self.assertEqual(self.apply('codex')['counts']['CONFLICT'], 18)

    def test_cli_requires_selection_and_exact_plan(self):
        base = [sys.executable, str(SCRIPTS / 'native_memory.py')]
        self.assertNotEqual(subprocess.run(base + ['plan'], capture_output=True).returncode, 0)
        args = ['--memory-dir', str(self.seed), '--provider', 'claude',
                '--project', self.project, '--destination', str(self.destination)]
        result = subprocess.run(base + ['plan'] + args, capture_output=True, text=True, check=True)
        plan = json.loads(result.stdout)
        rejected = subprocess.run(base + ['apply'] + args, capture_output=True, text=True)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertFalse(self.destination.exists())
        result = subprocess.run(base + ['apply'] + args + ['--approve-plan', plan['plan_id']],
                                capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout)['state'], 'ACTIVATED')

    def test_installation_choice_and_pending_state_are_public_contracts(self):
        installer = (ROOT / 'INSTALL.md').read_text()
        skill = (SCRIPTS.parent / 'SKILL.md').read_text()
        reference = (SCRIPTS.parent / 'references/native-file-adapters.md').read_text()
        for choice in ('Codex', 'Claude', 'Engram', 'none'):
            self.assertIn(choice, installer)
            self.assertIn(choice, skill)
        for required in ('MEMORY_DESTINATION', 'ask and wait for the choice',
                         'SUBMITTED_PENDING_CONSOLIDATION', 'prebuilt plugin'):
            self.assertIn(required, installer)
        self.assertIn('recall: NOT_TESTED', reference)
        self.assertIn('references/native-file-adapters.md', skill)


if __name__ == '__main__':
    unittest.main()
