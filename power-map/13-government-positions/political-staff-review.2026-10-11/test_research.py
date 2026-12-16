"""Positive and in-memory mutation tests; never modify research or baseline bytes."""
import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
import validate_research as gate


class ResearchGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = gate.load_documents()

    def reject(self, mutate, check_files=False):
        data = copy.deepcopy(self.original)
        mutate(data)
        result = gate.validate(data, check_files=check_files)
        self.assertFalse(result['ok'], result)
        self.assertTrue(result['errors'])

    def test_full_positive(self):
        result = gate.validate()
        self.assertTrue(result['ok'], result)
        self.assertEqual(result['checks'], dict(prior_package_files=431, canonical_files=5, receipts=28, receipt_file_references=403))

    def test_semantic_positive(self):
        self.assertTrue(gate.validate(self.original, check_files=False)['ok'])

    def test_pending_approval(self):
        self.reject(lambda d: d['recommendations'].update(status='approved'))

    def test_human_actor(self):
        self.reject(lambda d: d['scope']['recommendation_actor'].update(human_review_claimed=True))

    def test_apply(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(applied=True))

    def test_new_id(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(proposed_position_id='gpo-0662'))

    def test_currentness(self):
        self.reject(lambda d: d['recommendations']['proposals'][0]['record_guards'].update(current_status='current'))

    def test_source_date_as_validity(self):
        self.reject(lambda d: d['recommendations']['proposals'][1]['record_guards'].update(valid_from='2008-10-10'))

    def test_holder(self):
        self.reject(lambda d: d['recommendations']['proposals'][0]['record_guards'].update(holder='person'))

    def test_capacity(self):
        self.reject(lambda d: d['recommendations']['proposals'][2]['record_guards'].update(capacity=5))

    def test_boundaries(self):
        for field in ('catalogue_changed', 'authority_edges_added', 'database_writes', 'mcp_deployment'):
            with self.subTest(field=field):
                self.reject(lambda d: d['scope']['boundaries'].update({field: True}))

    def test_hold_release(self):
        self.reject(lambda d: d['gaps']['retained_prior_holds'].remove('R10'))

    def test_compound_split(self):
        self.reject(lambda d: d['recommendations']['proposals'][1].update(title='Chief of Staff'))

    def test_grade_as_role(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(title='Adviser 3'))

    def test_template(self):
        self.reject(lambda d: d['recommendations']['proposals'][3].update(proposed_role_template='political_private_secretary'))

    def test_job_form(self):
        self.reject(lambda d: d['recommendations']['proposals'][3].update(position_form='position'))

    def test_undeclared_holder_field(self):
        self.reject(lambda d: d['recommendations']['proposals'][3].update(holder='person'))

    def test_undeclared_authority_field(self):
        self.reject(lambda d: d['recommendations']['proposals'][3].update(authority_edges=['direction']))

    def test_candidate_source_url(self):
        self.reject(lambda d: d['sources']['observations'][0].update(url='https://www.pwss.gov.au/node/594'))

    def test_control_source_url(self):
        self.reject(lambda d: d['sources']['observations'][9].update(url='https://www.pwss.gov.au/node/594'))

    def test_context_swap(self):
        self.reject(lambda d: d['recommendations']['proposals'][1].update(context_id='ps-context-ministerial'))

    def test_primary_source_missing(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(source_ids=['ps-s10']))

    def test_unknown_source(self):
        self.reject(lambda d: d['recommendations']['contexts'][0].update(source_ids=['missing']))

    def test_duplicate_cross_proposal(self):
        self.reject(lambda d: d['source-universes']['occurrences'][1].update(duplicate_of='ps-occ-06'))

    def test_duplicate_missing(self):
        self.reject(lambda d: d['source-universes']['occurrences'][1].update(duplicate_of='missing'))

    def test_duplicate_cycle(self):
        self.reject(lambda d: d['source-universes']['occurrences'][1].update(duplicate_of='ps-occ-02'))

    def test_occurrence_universe(self):
        self.reject(lambda d: d['source-universes']['occurrences'][1].update(universe_id='ps-u-elect-policy'))

    def test_occurrence_text(self):
        self.reject(lambda d: d['source-universes']['occurrences'][1].update(text='Media Adviser'))

    def test_unknown_proposal(self):
        self.reject(lambda d: d['source-universes']['occurrences'][0].update(proposal_id='missing'))

    def test_qualifier(self):
        self.reject(lambda d: d['source-universes']['classification_observations'][0].update(treatment='position'))

    def test_qualifier_duplicates(self):
        self.reject(lambda d: d['source-universes']['classification_observations'].__setitem__(1, copy.deepcopy(d['source-universes']['classification_observations'][0])))

    def test_denominator(self):
        self.reject(lambda d: d['source-universes']['universes'][0].update(national_denominator=True))

    def test_universe_date(self):
        self.reject(lambda d: d['source-universes']['universes'][0].update(source_publication_date='2026-07-26'))

    def test_universe_kind(self):
        self.reject(lambda d: d['source-universes']['universes'][0].update(kind='institutions'))

    def test_coordinated_date_kind_change(self):
        def mutate(d):
            d['sources']['observations'][0]['date_observations'][0]['kind'] = 'publication_date'
            d['source-universes']['universes'][0]['date_observations'][0]['kind'] = 'publication_date'
        self.reject(mutate)

    def test_date_type(self):
        self.reject(lambda d: d['sources']['observations'][0]['date_observations'][0].update(kind='valid_from'))

    def test_bad_date(self):
        self.reject(lambda d: d['sources']['observations'][0]['date_observations'][0].update(value='July 26'))

    def test_missing_proposal(self):
        self.reject(lambda d: d['recommendations']['proposals'].pop())

    def test_duplicate_id(self):
        self.reject(lambda d: d['sources']['observations'][1].update(id='ps-s01'))

    def test_shape(self):
        for value in (None, [], 'bad', {'bad': 1}):
            with self.subTest(value=value):
                self.reject(lambda d: d.update(recommendations=value))

    def test_missing_document(self):
        self.reject(lambda d: d.pop('gaps'))

    def test_malformed_row(self):
        self.reject(lambda d: d['sources']['observations'].append(None))

    def test_baseline_omission(self):
        self.reject(lambda d: d['preservation-baseline']['prior_package_files'].pop())

    def test_baseline_bad_hash(self):
        self.reject(lambda d: d['preservation-baseline']['canonical_files'][0].update(sha256='0' * 64), True)

    def test_baseline_missing_file(self):
        self.reject(lambda d: d['preservation-baseline']['prior_package_files'][0].update(path='absent-file'), True)

    def test_baseline_malformed_reference(self):
        self.reject(lambda d: d['preservation-baseline']['prior_package_files'][0].pop('sha256'), True)

    def test_receipt_missing(self):
        self.reject(lambda d: d['preservation-baseline']['receipts'][0].update(path='absent-receipt'), True)

    def test_base_hash(self):
        self.reject(lambda d: d['recommendations']['base_catalogue'].update(sha256='0' * 64), True)

    def test_missing_json_no_crash(self):
        self.assertFalse(gate.validate(package=Path('/tmp/nonexistent-political-staff-package'))['ok'])

    def test_malformed_json_no_crash(self):
        with patch.object(gate, 'load_documents', side_effect=json.JSONDecodeError('bad JSON', '', 0)):
            self.assertFalse(gate.validate()['ok'])


if __name__ == '__main__':
    unittest.main()
