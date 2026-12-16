"""Focused design guard tests; mutations never write the frozen packages.

Only test_full_release_gate runs the parent's full release gate. The prose query
examples are future acceptance requirements, not claims of a built query engine.
"""
import copy
import importlib.util
import unittest
from unittest.mock import patch

from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('joint_arrangement_design_gate', HERE / 'validate_design.py')
GATE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GATE)


class DesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = GATE.read(HERE / 'model-proposal.json')
        cls.examples = GATE.read(HERE / 'worked-examples.json')
        cls.baseline = GATE.read(HERE / 'preservation-baseline.json')

    def reject_model(self, change):
        value = copy.deepcopy(self.model)
        change(value)
        self.assertTrue(GATE.validate_model(value))

    def reject_examples(self, change):
        value = copy.deepcopy(self.examples)
        change(value)
        self.assertTrue(GATE.validate_examples(value))

    def test_positive_model(self):
        self.assertEqual(GATE.validate_model(self.model), [])

    def test_positive_examples(self):
        self.assertEqual(GATE.validate_examples(self.examples), [])

    def test_reference_resolution(self):
        self.assertEqual(GATE.validate_refs([self.model, self.examples]), [])

    def test_preservation(self):
        result = GATE.preservation(self.baseline)
        self.assertTrue(result['ok'], result['errors'])
        self.assertEqual(result['counts'], dict(prior_package_files=497, receipts=34,
            canonical_files=5, receipt_file_references=463))

    def test_full_release_gate(self):
        result = GATE.validate_release()
        self.assertTrue(result['ok'], result['errors'])
        self.assertTrue(result['checks']['parent_batch23']['ok'])

    def test_input_seals_fail_closed(self):
        with patch.object(GATE, 'INPUT_HASHES', {}):
            self.assertIn('inputs:complete-seals-required', GATE.input_seals())
        with patch.object(GATE, 'INPUT_HASHES', {n: '0' * 64 for n in GATE.INPUT_FILES}):
            self.assertEqual(len(GATE.input_seals()), 3)

    def test_design_approval_not_granted(self):
        for key, value in [('status', 'approved'), ('approval_actor', 'user'), ('applied', True)]:
            with self.subTest(key=key):
                self.reject_model(lambda d: d.__setitem__(key, value))

    def test_assistant_not_human_reviewer(self):
        self.reject_model(lambda d: d['recommendation_actor'].__setitem__('human_review_claimed', True))

    def test_eight_pending_choices(self):
        self.reject_model(lambda d: d['decisions'].pop())
        self.reject_model(lambda d: d['decisions'][7].__setitem__('id', 'JM1'))
        for key, value in [('status', 'approved'), ('approval_actor', 'user'), ('applied', True),
                           ('approval_effect', 'Release the held cases')]:
            with self.subTest(key=key):
                self.reject_model(lambda d: d['decisions'][0].__setitem__(key, value))

    def test_four_separate_layers(self):
        self.reject_model(lambda d: d['components'].pop())
        self.reject_model(lambda d: d['components'][2].__setitem__('id', 'role_capacity_description'))
        self.reject_model(lambda d: d['components'][2]['invariants'].clear())

    def test_no_implementation_or_migration(self):
        self.reject_model(lambda d: d['cross_cutting_controls']['capabilities_not_implemented'].remove('typed_sidecar_schema'))
        self.reject_model(lambda d: d['alternatives'][1].__setitem__('disposition', 'recommended'))
        self.reject_model(lambda d: d['next_gates'].reverse())

    def test_boundaries_each_fail_closed(self):
        for key, original in GATE.BOUNDARIES.items():
            value = True if original is False else 1 if original == 0 else [] if isinstance(original, str) else 999
            if key == 'holds_released':
                value = ['JI1']
            with self.subTest(key=key):
                self.reject_model(lambda d: d['boundaries'].__setitem__(key, value))
                self.reject_examples(lambda d: d['boundaries'].__setitem__(key, value))

    def test_all_eleven_holds_retained(self):
        self.reject_model(lambda d: d['retained_holds'].remove('C3'))
        self.reject_examples(lambda d: d['retained_holds'].remove('JI4'))

    def test_closed_design_document_fields(self):
        self.reject_model(lambda d: d.__setitem__('approved_position_ids', ['gpo-0676']))
        self.reject_examples(lambda d: d.__setitem__('holder', 'not allowed'))
        self.reject_examples(lambda d: d['role_examples'][0].__setitem__('canonical_entity_id', 'entity-1'))

    def test_exact_frozen_input_references(self):
        self.reject_model(lambda d: d['inputs']['catalogue'].__setitem__('sha256', '0' * 64))
        self.reject_model(lambda d: d['base_catalogue'].__setitem__('pointer', '/positions/0'))

    def test_two_arrangements_four_role_classes(self):
        self.reject_examples(lambda d: d['arrangements'].pop())
        self.reject_examples(lambda d: d['role_examples'].append(copy.deepcopy(d['role_examples'][1])))

    def test_exact_source_labels_contexts_and_locators(self):
        for key, value in [('source_label', 'Member'), ('locator', 'Whole page'),
                           ('arrangement_ref', 'design-arrangement-2')]:
            with self.subTest(key=key):
                self.reject_examples(lambda d: d['role_examples'][0].__setitem__(key, value))
        self.reject_examples(lambda d: d['arrangements'][1].__setitem__('label', 'Murray–Darling Basin Authority'))

    def test_no_forced_joint_ownership(self):
        for value in ('AU', 'AUS', 'joint-government'):
            with self.subTest(value=value):
                self.reject_examples(lambda d: d['arrangements'][0].__setitem__('sovereign_jurisdiction_id', value))

    def test_source_scope_basis_not_roster(self):
        for key, value in [('basis_kind', 'source_enumerated'), ('current_roster_claimed', True),
                           ('government_identity_links', ['entity-1']), ('national_denominator', True),
                           ('counting_unit', 'seats')]:
            with self.subTest(key=key):
                self.reject_examples(lambda d: d['arrangements'][0]['participant_scope'].__setitem__(key, value))
        self.reject_examples(lambda d: d['arrangements'][1]['participant_scope']['government_scope_ids'].append('WA'))

    def test_exact_edition_dates_and_limits(self):
        self.reject_examples(lambda d: d['arrangements'][1]['evidence'][0]['date_observations'][0].__setitem__('value', '2026-10-12'))
        self.reject_examples(lambda d: d['arrangements'][1]['evidence'][1].__setitem__('limits', 'Discrepancy resolved'))
        self.reject_examples(lambda d: d['arrangements'][0]['evidence'].pop())

    def test_lifecycle_not_role_validity(self):
        self.reject_examples(lambda d: d['arrangements'][0].__setitem__('lifecycle_validity_inferred', True))
        for key in ('valid_from', 'valid_to'):
            with self.subTest(key=key):
                self.reject_examples(lambda d: d['role_examples'][0].__setitem__(key, '2020-03-13'))

    def test_no_catalogue_identity_resolution(self):
        for key in ('catalogue_body_id', 'canonical_entity_id'):
            with self.subTest(key=key):
                self.reject_examples(lambda d: d['arrangements'][0].__setitem__(key, 'new-id'))
        self.reject_examples(lambda d: d['role_examples'][0].__setitem__('catalogue_position_id', 'gpo-0001'))
        self.reject_examples(lambda d: d['arrangements'][0].__setitem__('identity_status', 'resolved'))

    def test_no_candidates_or_accepted_office_links(self):
        for key, value in [('candidate_references', ['gpo-0001']), ('accepted_reference', 'gpo-0001'),
                           ('resolution_status', 'accepted')]:
            with self.subTest(key=key):
                self.reject_examples(lambda d: d['role_examples'][0]['underlying_office'].__setitem__(key, value))

    def test_no_actual_assignments_or_membership_edges(self):
        for key in ('actual_assignments', 'accepted_underlying_office_links', 'government_membership_edges'):
            with self.subTest(key=key):
                self.reject_examples(lambda d: d[key].append({'unsupported': 'edge'}))
        self.reject_examples(lambda d: d['role_examples'][3]['selection_rule'].__setitem__('actual_assignment_asserted', True))
        self.reject_examples(lambda d: d['role_examples'][3]['selection_rule']['qualifying_assignment_evidence'].append('rule-is-not-appointment'))

    def test_appointment_rule_not_portfolio_assumption(self):
        self.reject_examples(lambda d: d['role_examples'][3]['selection_rule'].__setitem__('kind', 'ex_officio_water_portfolio'))
        self.reject_examples(lambda d: d['role_examples'][3]['selection_rule'].__setitem__('description', ''))

    def test_basin_chair_depends_on_membership_rule(self):
        for key, value in [('depends_on_example', None), ('depends_on_example', 'design-role-3'),
                           ('dependency_kind', 'actual_appointment')]:
            with self.subTest(key=key, value=value):
                self.reject_examples(lambda d: d['role_examples'][2]['selection_rule'].__setitem__(key, value))
        self.reject_examples(lambda d: d['role_examples'][3]['selection_rule'].__setitem__('depends_on_example', 'design-role-3'))

    def test_overlap_not_exclusion_or_extra_post(self):
        for key, value in [('may_overlap_other_capacity', False), ('chair_excluded_from_membership', True),
                           ('independent_post_count', 1)]:
            with self.subTest(key=key):
                self.reject_examples(lambda d: d['role_examples'][2]['overlap'].__setitem__(key, value))

    def test_plural_fragment_not_fanned_out(self):
        self.reject_examples(lambda d: d['role_examples'][1].__setitem__('source_selection_unit', 'eight_offices'))
        self.reject_examples(lambda d: d['role_examples'][1].__setitem__('numeric_capacity', 8))
        self.reject_examples(lambda d: d['role_examples'][1].__setitem__('record_layer', 'occupied_position'))

    def test_no_currentness_or_admission(self):
        for key, value in [('current_status', 'active'), ('admission_status', 'admitted'),
                           ('approval_actor', 'user'), ('applied', True)]:
            with self.subTest(key=key):
                self.reject_examples(lambda d: d['role_examples'][0].__setitem__(key, value))

    def test_non_additive_counts(self):
        for key in ('independently_occupied_posts', 'new_catalogue_records', 'accepted_office_links',
                    'participant_scope_assertions', 'held_role_class_examples'):
            with self.subTest(key=key):
                self.reject_examples(lambda d: d['counts'].__setitem__(key, 99))

    def test_query_requirements_remain_bounded(self):
        self.reject_examples(lambda d: d['query_acceptance_examples'].pop())
        self.reject_examples(lambda d: d['query_acceptance_examples'][0].__setitem__('counting_unit', ''))
        self.reject_examples(lambda d: d['query_acceptance_examples'][0]['example_ids'].append('design-role-9'))
        self.reject_examples(lambda d: d['query_acceptance_examples'][0]['must_not_return'].clear())

    def test_negative_requirements_are_not_implemented_queries(self):
        self.reject_examples(lambda d: d['negative_acceptance_cases'].pop())
        self.reject_examples(lambda d: d['negative_acceptance_cases'][0].__setitem__('prototype_requirement', False))
        self.reject_examples(lambda d: d['negative_acceptance_cases'][0].__setitem__('expected', 'accept'))

    def test_all_seven_gaps_unclosed(self):
        self.reject_model(lambda d: d['deferred_gap_ids'].pop())
        self.reject_examples(lambda d: d['gap_statuses'].pop())
        self.reject_examples(lambda d: d['gap_statuses'][0].__setitem__('closure_claimed', True))
        self.reject_examples(lambda d: d['gap_statuses'][1].__setitem__('frozen_status', 'resolved'))

    def test_refs_reject_hash_pointer_and_path_errors(self):
        source = copy.deepcopy(self.examples['role_examples'][0]['origin_ref'])
        for key, value in [('sha256', '0' * 64), ('pointer', '/proposals/9999'),
                           ('pointer', '/proposals/00'), ('pointer', '/invalid~2escape'),
                           ('path', '/tmp/foreign.json'), ('path', '../../foreign.json')]:
            with self.subTest(key=key, value=value):
                candidate = dict(source, **{key: value})
                self.assertTrue(GATE.validate_refs(candidate))
        self.assertEqual(GATE.pointer({'a/b': {'~': 2}}, '/a~1b/~0'), 2)

    def test_closed_preservation_inventory(self):
        for key in ('prior_package_files', 'receipts', 'canonical_files'):
            for mutation in ('remove', 'duplicate'):
                with self.subTest(key=key, mutation=mutation):
                    baseline = copy.deepcopy(self.baseline)
                    baseline[key].pop() if mutation == 'remove' else baseline[key].append(copy.deepcopy(baseline[key][0]))
                    self.assertFalse(GATE.preservation(baseline, check_files=False)['ok'])

    def test_preservation_hashes_and_nested_counts(self):
        baseline = copy.deepcopy(self.baseline)
        baseline['prior_package_files'][0]['sha256'] = '0' * 64
        self.assertFalse(GATE.preservation(baseline)['ok'])
        baseline = copy.deepcopy(self.baseline)
        baseline['recorded_receipt_references_checked'] = 462
        self.assertFalse(GATE.preservation(baseline, check_files=False)['ok'])

    def test_malformed_inputs_fail_as_errors(self):
        for value in ([], {}, None, 'bad'):
            if value is None:
                continue  # None deliberately means load the saved input.
            with self.subTest(value=value):
                self.assertTrue(GATE.validate_model(value))
                self.assertTrue(GATE.validate_examples(value))
                self.assertFalse(GATE.preservation(value, check_files=False)['ok'])


if __name__ == '__main__':
    unittest.main()
