"""Positive and mutation tests; input research and baseline bytes stay unchanged."""
import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
import validate_research as gate


class DiplomacyGateTests(unittest.TestCase):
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
        self.assertEqual(result['checks'], dict(prior_package_files=453, canonical_files=5, receipts=30, receipt_file_references=423))

    def test_semantic_positive(self):
        result = gate.validate(self.original, check_files=False)
        self.assertTrue(result['ok'], result)

    def test_no_input_mutation(self):
        data = copy.deepcopy(self.original)
        gate.validate(data, check_files=False)
        self.assertEqual(data, self.original)

    def test_approval_boundary(self):
        self.reject(lambda d: d['recommendations'].update(status='approved'))

    def test_approval_actor(self):
        self.reject(lambda d: d['scope'].update(approval_actor='P'))

    def test_human_review_claim(self):
        self.reject(lambda d: d['recommendations']['recommendation_actor'].update(human_review_claimed=True))

    def test_all_boundaries(self):
        for area in ('scope', 'recommendations', 'gaps'):
            for field in gate.BOUNDARIES:
                with self.subTest(area=area, field=field):
                    self.reject(lambda d: d[area]['boundaries'].update({field: 'changed'}))

    def test_holds(self):
        self.reject(lambda d: d['gaps']['retained_prior_holds'].remove('R10'))

    def test_scope_family(self):
        self.reject(lambda d: d['scope'].update(family='diplomacy'))

    def test_scope_ceiling(self):
        self.reject(lambda d: d['scope'].update(maximum_contexts=5))

    def test_missing_target(self):
        self.reject(lambda d: d['scope']['research_targets'].pop())

    def test_record_guards(self):
        for field in gate.GUARDS:
            with self.subTest(field=field):
                self.reject(lambda d: d['recommendations']['proposals'][0]['record_guards'].update({field: 'changed'}))

    def test_apply(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(applied=True))

    def test_position_id(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(proposed_position_id='gpo-0666'))

    def test_proposal_status(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(decision_status='approved'))

    def test_undeclared_holder(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(holder='person'))

    def test_undeclared_authority(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(authority_edges=['control']))

    def test_full_titles(self):
        for i in range(7):
            with self.subTest(proposal=i):
                self.reject(lambda d: d['recommendations']['proposals'][i].update(title='Ambassador'))

    def test_template(self):
        self.reject(lambda d: d['recommendations']['proposals'][5].update(role_type_id='ambassador'))

    def test_office_form(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(position_form='statutory_office'))

    def test_inferred_function(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(function_facets=['diplomacy']))

    def test_duties_status(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(duty_research_status='complete'))

    def test_proposal_source(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(source_id='dp-s11'))

    def test_proposal_context(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].update(context_id='dp-context-wellington'))

    def test_extra_proposal(self):
        self.reject(lambda d: d['recommendations']['proposals'].append(copy.deepcopy(d['recommendations']['proposals'][0])))

    def test_context_jurisdiction(self):
        self.reject(lambda d: d['recommendations']['contexts'][2].update(jurisdiction_id='US'))

    def test_context_new_id(self):
        self.reject(lambda d: d['recommendations']['contexts'][0].update(proposed_body_id='gpb-0274'))

    def test_context_employer(self):
        self.reject(lambda d: d['recommendations']['contexts'][2].update(employment_status='DFAT'))

    def test_host_representation_swap(self):
        self.reject(lambda d: d['recommendations']['contexts'][2].update(representation_target='United States'))

    def test_un_not_host_country(self):
        self.reject(lambda d: d['recommendations']['contexts'][2]['host_location'].update(country='United Nations'))

    def test_un_geographic_inference_not_source(self):
        self.reject(lambda d: d['recommendations']['contexts'][2]['host_location'].update(country_basis='source_reported'))

    def test_accreditation(self):
        self.reject(lambda d: d['recommendations']['contexts'][0].update(formal_accreditation='Japan'))

    def test_formal_consular_district(self):
        self.reject(lambda d: d['recommendations']['contexts'][3].update(consular_district='United States'))

    def test_wellington_collective_not_individual(self):
        self.reject(lambda d: d['recommendations']['contexts'][1]['collective_coverage_caution'].update(allocation_to_individual_office=True))

    def test_wellington_collective_places(self):
        self.reject(lambda d: d['recommendations']['contexts'][1]['collective_coverage_caution']['places'].pop())

    def test_la_service_not_formal(self):
        self.reject(lambda d: d['recommendations']['contexts'][3]['service_area'].update(formal_district_inferred=True))

    def test_la_service_geography(self):
        self.reject(lambda d: d['recommendations']['contexts'][3]['service_area']['places'].__setitem__(2, 'California'))

    def test_context_membership(self):
        self.reject(lambda d: d['recommendations']['contexts'][0]['depends_on'].pop())

    def test_source_urls(self):
        for i in range(16):
            with self.subTest(source=i):
                self.reject(lambda d: d['sources']['observations'][i].update(url='https://example.gov.au/'))

    def test_source_kind(self):
        self.reject(lambda d: d['sources']['observations'][0].update(access_state='discovery_only'))

    def test_source_purpose(self):
        self.reject(lambda d: d['sources']['observations'][12].update(purpose='primary_title'))

    def test_source_archived(self):
        self.reject(lambda d: d['sources']['observations'][0].update(source_binary_archived=True))

    def test_source_holder_field(self):
        self.reject(lambda d: d['sources']['observations'][0].update(holder='person'))

    def test_event_as_publication(self):
        self.reject(lambda d: d['sources']['observations'][0]['date_observations'][0].update(kind='source_publication'))

    def test_update_as_publication_coordinated(self):
        def mutate(d):
            d['sources']['observations'][1]['date_observations'][0]['kind'] = 'source_publication'
            d['source-universes']['universes'][1]['date_observations'][0]['kind'] = 'source_publication'
        self.reject(mutate)

    def test_update_value_coordinated(self):
        def mutate(d):
            d['sources']['observations'][1]['date_observations'][0]['value'] = '2026-03-06'
            d['sources']['observations'][1]['source_updated_date'] = '2026-03-06'
            d['source-universes']['universes'][1]['date_observations'][0]['value'] = '2026-03-06'
        self.reject(mutate)

    def test_event_validity(self):
        self.reject(lambda d: d['sources']['observations'][0]['date_observations'][0].update(role_validity_inferred=True))

    def test_month_precision_not_day(self):
        self.reject(lambda d: d['sources']['observations'][12]['date_observations'][0].update(value='2023-07-01', precision='day'))

    def test_url_date_inference(self):
        self.reject(lambda d: d['sources']['observations'][13].update(source_publication_date='2025-06-26'))

    def test_bad_date(self):
        self.reject(lambda d: d['sources']['observations'][0]['date_observations'][0].update(value='2026-13'))

    def test_unknown_date(self):
        self.reject(lambda d: d['sources']['observations'][2]['date_observations'].append(dict(kind='source_updated', value='2026-10-11', precision='day')))

    def test_universe_source_merge(self):
        self.reject(lambda d: d['source-universes']['universes'][0]['source_ids'].append('dp-s11'))

    def test_universe_wrong_source(self):
        self.reject(lambda d: d['source-universes']['universes'][0].update(source_ids=['dp-s11']))

    def test_universe_kind(self):
        self.reject(lambda d: d['source-universes']['universes'][0].update(kind='mission_establishment'))

    def test_national_denominator(self):
        self.reject(lambda d: d['source-universes']['universes'][0].update(national_denominator=True))

    def test_institutional_completeness(self):
        self.reject(lambda d: d['source-universes']['universes'][0].update(institutional_completeness='complete'))

    def test_universe_event_as_publication(self):
        self.reject(lambda d: d['source-universes']['universes'][0].update(source_publication_date='2026-01-01'))

    def test_universe_date_reference(self):
        self.reject(lambda d: d['source-universes']['universes'][1]['date_observations'][0].update(source_id='dp-s12'))

    def test_universe_count(self):
        self.reject(lambda d: d['source-universes']['universes'][0].update(expected_occurrences=3))

    def test_occurrence_reference(self):
        self.reject(lambda d: d['source-universes']['occurrences'][0].update(universe_id='dp-u-un'))

    def test_occurrence_compound_split(self):
        self.reject(lambda d: d['source-universes']['occurrences'][4].update(title='Permanent Representative to the United Nations'))

    def test_occurrence_apply(self):
        self.reject(lambda d: d['source-universes']['occurrences'][0].update(applied=True))

    def test_occurrence_disposition(self):
        self.reject(lambda d: d['source-universes']['occurrences'][0].update(disposition='approved_addition'))

    def test_reconciliation(self):
        self.reject(lambda d: d['source-universes']['reconciliation'].update(proposed_additions=8))

    def test_conditional_counts(self):
        self.reject(lambda d: d['recommendations']['conditional_counts_if_all_approved'].update(catalogue_descriptions=673))

    def test_new_template(self):
        self.reject(lambda d: d['recommendations']['new_templates'].append('charge_daffaires'))

    def test_gap_reference(self):
        self.reject(lambda d: d['gaps']['gaps'][0].update(source_ids=['missing']))

    def test_missing_document(self):
        self.reject(lambda d: d.pop('gaps'))

    def test_malformed_documents(self):
        for value in (None, [], 'bad', {'bad': 1}):
            with self.subTest(value=value):
                self.reject(lambda d: d.update(recommendations=value))

    def test_malformed_row(self):
        self.reject(lambda d: d['sources']['observations'].append(None))

    def test_malformed_row_id(self):
        self.reject(lambda d: d['sources']['observations'][0].update(id=[]))

    def test_missing_proposal_field(self):
        self.reject(lambda d: d['recommendations']['proposals'][0].pop('source_id'))

    def test_baseline_omission(self):
        self.reject(lambda d: d['preservation-baseline']['prior_package_files'].pop())

    def test_baseline_duplicate(self):
        self.reject(lambda d: d['preservation-baseline']['receipts'].__setitem__(1, copy.deepcopy(d['preservation-baseline']['receipts'][0])))

    def test_baseline_valid_reference_substitution(self):
        def mutate(d):
            baseline = d['preservation-baseline']
            baseline['prior_package_files'][0] = copy.deepcopy(baseline['canonical_files'][0])
        self.reject(mutate, True)

    def test_later_sibling_is_outside_frozen_inventory(self):
        area = gate.ROOT / 'power-map/13-government-positions'
        historical = area / gate.PRIOR_ROOTS[0] / 'existing.json'
        later = area / 'population-batch-22.2026-10-11' / 'catalog.json'
        visited = []
        def mock_walk(path, pattern):
            visited.append(path)
            if path == area:  # A whole-area scan would incorrectly include it.
                return iter([historical, later])
            return iter([historical] if path == historical.parent else [])
        with patch.object(Path, 'rglob', mock_walk), patch.object(Path, 'is_file', return_value=True):
            actual = gate.prior_file_inventory()
        self.assertEqual(actual, {str(historical.relative_to(gate.ROOT))})
        self.assertNotIn(area, visited)
        self.assertEqual(set(visited), {area / name for name in gate.PRIOR_ROOTS})

    def test_new_file_inside_historical_root_is_detected(self):
        directory = gate.ROOT / 'power-map/13-government-positions' / gate.PRIOR_ROOTS[0]
        added = directory / 'unexpected-new-file.json'
        walk, is_file = Path.rglob, Path.is_file
        def mock_walk(path, pattern):
            yield from walk(path, pattern)
            if path == directory:
                yield added
        def mock_is_file(path):
            return path == added or is_file(path)
        with patch.object(Path, 'rglob', mock_walk), patch.object(Path, 'is_file', mock_is_file):
            result = gate.validate()
        self.assertFalse(result['ok'])
        self.assertIn('baseline: prior file inventory mismatch', result['errors'])

    def test_baseline_bad_hash(self):
        self.reject(lambda d: d['preservation-baseline']['canonical_files'][0].update(sha256='0' * 64), True)

    def test_baseline_missing_file(self):
        self.reject(lambda d: d['preservation-baseline']['prior_package_files'][0].update(path='absent-diplomacy-file'), True)

    def test_baseline_malformed_reference(self):
        self.reject(lambda d: d['preservation-baseline']['prior_package_files'][0].pop('sha256'), True)

    def test_outside_root_path(self):
        self.reject(lambda d: d['preservation-baseline']['prior_package_files'][0].update(path='../../outside.json'), True)

    def test_absolute_path(self):
        self.reject(lambda d: d['preservation-baseline']['prior_package_files'][0].update(path='/etc/passwd'), True)

    def test_receipt_missing(self):
        self.reject(lambda d: d['preservation-baseline']['receipts'][0].update(path='absent-diplomacy-receipt'), True)

    def test_receipt_totals(self):
        self.reject(lambda d: d['preservation-baseline'].update(recorded_receipt_references_checked=424))

    def test_base_hash(self):
        self.reject(lambda d: d['recommendations']['base_catalogue'].update(sha256='0' * 64), True)

    def test_base_path(self):
        self.reject(lambda d: d['recommendations']['base_catalogue'].update(path='missing-catalog.json'), True)

    def test_missing_json_no_crash(self):
        self.assertFalse(gate.validate(package=Path('/tmp/nonexistent-diplomacy-review-package'))['ok'])

    def test_malformed_json_no_crash(self):
        with patch.object(gate, 'load_documents', side_effect=json.JSONDecodeError('bad JSON', '', 0)):
            self.assertFalse(gate.validate()['ok'])


if __name__ == '__main__':
    unittest.main()
