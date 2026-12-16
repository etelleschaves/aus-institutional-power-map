"""Focused regression and adversarial checks; no production files are changed."""
import copy
import unittest
from unittest.mock import patch

import validate_review as gate


class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = {arg: gate.read(gate.HERE / name) for arg, name in zip(
            ('scope', 'baseline', 'sa', 'nt', 'recommendations'), gate.INPUT_FILES)}

    def data(self):
        return copy.deepcopy(self.inputs)

    def rejected(self, values, fragment):
        result = gate.validate(**values, check_files=False)
        self.assertFalse(result['ok'], result)
        self.assertTrue(any(fragment in error for error in result['errors']), result)

    def test_semantic_baseline(self):
        self.assertTrue(gate.validate(**self.data(), check_files=False)['ok'])

    def test_full_release(self):
        result = gate.validate()
        self.assertTrue(result['ok'], result)
        self.assertEqual(result['counts']['preservation'], {'receipts': 26, 'package_files': 373, 'canonical_files': 5})

    def test_changed_receipt_bytes(self):
        real_sha = gate.sha
        target = gate.PRIOR / 'verification.json'
        with patch.object(gate, 'sha', side_effect=lambda p: '0' * 64 if gate.Path(p) == target else real_sha(p)):
            result = gate.validate()
        self.assertFalse(result['ok'])
        self.assertTrue(any('preservation:receipt-hash:' in e for e in result['errors']))

    def test_missing_render_file(self):
        real_sha = gate.sha
        target = gate.HERE / self.inputs['sa']['visual_receipts'][0]['render_path']
        def fake_sha(path):
            if gate.Path(path) == target:
                raise FileNotFoundError('missing inspection render')
            return real_sha(path)
        with patch.object(gate, 'sha', side_effect=fake_sha):
            result = gate.validate()
        self.assertFalse(result['ok'])
        self.assertTrue(any('FileNotFoundError' in e for e in result['errors']))

    def test_changed_archived_pdf(self):
        real_sha = gate.sha
        target = gate.HERE / self.inputs['sa']['sources'][0]['archived_path']
        with patch.object(gate, 'sha', side_effect=lambda p: '0' * 64 if gate.Path(p) == target else real_sha(p)):
            result = gate.validate()
        self.assertFalse(result['ok'])
        self.assertTrue(any(':binary-hash:' in e for e in result['errors']))

    def test_changed_supplied_original(self):
        real_sha = gate.sha
        target = gate.Path(self.inputs['nt']['sources'][0]['original_path'])
        with patch.object(gate, 'sha', side_effect=lambda p: '0' * 64 if gate.Path(p) == target else real_sha(p)):
            result = gate.validate()
        self.assertFalse(result['ok'])
        self.assertTrue(any(':binary-hash:' in e for e in result['errors']))

    def test_changed_normalized_input_seal(self):
        values = self.data()
        values['sa']['candidates'][0]['rationale'] += ' Changed.'
        result = gate.validate(**values)
        self.assertFalse(result['ok'])
        self.assertIn('input:object-seal:research-sa.json', result['errors'])

    def test_missing_render_receipt(self):
        values = self.data()
        values['nt']['sources'][2]['visual_inspection']['receipts'].pop()
        self.rejected(values, 'receipt-pages')

    def test_duplicate_proposal(self):
        values = self.data()
        values['recommendations']['candidate_proposals'].append(copy.deepcopy(values['recommendations']['candidate_proposals'][0]))
        self.rejected(values, 'exact-candidate-aggregation')

    def test_seventh_institution_candidate(self):
        values = self.data()
        item = copy.deepcopy(values['recommendations']['candidate_proposals'][-1])
        item.update(candidate_id='nt-dtf-07', description='Invented seventh candidate')
        values['recommendations']['candidate_proposals'].append(item)
        self.rejected(values, 'candidate-cap')

    def test_duplicate_description_different_id(self):
        values = self.data()
        values['recommendations']['candidate_proposals'][1]['description'] = values['recommendations']['candidate_proposals'][0]['description']
        self.rejected(values, 'no-double-counted-description')

    def test_cmc_date_inferred(self):
        values = self.data()
        values['nt']['sources'][0]['document_date_observations'][0]['value'] = '2026-10-09'
        self.rejected(values, 'scoped-chart-date')

    def test_cmc_candidate_currentness(self):
        values = self.data()
        values['nt']['candidates'][0]['current_status'] = 'current'
        self.rejected(values, 'not-assessed')

    def test_candidate_identity_decided(self):
        values = self.data()
        values['nt']['candidates'][0]['identity_outcome'] = 'same_office'
        self.rejected(values, 'must-remain-null')

    def test_extra_historical_candidate(self):
        values = self.data()
        values['nt']['candidates'][-1]['source_refs'][0]['source_id'] = 'nt-local-dtf-2022'
        self.rejected(values, 'role-evidence')

    def test_no_roles_inferred_from_units(self):
        values = self.data()
        values['nt']['candidates'][0]['exact_title'] = 'Office of the Official Secretary'
        self.rejected(values, 'explicit-non-head-role')

    def test_no_head_duplicate(self):
        values = self.data()
        values['nt']['candidates'][0]['exact_title'] = 'Chief Executive Officer'
        self.rejected(values, 'explicit-non-head-role')

    def test_cross_institution_candidate_reference(self):
        values = self.data()
        values['recommendations']['decisions'][6]['candidate_refs'][0] = 'nt-cmc-01'
        self.rejected(values, 'no-cross-context-proposal')

    def test_duplicate_decision_candidate_reference(self):
        values = self.data()
        values['recommendations']['decisions'][6]['candidate_refs'].append('sa-dpc-01')
        self.rejected(values, 'exact-candidate-refs')


def mutation_test(section, path, value, expected):
    def test(self):
        values = self.data()
        target = values[section]
        for part in path[:-1]:
            target = target[part]
        target[path[-1]] = value
        self.rejected(values, expected)
    return test


CASES = [
    ('invalid_approval', 'recommendations', ['approval_actor'], 'user', 'must-remain-null'),
    ('invalid_decision_approval', 'recommendations', ['decisions', 0, 'status'], 'approved', ':pending'),
    ('applied_candidate', 'recommendations', ['candidate_proposals', 0, 'applied'], True, 'must-remain-false'),
    ('new_gpo_id', 'recommendations', ['candidate_proposals', 0, 'new_position_id'], 'gpo-0643', 'must-remain-null'),
    ('holder_record', 'recommendations', ['candidate_proposals', 0, 'holder'], 'Person', 'must-remain-null'),
    ('validity_inference', 'recommendations', ['candidate_proposals', 0, 'position_valid_from'], '2026-09-10', 'must-remain-null'),
    ('currentness_inference', 'sa', ['sources', 0, 'currentness'], 'current', 'must-remain-null'),
    ('human_review', 'recommendations', ['actor', 'human_review_claimed'], True, 'must-remain-false'),
    ('authority_edge', 'scope', ['boundaries', 'authority_edges_added'], True, 'must-remain-false'),
    ('database_write', 'scope', ['boundaries', 'database_writes'], True, 'must-remain-false'),
    ('canonical_change', 'scope', ['boundaries', 'canonical_changed'], True, 'must-remain-false'),
    ('mcp_deployment', 'scope', ['boundaries', 'mcp_deployment'], True, 'must-remain-false'),
    ('outreach', 'scope', ['boundaries', 'outreach'], 'allowed', 'scope:boundaries'),
    ('release_hold', 'scope', ['unchanged_holds'], ['R10'], 'scope:unchanged_holds'),
    ('receipt_hash_rewritten', 'baseline', ['receipts', -1, 'sha256'], '0' * 64, 'closed-receipt-chain'),
    ('historical_file_count', 'baseline', ['recorded_package_files'], 372, 'recorded-count'),
    ('sa_render_unviewed', 'sa', ['visual_receipts', 0, 'inspection_completed'], False, 'visual-completion'),
    ('nt_render_unviewed', 'nt', ['sources', 0, 'visual_inspection', 'receipts', 0, 'viewed'], False, 'actual-full-page-view'),
    ('report_fullread_claim', 'nt', ['sources', 2, 'visual_inspection', 'full_document_read'], True, 'bounded-inspection'),
    ('sa_qualified_prefix_removed', 'sa', ['candidates', 2, 'printed_role_label'], 'DEPUTY CHIEF EXECUTIVE', 'printed-A-prefix'),
    ('historical_acting_removed', 'sa', ['reconciliation_rows', 3, 'inherited_qualifier'], 'Unqualified', 'historical-acting-qualifier'),
    ('corroboration_as_new', 'sa', ['candidates', 3, 'proposal_kind'], 'dated_description_only', 'corroboration-not-admission'),
    ('policy_role_inferred', 'sa', ['reconciliation_rows', 2, 'candidate_ids'], ['sa-dpc-01'], 'policy-unit-not-role'),
    ('wrong_evidence_pointer', 'recommendations', ['candidate_proposals', 0, 'evidence_refs', 0, 'pointer'], '/candidates/1', 'exact-evidence'),
    ('wrong_context', 'recommendations', ['candidate_proposals', 0, 'body_id'], 'gpb-0128', 'institution-context'),
    ('counts_include_corroborations', 'recommendations', ['counts', 'additional_description_proposals'], 22, 'separate-proposal-counts'),
    ('catalogue_count', 'scope', ['boundaries', 'catalogue_descriptions'], 661, 'scope:boundaries'),
]
for name, section, path, value, expected in CASES:
    setattr(ReviewTests, 'test_' + name, mutation_test(section, path, value, expected))


if __name__ == '__main__':
    unittest.main()
