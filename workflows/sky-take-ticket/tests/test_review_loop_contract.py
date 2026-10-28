from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[3]


class ReviewLoopContractTests(unittest.TestCase):
    def test_delivery_and_correction_require_complete_independent_loop(self):
        for path in ['workflows/sky-take-ticket/SKILL.md', 'workflows/sky-fix-qa-findings/SKILL.md']:
            text = (ROOT / path).read_text()
            with self.subTest(path=path):
                for required in ['review-loop.md', 'independent', 'REVIEW_LOOP_ACCOUNTED']:
                    self.assertIn(required, text)
                source = '../../capabilities/delivery/sky-review-code-change/references/review-loop.md'
                flat = '../sky-review-code-change/references/review-loop.md'
                self.assertIn('`' + source + '`', text)
                self.assertIn('`' + flat + '`', text)
                self.assertTrue(((ROOT / path).parent / source).is_file())

    def test_delivery_format_retains_review_loop_evidence(self):
        text = (ROOT / 'workflows/sky-take-ticket/references/delivery-output-contract.md').read_text()
        for required in ['Revisión independiente:', 'Ciclo de corrección:', 'Comprobante de revisión:']:
            self.assertIn(required, text)

    def test_low_budget_mode_preserves_the_independent_correction_gate(self):
        text = (ROOT / 'docs/standards/budget-mode.md').read_text()
        self.assertIn('independent ticket-delivery review', text)
        self.assertIn('failed case,', text)
        self.assertIn('independent re-review are required', text)

    def test_review_protocol_does_not_make_self_review_independent(self):
        package = ROOT / 'capabilities/delivery/sky-review-code-change'
        skill = (package / 'SKILL.md').read_text()
        self.assertIn('read and apply [references/review-loop.md](references/review-loop.md)',
                      ' '.join(skill.split()))
        text = (package / 'references/review-loop.md').read_text().lower()
        self.assertIn('did not author', text)
        self.assertIn('the implementer cannot satisfy this gate', text)

    def test_required_reference_distinguishes_producers_and_evidence_limits(self):
        text = (ROOT / 'capabilities/delivery/sky-review-code-change/references/review-loop.md').read_text()
        for required in ['same field name', 'all in-scope origins', 'before', 'after', 'regression',
                         'target-base SHA', 'does not authenticate', 'QA PASS', 'higher-priority']:
            self.assertIn(required, text)


if __name__ == '__main__':
    unittest.main()
