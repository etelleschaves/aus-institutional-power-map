"""Focused positive and mutation tests for four holds plus three admissions."""
import copy
import unittest
from pathlib import Path
from unittest.mock import patch

import validate_batch as gate


def changed(document, path, value):
    result = copy.deepcopy(document)
    target = result
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    return result


class BatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for key, filename in [('catalog', 'catalog.json'), ('additions', 'additions.json'),
                ('approval', 'approval.json'), ('ledger', 'application-ledger.json'),
                ('adapters', 'source-adapters.json'), ('baseline', 'preservation-baseline.json')]:
            setattr(cls, key, gate.read(gate.HERE / filename))
        cls.documents = gate.research()

    def application(self, approval=None, ledger=None, additions=None):
        return gate.validate_application(self.approval if approval is None else approval,
            self.ledger if ledger is None else ledger, self.additions if additions is None else additions,
            self.documents)

    def test_full_release_including_parent_and_frozen_review(self):
        result = gate.validate_release()
        self.assertTrue(result['ok'], result['errors'])
        self.assertTrue(result['checks']['parent_batch22']['ok'])
        self.assertTrue(result['checks']['frozen_joint_inquiry_review']['ok'])

    def test_semantic_application_and_adapters_positive(self):
        self.assertEqual([], self.application())
        self.assertEqual([], gate.validate_adapters(self.adapters, self.documents))

    def test_preservation_positive(self):
        result = gate.preservation()
        self.assertTrue(result['ok'], result['errors'])
        self.assertEqual(dict(prior_package_files=485, receipts=33, canonical_files=5), result['counts'])

    def test_summary_counts(self):
        result = gate.summary()
        self.assertEqual([675, 617, 58, 279, 686, 217, 107, 19], [result[k] for k in
            ('descriptions', 'identifiable_descriptions', 'pools', 'contexts', 'sources',
             'role_templates', 'used_role_templates', 'mechanically_represented_families')])
        self.assertEqual({'sampled': 101, 'not_surveyed': 371, 'route_only': 8}, result['coverage'])
        self.assertEqual({'html_read': 551, 'pdf_read': 7, 'unavailable': 112, 'discovery_only': 16}, result['sources_by_access'])

    def test_four_applied_hold_outcomes_are_not_catalogue_records(self):
        for decision in self.ledger['decisions'][:4]:
            self.assertTrue(decision['decision_applied'])
            self.assertFalse(decision['catalogue_record_created'])
            self.assertIsNone(decision['new_position_id'])
            self.assertIsNone(decision['body_id'])
            self.assertIsNone(decision['record_kind'])
            self.assertIsNone(decision['position_form'])
            self.assertTrue(all(e['catalogue_source_id'] is None for e in decision['evidence']))

    def test_only_three_exact_inquiry_descriptions(self):
        proposals = self.documents['recommendations.json']['proposals'][4:]
        self.assertEqual(gate.POSITION_IDS, [p['id'] for p in self.additions['positions']])
        for actual, proposal in zip(self.additions['positions'], proposals):
            self.assertEqual(proposal['title'], actual['title'])
            self.assertEqual([proposal['role_type_id']], actual['role_type_ids'])
            self.assertEqual(proposal['locator'], actual['evidence'][0]['locator'])
        self.assertEqual([], self.additions['role_types'])

    def test_member_occurrences_reconcile_to_one_pool_without_capacity(self):
        pool = self.additions['positions'][2]
        self.assertEqual(('position_pool', 'aggregate'), (pool['record_kind'], pool['position_form']))
        self.assertIsNone(pool['capacity'])
        self.assertIn('Not a legal exclusion of chair membership', pool['pool_boundary'])
        rows = self.ledger['occurrence_applications'][-2:]
        self.assertEqual(['gpo-0675'] * 2, [r['resolved_position_id'] for r in rows])
        self.assertEqual([True, False], [r['catalogue_record_created'] for r in rows])
        self.assertEqual('reconciled_repeated_member_class', rows[1]['application_disposition'])

    def test_four_sources_two_primary_two_lifecycle(self):
        self.assertEqual(gate.SOURCE_IDS, [s['id'] for s in self.additions['sources']])
        self.assertEqual([True, False, True, False], [a['position_existence_evidence'] for a in self.adapters['adapters']])
        self.assertEqual(['ji-s01', 'ji-s02', 'ji-s03', 'ji-s08'], [s['research_source_id'] for s in self.adapters['controls_not_projected']])
        for position in self.additions['positions']:
            self.assertEqual(1, len(position['evidence']))
            self.assertIn(position['evidence'][0]['source_id'], gate.PRIMARY_SOURCE_IDS)

    def test_typed_dates_preserved_without_validity_inference(self):
        dates = self.adapters['adapters'][3]['date_observations']
        self.assertEqual(['original_report_deadline', 'planned_inquiry_work_completion', 'extended_report_delivery_deadline'], [d['kind'] for d in dates])
        self.assertEqual('month', dates[0]['precision'])
        for position in self.additions['positions']:
            self.assertIsNone(position['valid_from'])
            self.assertIsNone(position['valid_to'])
            self.assertEqual(['unknown'], position['function_facets'])
        self.assertEqual(7, len(self.ledger['decisions'][4]['date_observations']))
        self.assertEqual(4, len(self.ledger['decisions'][5]['date_observations']))

    def test_all_inherited_content_and_480_cells_preserved(self):
        parent = gate.read(gate.PARENT / 'catalog.json')
        for key in ('positions', 'sources', 'bodies'):
            self.assertEqual(parent[key], self.catalog[key][:len(parent[key])])
        for key in parent.keys() - {'positions', 'sources', 'bodies', 'coverage', 'created_on'}:
            self.assertEqual(parent[key], self.catalog[key])
        self.assertEqual(480, len(self.catalog['coverage']))
        for old, new in zip(parent['coverage'], self.catalog['coverage']):
            if (old['jurisdiction_id'], old['domain']) == ('AU', 'boards'):
                expected = copy.deepcopy(old)
                expected['record_ids'].extend(gate.POSITION_IDS)
                expected['source_ids'].extend(gate.PRIMARY_SOURCE_IDS)
                self.assertEqual(expected, new)
                self.assertIsNone(new['denominator'])
                self.assertIsNone(new['completion_percentage'])
            else:
                self.assertEqual(old, new)

    def test_frozen_review_remains_historically_pending(self):
        data = self.documents['recommendations.json']
        self.assertEqual('pending_user_review', data['status'])
        self.assertIsNone(data['approval_actor'])
        self.assertTrue(all(not p['applied'] and p['proposed_position_id'] is None for p in data['proposals']))

    def test_all_approval_boundaries_guarded(self):
        for key in gate.BOUNDARIES:
            with self.subTest(key=key):
                self.assertTrue(self.application(approval=changed(self.approval, ('boundaries', key), 'changed')))

    def test_all_held_outcomes_are_atomic(self):
        for i in range(4):
            for field, value in [('decision', 'admit_source_description'), ('new_position_id', 'gpo-0673'),
                                 ('catalogue_record_created', True), ('body_id', 'gpb-0278'),
                                 ('record_kind', 'identifiable_position'), ('position_form', 'office')]:
                with self.subTest(row=i, field=field):
                    self.assertTrue(self.application(ledger=changed(self.ledger, ('decisions', i, field), value)))

    def test_all_record_guards_guarded(self):
        for field in self.ledger['decisions'][6]['record_guards']:
            with self.subTest(field=field):
                self.assertTrue(self.application(ledger=changed(self.ledger, ('decisions', 6, 'record_guards', field), 'changed')))

    def test_all_date_observations_guarded(self):
        for i, adapter in enumerate(self.adapters['adapters']):
            for j in range(len(adapter['date_observations'])):
                with self.subTest(source=i, date=j):
                    data = changed(self.adapters, ('adapters', i, 'date_observations', j, 'role_validity_inferred'), True)
                    self.assertTrue(gate.validate_adapters(data, self.documents))

    def test_missing_or_duplicate_decision_rejected(self):
        for rows in (self.ledger['decisions'][:-1], self.ledger['decisions'] + [self.ledger['decisions'][-1]]):
            self.assertTrue(self.application(ledger=changed(self.ledger, ('decisions',), rows)))

    def test_malformed_application_and_adapters_fail_without_crash(self):
        self.assertTrue(gate.validate_application(None, self.ledger, self.additions))
        for value in (None, [], 'bad'):
            self.assertTrue(gate.validate_adapters(value))
        self.assertTrue(self.application(ledger=changed(self.ledger, ('decisions', 0), None)))

    def test_malformed_references_fail_without_crash(self):
        ref = gate.frozen_ref('sources.json', '/observations/0')
        self.assertEqual([], gate.validate_refs(ref))
        for field, value in [('file', '/etc/passwd'), ('file', '../../../../../../etc/passwd'), ('file', None),
                             ('sha256', '0' * 64), ('pointer', '/observations/999'), ('pointer', '/observations/-1'),
                             ('pointer', '/observations/01'), ('pointer', '/observations/~2'), ('pointer', None)]:
            with self.subTest(field=field, value=value):
                self.assertTrue(gate.validate_refs(changed(ref, (field,), value)))

    def test_preservation_omission_rebase_and_bad_paths(self):
        for section in ('prior_package_files', 'receipts', 'canonical_files'):
            with self.subTest(section=section):
                self.assertFalse(gate.preservation(changed(self.baseline, (section,), self.baseline[section][:-1]), check_files=False)['ok'])
                self.assertFalse(gate.preservation(changed(self.baseline, (section, 0, 'sha256'), '0' * 64), check_files=False)['ok'])
        self.assertFalse(gate.preservation(changed(self.baseline, ('canonical_files', 0, 'path'), '/etc/passwd'))['ok'])

    def test_nested_receipt_hash_checked(self):
        original = gate.read
        def changed_receipt(path):
            value = original(path)
            if str(path).endswith('/verification.json') and 'files' in value:
                value['files'][0]['sha256'] = '0' * 64
            return value
        with patch.object(gate, 'read', side_effect=changed_receipt):
            result = gate.preservation()
        self.assertFalse(result['ok'])
        self.assertTrue(any(e.startswith('preservation:nested-reference:') for e in result['errors']))

    def test_extra_file_in_frozen_review_rejected_without_scanning_future_siblings(self):
        inventory = list(gate.RESEARCH.rglob('*'))
        invented = gate.RESEARCH / 'unrecorded.json'
        with patch.object(Path, 'rglob', return_value=iter(inventory + [invented])) as walk, \
                patch.object(Path, 'is_file', return_value=True):
            result = gate.preservation()
        self.assertIn('preservation:research-file-inventory', result['errors'])
        walk.assert_called_once_with('*')

    def test_coordinated_pool_and_catalogue_mutation_rejected(self):
        additions = changed(self.additions, ('positions', 2, 'capacity'), 2)
        catalog = changed(self.catalog, ('positions', 674, 'capacity'), 2)
        result = gate.validate_catalog(catalog, additions=additions, check_parent=False, check_files=False)
        self.assertIn('position:JI7:capacity', result)

    def test_inherited_row_mutation_rejected(self):
        catalog = changed(self.catalog, ('positions', 0, 'title'), 'Changed old title')
        self.assertIn('inheritance:positions', gate.validate_catalog(catalog, check_parent=False, check_files=False))

    def test_coverage_cannot_be_inflated_or_rewritten(self):
        idx = next(i for i, c in enumerate(self.catalog['coverage']) if (c['jurisdiction_id'], c['domain']) == ('AU', 'boards'))
        for path, value in [(('coverage', idx, 'next_action'), 'Entire institution complete'),
                            (('coverage', idx, 'source_ids'), gate.SOURCE_IDS),
                            (('coverage', 0, 'denominator'), 100)]:
            with self.subTest(path=path):
                result = gate.validate_catalog(changed(self.catalog, path, value), check_parent=False, check_files=False)
                self.assertIn('coverage:exact-membership-only-change', result)

    def test_seal_catches_unsupported_free_text_change(self):
        ledger = changed(self.ledger, ('limits',), 'All seven roles are current and occupied')
        result = gate.validate_catalog(ledger=ledger, check_parent=False)
        self.assertIn('input:supplied-object-seal:application-ledger.json', result)

    def test_manifest_dependencies_and_counts_guarded(self):
        manifest = gate.read(gate.HERE / 'batch-manifest.json')
        self.assertEqual([], gate.validate_manifest(manifest))
        for path, value in [(('counts', 'new_descriptions'), 7), (('continuing_holds',), gate.PRIOR_HOLDS),
                            (('dependencies',), manifest['dependencies'][:-1]), (('added_position_ids',), []),
                            (('dependencies', 0, 'sha256'), '0' * 64)]:
            with self.subTest(path=path):
                self.assertTrue(gate.validate_manifest(changed(manifest, path, value)))


def application_mutation(which, path, value):
    def test(self):
        self.assertTrue(self.application(**{which: changed(getattr(self, which), path, value)}))
    return test


for name, which, path, value in [
    ('approval_actor', 'approval', ('approval_actor',), 'P'),
    ('literal_instruction', 'approval', ('user_instruction',), 'All seven admitted'),
    ('all_seven_admitted', 'approval', ('admission_decisions',), gate.DECISIONS),
    ('hold_removed', 'approval', ('joint_admission_holds',), []),
    ('prior_holds_removed', 'ledger', ('retained_prior_holds',), []),
    ('human_review_inferred', 'ledger', ('recommendation_actor', 'human_review_claimed'), True),
    ('joint_jurisdiction_au', 'ledger', ('source_universe_applications', 0, 'jurisdiction_id'), 'AU'),
    ('joint_jurisdiction_aus', 'ledger', ('source_universe_applications', 1, 'jurisdiction_id'), 'AUS'),
    ('joint_sources_projected', 'ledger', ('source_universe_applications', 0, 'catalogue_source_ids'), ['b23-ji-s01']),
    ('pool_boundary_lost', 'ledger', ('decisions', 6, 'pool_boundary'), 'Two seats excluding chair by law'),
    ('pool_as_office', 'ledger', ('decisions', 6, 'position_form'), 'office'),
    ('repeat_created_twice', 'ledger', ('occurrence_applications', 7, 'catalogue_record_created'), True),
    ('repeat_has_other_id', 'ledger', ('occurrence_applications', 7, 'resolved_position_id'), 'gpo-0676'),
    ('hold_occurrence_id', 'ledger', ('occurrence_applications', 0, 'resolved_position_id'), 'gpo-0673'),
    ('primary_changed_to_control', 'ledger', ('decisions', 4, 'evidence', 0, 'catalogue_source_id'), 'b23-ji-s05'),
    ('report_event_as_validity', 'ledger', ('decisions', 4, 'date_observations', 1, 'kind'), 'valid_to'),
    ('deadline_as_completion', 'ledger', ('decisions', 5, 'date_observations', 2, 'kind'), 'actual_inquiry_dissolution'),
    ('edition_currentized', 'ledger', ('source_universe_applications', 1, 'edition'), 'Current law'),
    ('scope_broadened', 'ledger', ('source_universe_applications', 3, 'extraction_scope'), 'Whole institution'),
    ('count_inflation', 'ledger', ('counts', 'new_descriptions'), 7),
    ('model_migration', 'ledger', ('model_safeguards', 'schema_migration_approved'), True),
    ('underlying_office_link', 'ledger', ('model_safeguards', 'underlying_office_links_created'), ['gpo-0002']),
    ('legal_chair_exclusion', 'ledger', ('model_safeguards', 'chair_row_exclusion_is_not_legal_nonmembership'), False),
]:
    setattr(BatchTests, 'test_reject_' + name, application_mutation(which, path, value))


def adapter_mutation(path, value):
    def test(self):
        self.assertTrue(gate.validate_adapters(changed(self.adapters, path, value), self.documents))
    return test


for name, path, value in [
    ('new_read', ('new_source_reads_claimed',), 1),
    ('new_retrieval', ('adapters', 0, 'new_retrieval_claimed'), True),
    ('control_primary', ('adapters', 1, 'position_existence_evidence'), True),
    ('control_role_ids', ('adapters', 1, 'position_ids'), ['gpo-0673']),
    ('date_changed', ('adapters', 0, 'date_observations', 0, 'value'), '2026-10-12'),
    ('month_to_day', ('adapters', 3, 'date_observations', 0, 'precision'), 'day'),
    ('lifecycle_abolition', ('context_projections', 0, 'lifecycle_status'), 'office_abolished'),
    ('lifecycle_validity', ('context_projections', 1, 'dates_establish_position_validity'), True),
    ('context_date_lost', ('context_projections', 0, 'date_observations'), []),
    ('joint_reference_lost', ('controls_not_projected',), []),
    ('failed_route_evidence', ('failed_retrievals_projected_as_sources',), True),
]:
    setattr(BatchTests, 'test_reject_adapter_' + name, adapter_mutation(path, value))


if __name__ == '__main__':
    unittest.main()
