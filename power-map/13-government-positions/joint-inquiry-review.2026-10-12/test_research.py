"""Focused positive and mutation tests; no research or catalogue files are edited."""
import copy
import unittest
from pathlib import Path
from unittest.mock import patch

import validate_research as gate


def changed(document, path, value):
    result = copy.deepcopy(document)
    target = result
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    return result


class JointInquiryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = gate.load_documents()

    def reject(self, path, value, check_files=False):
        data = changed(self.original, path, value)
        result = gate.validate(data, check_files=check_files)
        self.assertFalse(result['ok'], result)
        self.assertTrue(result['errors'])

    def test_full_positive(self):
        result = gate.validate()
        self.assertTrue(result['ok'], result)
        self.assertEqual(dict(prior_package_files=475, canonical_files=5, receipts=32,
                              receipt_file_references=443), result['checks'])

    def test_semantic_positive(self):
        self.assertTrue(gate.validate(self.original, check_files=False)['ok'])

    def test_does_not_mutate_inputs(self):
        data = copy.deepcopy(self.original)
        gate.validate(data, check_files=False)
        self.assertEqual(data, self.original)

    def test_joint_deferrals_do_not_enter_conditional_counts(self):
        proposals = self.original['recommendations']['proposals']
        self.assertEqual(['defer_catalogue_admission'] * 4, [p['recommendation'] for p in proposals[:4]])
        self.assertTrue(all(p['jurisdiction_id'] is None and p['record_kind'] is None and p['position_form'] is None for p in proposals[:4]))
        counts = self.original['recommendations']['conditional_application']
        self.assertEqual((3, 2, 1, 675, 107), tuple(counts[k] for k in (
            'additional_descriptions', 'additional_identifiable', 'additional_pools', 'total_descriptions', 'used_templates')))

    def test_two_member_occurrences_are_one_uncounted_pool(self):
        proposal = self.original['recommendations']['proposals'][6]
        self.assertEqual(['ji-o07', 'ji-o08'], proposal['occurrence_ids'])
        self.assertEqual('position_pool', proposal['record_kind'])
        self.assertIsNone(proposal['record_guards']['capacity'])
        self.assertIn('Not a legal exclusion of chair membership', proposal['pool_boundary'])
        self.assertEqual('repeated_member_class', self.original['source-universes']['occurrences'][7]['duplicate_kind'])

    def test_source_and_report_dates_remain_separate(self):
        sources = self.original['sources']['observations']
        self.assertTrue(all(s['source_publication_date'] is None for s in sources))
        self.assertEqual('2024-06-26', sources[7]['source_updated_date'])
        self.assertEqual(['original_report_deadline', 'planned_inquiry_work_completion', 'extended_report_delivery_deadline'],
                         [d['kind'] for d in sources[6]['date_observations']])
        self.assertEqual('month', sources[6]['date_observations'][0]['precision'])

    def test_all_prohibited_boundaries(self):
        for section in ('scope', 'recommendations', 'gaps'):
            for field in gate.BOUNDARIES:
                with self.subTest(section=section, field=field):
                    self.reject((section, 'boundaries', field), 'changed')

    def test_all_record_guards(self):
        for field in gate.GUARDS:
            with self.subTest(field=field):
                self.reject(('recommendations', 'proposals', 6, 'record_guards', field), 'changed')

    def test_all_exact_titles(self):
        for i in range(7):
            with self.subTest(row=i):
                self.reject(('recommendations', 'proposals', i, 'title'), 'Invented role')

    def test_exact_locators_and_narrow_selection_pinned(self):
        for i in range(7):
            with self.subTest(proposal=i):
                self.reject(('recommendations', 'proposals', i, 'locator'), 'Somewhere on the page')
        for i in range(4):
            for field in ('edition', 'extraction_scope'):
                with self.subTest(universe=i, field=field):
                    self.reject(('source-universes', 'universes', i, field), 'Whole current institution')

    def test_rebased_baseline_rejected_independently(self):
        data = changed(self.original, ('preservation-baseline', 'canonical_files', 0, 'sha256'), 'a' * 64)
        result = gate.validate(data, check_files=False)
        self.assertIn('baseline: independently pinned preservation contract', result['errors'])

    def test_all_source_urls(self):
        for i in range(8):
            with self.subTest(row=i):
                self.reject(('sources', 'observations', i, 'url'), 'https://example.gov.au/')

    def test_all_typed_dates(self):
        for i, source in enumerate(self.original['sources']['observations']):
            for j in range(len(source['date_observations'])):
                with self.subTest(source=i, date=j):
                    self.reject(('sources', 'observations', i, 'date_observations', j, 'role_validity_inferred'), True)

    def test_source_holder_and_undeclared_seat_fields_rejected(self):
        data = copy.deepcopy(self.original)
        data['sources']['observations'][0]['holder'] = 'Invented person'
        self.assertFalse(gate.validate(data, check_files=False)['ok'])
        data = copy.deepcopy(self.original)
        data['recommendations']['proposals'][6]['seat_ids'] = ['seat1', 'seat2']
        self.assertFalse(gate.validate(data, check_files=False)['ok'])

    def test_extra_or_missing_proposal_rejected(self):
        proposals = self.original['recommendations']['proposals']
        for value in (proposals[:-1], proposals + [proposals[-1]]):
            with self.subTest(count=len(value)):
                self.reject(('recommendations', 'proposals'), value)

    def test_malformed_documents_fail_without_crash(self):
        for value in (None, [], 'bad', {'bad': 1}):
            with self.subTest(value=value):
                self.reject(('recommendations',), value)

    def test_malformed_rows_fail_without_crash(self):
        self.reject(('sources', 'observations', 0), None)
        self.reject(('sources', 'observations', 0, 'id'), [])

    def test_baseline_omission_and_duplicate_rejected(self):
        baseline = self.original['preservation-baseline']
        self.reject(('preservation-baseline', 'prior_package_files'), baseline['prior_package_files'][:-1])
        refs = copy.deepcopy(baseline['receipts'])
        refs[1] = refs[0]
        self.reject(('preservation-baseline', 'receipts'), refs)

    def test_coordinated_valid_reference_replacement_rejected(self):
        baseline = copy.deepcopy(self.original['preservation-baseline'])
        baseline['prior_package_files'][0] = copy.deepcopy(baseline['canonical_files'][0])
        self.reject(('preservation-baseline',), baseline, check_files=True)

    def test_all_hash_and_path_mutations_rejected(self):
        for section in ('prior_package_files', 'receipts', 'canonical_files'):
            with self.subTest(section=section):
                self.reject(('preservation-baseline', section, 0, 'sha256'), '0' * 64, check_files=True)
        for path in ('/etc/passwd', '../../../../etc/passwd', None):
            with self.subTest(path=path):
                self.reject(('preservation-baseline', 'canonical_files', 0, 'path'), path, check_files=True)

    def test_fixed_thirty_two_roots_allow_later_sibling(self):
        self.assertEqual(32, len(gate.PRIOR_ROOTS))
        area = gate.ROOT / 'power-map/13-government-positions'
        historical = area / gate.PRIOR_ROOTS[0] / 'existing.json'
        later = area / 'population-batch-23.2026-10-12' / 'catalog.json'
        visited = []
        def mock_walk(path, pattern):
            visited.append(path)
            if path == area:
                return iter([historical, later])
            return iter([historical]) if path == historical.parent else iter([])
        with patch.object(Path, 'rglob', mock_walk), patch.object(Path, 'is_file', return_value=True):
            inventory = gate.prior_file_inventory()
        self.assertEqual({str(historical.relative_to(gate.ROOT))}, inventory)
        self.assertNotIn(area, visited)
        self.assertNotIn(later.parent, visited)

    def test_added_file_inside_historical_root_is_not_ignored(self):
        inventory = gate.prior_file_inventory()
        invented = 'power-map/13-government-positions/' + gate.PRIOR_ROOTS[0] + '/new-file.json'
        with patch.object(gate, 'prior_file_inventory', return_value=inventory | {invented}):
            result = gate.validate()
        self.assertFalse(result['ok'])
        self.assertIn('baseline: prior file inventory mismatch', result['errors'])


def mutation_test(path, value):
    def test(self):
        self.reject(path, value)
    return test


for name, path, value in [
    ('approval_status', ('recommendations', 'status'), 'approved'),
    ('approval_actor', ('scope', 'approval_actor'), 'P'),
    ('human_review', ('recommendations', 'recommendation_actor', 'human_review_claimed'), True),
    ('retained_holds', ('gaps', 'retained_prior_holds'), []),
    ('scope_family', ('scope', 'family'), 'political_executive'),
    ('joint_au', ('recommendations', 'contexts', 0, 'jurisdiction_id'), 'AU'),
    ('joint_aus', ('recommendations', 'contexts', 1, 'jurisdiction_id'), 'AUS'),
    ('joint_admission', ('recommendations', 'contexts', 0, 'catalogue_admission_proposed'), True),
    ('joint_office_form', ('recommendations', 'proposals', 0, 'position_form'), 'office'),
    ('joint_record', ('recommendations', 'proposals', 0, 'record_kind'), 'identifiable_position'),
    ('joint_admit', ('recommendations', 'proposals', 2, 'recommendation'), 'propose_description'),
    ('joint_model_links', ('recommendations', 'model_decision', 'underlying_office_links'), ['gpo-0002']),
    ('joint_node', ('recommendations', 'model_decision', 'jurisdiction_nodes_added'), ['joint']),
    ('joint_schema', ('recommendations', 'model_decision', 'schema_change_applied'), True),
    ('current_law', ('recommendations', 'model_decision', 'current_law_certified'), True),
    ('nc_mapping_source_claim', ('recommendations', 'contexts', 0, 'participant_scope_basis'), 'Source-enumerated government list'),
    ('inquiry_joint_misclassification', ('recommendations', 'contexts', 3, 'jurisdiction_id'), None),
    ('inquiry_royal_misclassification', ('recommendations', 'proposals', 5, 'role_type_id'), 'royal_commissioner'),
    ('body_id', ('recommendations', 'contexts', 2, 'proposed_body_id'), 'gpb-0278'),
    ('position_id', ('recommendations', 'proposals', 4, 'proposed_position_id'), 'gpo-0673'),
    ('applied', ('recommendations', 'proposals', 4, 'applied'), True),
    ('pool_seat', ('recommendations', 'proposals', 6, 'record_kind'), 'identifiable_position'),
    ('pool_capacity', ('recommendations', 'proposals', 6, 'record_guards', 'capacity'), 2),
    ('pool_chair_legal_exclusion', ('recommendations', 'proposals', 6, 'pool_boundary'), 'Members exclude the chair by law.'),
    ('pool_caveat', ('recommendations', 'proposals', 6, 'limits'), 'Chair cannot be a member.'),
    ('inferred_function', ('recommendations', 'proposals', 4, 'function_facets'), ['judicial']),
    ('report_as_valid_to', ('recommendations', 'proposals', 4, 'record_guards', 'valid_to'), '2023-07-07'),
    ('conclusion_as_abolition', ('recommendations', 'contexts', 2, 'lifecycle_status'), 'legally_dissolved'),
    ('compiled_as_current', ('sources', 'observations', 2, 'date_observations', 0, 'kind'), 'current_law_effective_date'),
    ('report_as_page_publication', ('sources', 'observations', 4, 'source_publication_date'), '2023-07-07'),
    ('completion_as_actual', ('sources', 'observations', 6, 'date_observations', 1, 'kind'), 'actual_work_completion'),
    ('deadline_month_to_day', ('sources', 'observations', 6, 'date_observations', 0, 'precision'), 'day'),
    ('extended_date_changed', ('sources', 'observations', 6, 'date_observations', 2, 'value'), '2024-09-30'),
    ('source_read_status', ('sources', 'observations', 0, 'access_state'), 'discovery_only'),
    ('source_control_primary', ('sources', 'observations', 4, 'purpose'), 'primary_title'),
    ('failed_route_read', ('sources', 'retrieval_attempts', 0, 'evidence_used'), True),
    ('failed_route_denied', ('sources', 'retrieval_attempts', 1, 'outcome'), 'access_denied'),
    ('failed_route_count', ('sources', 'retrieval_attempts', 2, 'attempt_count'), 1),
    ('universe_joint_au', ('source-universes', 'universes', 0, 'jurisdiction_id'), 'AU'),
    ('universe_wrong_kind', ('source-universes', 'universes', 3, 'kind'), 'membership_classes'),
    ('universe_national', ('source-universes', 'universes', 0, 'national_denominator'), True),
    ('universe_whole_body', ('source-universes', 'universes', 0, 'institutional_completeness'), 'complete'),
    ('universe_source_merge', ('source-universes', 'universes', 0, 'source_ids'), ['ji-s01', 'ji-s02']),
    ('member_extra_admission', ('source-universes', 'occurrences', 7, 'disposition'), 'proposed_addition'),
    ('member_wrong_duplicate_kind', ('source-universes', 'occurrences', 7, 'duplicate_kind'), 'same_person'),
    ('member_occurrence_lost', ('recommendations', 'proposals', 6, 'occurrence_ids'), ['ji-o07']),
    ('reconciliation_additive', ('source-universes', 'reconciliation', 'distinct_proposed_descriptions'), 4),
    ('conditional_joint_counted', ('recommendations', 'conditional_application', 'additional_descriptions'), 7),
    ('conditional_templates_joint_counted', ('recommendations', 'conditional_application', 'used_templates'), 109),
    ('conditional_pool_lost', ('recommendations', 'conditional_application', 'additional_pools'), 0),
    ('gap_closed', ('gaps', 'gaps', 0, 'closure_claimed'), True),
    ('gap_bad_reference', ('gaps', 'gaps', 0, 'source_ids'), ['missing']),
    ('malformed_guard', ('recommendations', 'proposals', 0, 'record_guards'), None),
]:
    setattr(JointInquiryTests, 'test_reject_' + name, mutation_test(path, value))


if __name__ == '__main__':
    unittest.main()
