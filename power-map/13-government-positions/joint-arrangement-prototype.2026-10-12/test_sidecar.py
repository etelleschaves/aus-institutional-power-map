"""Focused mutation and preservation tests for the joint research prototype.

Only test_full_release_gate runs the inherited release cascade. All mutation
tests work on copies and never write the current or frozen records.
"""
import copy
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('joint_sidecar_gate_tests', HERE / 'validate_sidecar.py')
GATE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GATE)


class SidecarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = GATE.read(HERE / 'sidecar.json')
        cls.schema = GATE.read(HERE / 'schema.json')
        cls.approval = GATE.read(HERE / 'approval.json')
        cls.ledger = GATE.read(HERE / 'application-ledger.json')
        cls.baseline = GATE.read(HERE / 'preservation-baseline.json')

    def reject(self, mutation):
        data = copy.deepcopy(self.data)
        mutation(data)
        errors = GATE.validate_data(data)
        self.assertTrue(errors, 'Mutation unexpectedly passed')
        return errors

    def reject_application(self, mutation, target='approval'):
        approval, ledger = copy.deepcopy(self.approval), copy.deepcopy(self.ledger)
        mutation(approval if target == 'approval' else ledger)
        self.assertTrue(GATE.validate_application(approval, ledger))

    def test_positive_data(self):
        self.assertEqual(GATE.validate_data(), [])
        self.assertEqual(GATE.validate_data(self.data), [])

    def test_schema_validity_and_fixture(self):
        Draft202012Validator.check_schema(self.schema)
        validator = Draft202012Validator(self.schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
        self.assertEqual(list(validator.iter_errors(self.data)), [])

    def test_exact_deterministic_reproduction(self):
        assembler = GATE.load_module('sidecar_test_assembler', HERE / 'assemble_sidecar.py')
        self.assertEqual(assembler.build(), self.data)
        self.assertEqual(assembler.build(), assembler.build())

    def test_reference_resolution(self):
        self.assertEqual(GATE.validate_refs(self.data), [])

    def test_bounded_document(self):
        for key, value in [('prototype_version', '1.0.0'), ('status', 'admitted'),
                           ('document_type', 'catalogue'), ('recorded_on', '2026-02-30')]:
            with self.subTest(key=key):
                self.reject(lambda d: d.__setitem__(key, value))

    def test_closed_collections_and_unique_ids(self):
        for key in ('arrangements', 'participant_scopes', 'office_eligibilities', 'role_capacities', 'selection_rules'):
            with self.subTest(key=key):
                self.reject(lambda d: d[key].append(copy.deepcopy(d[key][0])))
                self.reject(lambda d: d[key].pop())
                self.reject(lambda d: d[key][1].__setitem__('id', d[key][0]['id']))

    def test_no_sovereign_assignment_or_body_link(self):
        for key, value in [('sovereign_jurisdiction_id', 'AU'), ('sovereign_jurisdiction_id', 'AUS'),
                           ('catalogue_body_id', 'gpb-0001'), ('canonical_entity_id', 'entity-1')]:
            with self.subTest(key=key, value=value):
                self.reject(lambda d: d['arrangements'][0].__setitem__(key, value))

    def test_no_legal_identity_or_lifecycle_inference(self):
        for key, value in [('identity_status', 'accepted'), ('legal_identity_status', 'established'),
                           ('lifecycle_validity_inferred', True)]:
            with self.subTest(key=key):
                self.reject(lambda d: d['arrangements'][1].__setitem__(key, value))

    def test_council_authority_cannot_be_merged(self):
        self.reject(lambda d: d['arrangements'][1].__setitem__('label', 'Murray–Darling Basin Authority'))

    def test_scopes_preserve_basis_and_no_roster(self):
        for key, value in [('basis_kind', 'source_enumerated_contracting_governments_in_dated_edition'),
            ('current_roster_claimed', True), ('national_denominator', True),
            ('government_identity_links', ['entity-1']), ('counting_unit', 'occupied_seats')]:
            with self.subTest(key=key):
                self.reject(lambda d: d['participant_scopes'][0].__setitem__(key, value))

    def test_scope_labels_not_new_jurisdiction(self):
        self.reject(lambda d: d['participant_scopes'][0]['government_scope_ids'].append('AUS'))
        self.reject(lambda d: d['participant_scopes'][1]['government_scope_ids'].append('JOINT'))
        self.reject(lambda d: d['participant_scopes'][0]['government_scope_ids'].pop())

    def test_participant_scope_not_extraction_universe(self):
        self.reject(lambda d: d['participant_scopes'][0].__setitem__('source_universe_relation', 'participant_census'))
        self.reject(lambda d: d['source_universes'][0].__setitem__('expected_occurrences', 9))

    def test_cross_context_foreign_keys(self):
        for collection, key, value in [('role_capacities', 'arrangement_ref', 'ja-arrangement-2'),
            ('role_capacities', 'office_eligibility_ref', 'ja-office-3'),
            ('role_capacities', 'selection_rule_ref', 'ja-rule-4'),
            ('selection_rules', 'office_eligibility_ref', 'ja-office-2'),
            ('participant_scopes', 'arrangement_ref', 'ja-arrangement-2')]:
            with self.subTest(collection=collection, key=key):
                self.reject(lambda d: d[collection][0].__setitem__(key, value))

    def test_no_office_resolution_from_title(self):
        for key, value in [('candidate_references', ['gpo-0001']), ('accepted_reference', 'gpo-0001'),
                           ('resolution_status', 'accepted'), ('record_layer', 'identifiable_position')]:
            with self.subTest(key=key):
                self.reject(lambda d: d['office_eligibilities'][0].__setitem__(key, value))

    def test_office_eligibility_not_portfolio_assignment(self):
        self.reject(lambda d: d['office_eligibilities'][3].__setitem__('eligibility_expression', 'Any water portfolio minister automatically qualifies.'))

    def test_chair_and_member_overlap(self):
        for key, value in [('may_overlap_other_capacity', False), ('chair_excluded_from_membership', True),
                           ('independent_post_count', 1), ('qualification', 'Another independently occupied post.')]:
            with self.subTest(key=key):
                self.reject(lambda d: d['role_capacities'][2]['overlap'].__setitem__(key, value))

    def test_role_class_not_numeric_seats(self):
        self.reject(lambda d: d['role_capacities'][1].__setitem__('numeric_capacity', 8))
        self.reject(lambda d: d['role_capacities'][1].__setitem__('record_layer', 'occupied_posts'))
        self.reject(lambda d: d['role_capacities'][1].__setitem__('source_selection_unit', 'one_person'))

    def test_role_dates_and_currentness_unknown(self):
        for key, value in [('valid_from', '2025-07-01'), ('valid_to', '2026-10-12'), ('current_status', 'current')]:
            with self.subTest(key=key):
                self.reject(lambda d: d['role_capacities'][2].__setitem__(key, value))

    def test_case_holds_not_released(self):
        for key, value in [('admission_status', 'admitted'), ('case_admitted', True),
                           ('admission_approval_actor', 'user'), ('catalogue_position_id', 'gpo-0676')]:
            with self.subTest(key=key):
                self.reject(lambda d: d['role_capacities'][0].__setitem__(key, value))
        self.reject(lambda d: d['retained_holds'].pop())

    def test_rule_is_not_assignment(self):
        for key, value in [('actual_assignment_asserted', True), ('qualifying_assignment_evidence', ['ji-s03'])]:
            with self.subTest(key=key):
                self.reject(lambda d: d['selection_rules'][3].__setitem__(key, value))

    def test_written_appointment_rule_preserved(self):
        self.reject(lambda d: d['selection_rules'][3].__setitem__('kind', 'office_linked_rule'))
        self.reject(lambda d: d['selection_rules'][3].__setitem__('description', 'All current water ministers are automatically members.'))

    def test_basin_chair_rule_dependency(self):
        for value in (None, 'ja-rule-1', 'ja-rule-3', 'ja-rule-99'):
            with self.subTest(value=value):
                self.reject(lambda d: d['selection_rules'][2].__setitem__('depends_on_rule', value))
        self.reject(lambda d: d['selection_rules'][3].__setitem__('depends_on_rule', 'ja-rule-3'))

    def test_no_inferred_rule_effectivity(self):
        for key, value in [('rule_effect_status', 'current'), ('rule_effect_from', '2025-07-01'),
                           ('rule_effect_to', '2026-10-12')]:
            with self.subTest(key=key):
                self.reject(lambda d: d['selection_rules'][2].__setitem__(key, value))

    def test_no_holder_or_attendance_claims(self):
        for key in ('holder_name', 'acting_assignment', 'attendance', 'standing_membership'):
            with self.subTest(key=key):
                self.reject(lambda d: d['role_capacities'][0].__setitem__(key, 'not authorized'))

    def test_no_assignment_identity_or_membership_edges(self):
        for key in ('actual_assignments', 'accepted_underlying_office_links', 'government_membership_edges'):
            with self.subTest(key=key):
                self.reject(lambda d: d[key].append({'id': 'unapproved'}))

    def test_source_metadata_is_frozen(self):
        for key, value in [('observed_on', '2026-10-13'), ('source_updated_date', '2026-10-12'),
                           ('limits', 'Current law certified.')]:
            with self.subTest(key=key):
                self.reject(lambda d: d['sources'][2].__setitem__(key, value))
        self.reject(lambda d: d['sources'].pop())

    def test_directory_discrepancy_dates_not_suppressed(self):
        self.reject(lambda d: d['sources'][3]['date_observations'].clear())
        self.reject(lambda d: d['arrangements'][1]['evidence'].pop())

    def test_source_universe_boundary_and_unknown_completeness(self):
        for key, value in [('institutional_completeness', 'complete'), ('national_denominator', True),
                           ('extraction_scope', 'All governments, seats and holders'), ('jurisdiction_id', 'AU')]:
            with self.subTest(key=key):
                self.reject(lambda d: d['source_universes'][0].__setitem__(key, value))

    def test_provenance_hash_and_pointer(self):
        self.reject(lambda d: d['role_capacities'][0]['origin_ref'].__setitem__('sha256', '0' * 64))
        self.reject(lambda d: d['role_capacities'][0]['origin_ref'].__setitem__('pointer', '/proposals/1'))
        self.reject(lambda d: d['role_capacities'][0]['origin_ref'].__setitem__('pointer', '/proposals/999'))

    def test_reference_path_and_pointer_guards(self):
        for path in ('/etc/passwd', '../escape.json', 'power-map/../../escape.json'):
            with self.subTest(path=path):
                self.assertTrue(GATE.validate_refs(dict(path=path, sha256='0' * 64, pointer='')))
        for value in ('/a/01', '/a/-1', '/a/~2'):
            with self.subTest(value=value), self.assertRaises((ValueError, KeyError)):
                GATE.pointer({'a': [1]}, value)

    def test_wrong_source_or_evidence_locator(self):
        self.reject(lambda d: d['role_capacities'][0]['evidence'].__setitem__('source_id', 'ji-s03'))
        self.reject(lambda d: d['role_capacities'][0]['evidence'].__setitem__('locator', 'No specific locator'))
        self.reject(lambda d: d['participant_scopes'][1]['evidence'].__setitem__('locator', 'Clause 8 role fragments only'))

    def test_nonadditive_counts(self):
        for key, value in [('arrangement_descriptions', 3), ('held_role_class_descriptions', 8),
            ('independently_occupied_posts', 4), ('additive_grand_total', 16), ('actual_assignments', False),
            ('new_coverage_cells', 9), ('new_catalogue_records', 4)]:
            with self.subTest(key=key):
                self.reject(lambda d: d['counts'].__setitem__(key, value))

    def test_scope_boundaries_cannot_expand(self):
        for key, value in [('catalogue_changed', True), ('current_law_certified', True),
            ('mcp_deployment', True), ('new_source_reads_claimed', 1), ('holders_included', True),
            ('database_writes', True), ('authority_edges_added', 1), ('holds_released', ['JI1'])]:
            with self.subTest(key=key):
                self.reject(lambda d: d['boundaries'].__setitem__(key, value))

    def test_semantics_independent_of_reproduction(self):
        data = copy.deepcopy(self.data)
        data['participant_scopes'][0]['basis'] = 'Unsupported replacement claim'
        with patch.object(GATE, 'load_module', return_value=SimpleNamespace(build=lambda:data)):
            errors = GATE.validate_data(data)
        self.assertTrue(any('scope:frozen-claim' in e for e in errors), errors)
        self.assertNotIn('data:deterministic-reproduction', errors)

    def test_application_positive(self):
        self.assertEqual(GATE.validate_application(), [])

    def test_approval_literal_and_actor(self):
        for key, value in [('approval_actor', 'assistant'), ('user_instruction', 'Everything approved'),
                           ('implementation_authorized', False)]:
            with self.subTest(key=key):
                self.reject_application(lambda a: a.__setitem__(key, value))
        self.reject_application(lambda a: a['recommendation_actor'].__setitem__('human_review_claimed', True))

    def test_approval_decisions_and_limits(self):
        self.reject_application(lambda a: a['approved_design_decisions'].pop())
        self.reject_application(lambda a: a['continued_case_holds'].clear())
        self.reject_application(lambda a: a['boundaries'].__setitem__('case_admissions_approved', ['JI1']))
        self.reject_application(lambda a: a['boundaries'].__setitem__('future_migration_authorized', True))

    def test_ledger_decision_identity_and_frozen_recommendation(self):
        self.reject_application(lambda d: d['decisions'].pop(), 'ledger')
        self.reject_application(lambda d: d['decisions'][1].__setitem__('decision_id', 'JM1'), 'ledger')
        self.reject_application(lambda d: d['decisions'][0].__setitem__('accepted_recommendation', 'Admit all cases'), 'ledger')
        self.reject_application(lambda d: d['decisions'][0]['design_ref'].__setitem__('pointer', '/decisions/1'), 'ledger')

    def test_ledger_implementation_not_case_admission(self):
        self.reject_application(lambda d: d['decisions'][0].__setitem__('case_admission_authorized', True), 'ledger')
        self.reject_application(lambda d: d['case_dispositions'][0].__setitem__('catalogue_record_created', True), 'ledger')
        self.reject_application(lambda d: d['case_dispositions'][0].__setitem__('catalogue_record_created', 0), 'ledger')
        self.reject_application(lambda d: d.__setitem__('frozen_design_unchanged', False), 'ledger')
        self.reject_application(lambda d: d['retained_holds'].pop(), 'ledger')

    def test_ledger_artifact_paths_closed(self):
        self.reject_application(lambda d: d['decisions'][0]['implementation_artifacts'].append('../../other.py'), 'ledger')

    def test_preservation(self):
        result = GATE.preservation()
        self.assertTrue(result['ok'], result['errors'])
        self.assertEqual(result['counts'], dict(prior_package_files=504, receipts=35,
            canonical_files=5, receipt_file_references=469))

    def test_preservation_closed_inventory(self):
        for key in ('prior_package_files', 'receipts', 'canonical_files'):
            baseline = copy.deepcopy(self.baseline)
            baseline[key].pop()
            with self.subTest(key=key):
                self.assertFalse(GATE.preservation(baseline, check_files=False)['ok'])
        baseline = copy.deepcopy(self.baseline)
        baseline['prior_package_files'][0]['sha256'] = '0' * 64
        self.assertFalse(GATE.preservation(baseline, check_files=False)['ok'])

    def test_input_seals_fail_closed(self):
        self.assertEqual(GATE.input_seals(), [])
        with patch.object(GATE, 'INPUT_HASHES', {}):
            self.assertIn('inputs:complete-seals-required', GATE.input_seals())
            self.assertTrue(GATE.validate_data())
        hashes = dict(GATE.INPUT_HASHES, **{'schema.json':'0' * 64})
        with patch.object(GATE, 'INPUT_HASHES', hashes):
            self.assertEqual(GATE.validate_data(self.data), ['input:file-seal:schema.json'])
        hashes = dict(GATE.INPUT_HASHES, **{'sidecar.json':'0' * 64})
        with patch.object(GATE, 'INPUT_HASHES', hashes):
            self.assertEqual(GATE.validate_data(), ['input:file-seal:sidecar.json'])

    def test_fast_gate_does_not_run_parent_or_preservation(self):
        with (patch.object(GATE, 'parent_gate', side_effect=AssertionError('not fast')),
              patch.object(GATE, 'preservation', side_effect=AssertionError('not fast'))):
            self.assertEqual(GATE.validate_data(), [])

    def test_fast_gate_approval_provenance_sealed(self):
        for name in ('approval.json', 'application-ledger.json'):
            for bad_hash in (None, '0' * 64):
                hashes = dict(GATE.INPUT_HASHES)
                if bad_hash is None:
                    del hashes[name]
                else:
                    hashes[name] = bad_hash
                with self.subTest(name=name, missing=bad_hash is None), patch.object(GATE, 'INPUT_HASHES', hashes):
                    self.assertEqual(GATE.validate_data(self.data), ['input:file-seal:' + name])

    def test_external_schema_refs_never_resolved(self):
        bad = dict(self.schema, **{'$ref':'https://example.invalid/untrusted.json'})
        original_read = GATE.read
        with patch.object(GATE, 'read', side_effect=lambda path: bad if Path(path).name == 'schema.json' else original_read(path)):
            self.assertEqual(GATE.validate_data(self.data, check_seals=False), ['schema:local-references-only'])

    def test_full_release_gate(self):
        result = GATE.validate_release()
        self.assertTrue(result['ok'], result['errors'])
        self.assertTrue(result['checks']['parent_design']['ok'])
        self.assertEqual(result['summary']['coverage_cells_unchanged'], 480)


if __name__ == '__main__':
    unittest.main()
