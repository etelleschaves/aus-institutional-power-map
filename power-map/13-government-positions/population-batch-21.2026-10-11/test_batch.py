"""Positive, preservation and mutation tests for the bounded PS1–PS4 application."""
import copy
import unittest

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
        cls.catalog = gate.read(gate.HERE / 'catalog.json')
        cls.additions = gate.read(gate.HERE / 'additions.json')
        cls.approval = gate.read(gate.HERE / 'approval.json')
        cls.ledger = gate.read(gate.HERE / 'application-ledger.json')
        cls.adapters = gate.read(gate.HERE / 'source-adapters.json')
        cls.baseline = gate.read(gate.HERE / 'preservation-baseline.json')
        cls.documents = gate.research()

    def test_full_release_including_parent_and_frozen_review(self):
        result = gate.validate_release()
        self.assertTrue(result['ok'], result['errors'])
        self.assertTrue(result['checks']['parent_batch20']['ok'])
        self.assertTrue(result['checks']['frozen_political_staff_review']['ok'])

    def test_catalogue_positive(self):
        self.assertEqual([], gate.validate_catalog(check_parent=False))

    def test_application_positive(self):
        self.assertEqual([], gate.validate_application(self.approval, self.ledger, self.additions, self.documents))

    def test_adapter_positive(self):
        self.assertEqual([], gate.validate_adapters(self.adapters, self.documents))

    def test_preservation_positive(self):
        self.assertEqual({'prior_package_files': 441, 'receipts': 29, 'canonical_files': 5}, gate.preservation()['counts'])
        self.assertTrue(gate.preservation()['ok'])

    def test_summary_counts(self):
        result = gate.summary()
        self.assertEqual([result[k] for k in ('descriptions', 'contexts', 'sources', 'role_templates',
                                            'used_role_templates', 'mechanically_represented_families')],
                         [665, 273, 671, 217, 99, 17])
        self.assertEqual(result['coverage'], {'sampled': 100, 'not_surveyed': 372, 'route_only': 8})

    def test_approval_cannot_rewrite_frozen_recommendation(self):
        recommendations = self.documents['recommendations.json']
        self.assertEqual('pending_user_review', recommendations['status'])
        self.assertIsNone(recommendations['approval_actor'])
        self.assertTrue(all(not p['applied'] for p in recommendations['proposals']))

    def test_compound_opposition_description_is_unsplit(self):
        row = self.additions['positions'][1]
        self.assertEqual('Chief of Staff and Principal Adviser', row['title'])
        self.assertEqual('gpb-0272', row['body_id'])
        self.assertIn('retrospective', row['limitations'])
        self.assertIn('earlier opposition', row['limitations'])
        self.assertIsNone(row['valid_from'])

    def test_different_electorate_sources_have_separate_universes(self):
        universes = self.ledger['source_universe_reconciliation']['universes']
        self.assertEqual(['ps-s03'], universes[2]['source_ids'])
        self.assertEqual(['ps-s04'], universes[3]['source_ids'])
        self.assertEqual(universes[2]['body_id'], universes[3]['body_id'])

    def test_all_inherited_content_is_unchanged(self):
        parent = gate.read(gate.PARENT / 'catalog.json')
        for key in ('positions', 'sources', 'bodies'):
            self.assertEqual(parent[key], self.catalog[key][:len(parent[key])])
        for key in ('families', 'role_types', 'jurisdictions', 'domains', 'protected_files'):
            self.assertEqual(parent[key], self.catalog[key])

    def test_dates_are_never_validity_dates(self):
        self.assertEqual(['advertisement_closing', 'publication_date', 'advertisement_closing', 'advertisement_closing'],
                         [a['date_observations'][0]['kind'] for a in self.adapters['adapters']])
        self.assertTrue(all(p['valid_from'] is None and p['valid_to'] is None for p in self.additions['positions']))

    def test_template_and_grade_are_not_extra_positions(self):
        self.assertEqual(4, len(self.additions['positions']))
        self.assertEqual([], self.additions['role_types'])
        self.assertEqual(['Adviser 3', None, 'EOA', 'EOB'], [d['classification_qualifier'] for d in self.ledger['decisions']])

    def test_no_new_holder_keys(self):
        self.assertTrue(all('holder' not in p for p in self.additions['positions']))
        self.assertTrue(all(d['record_guards']['holder'] is None for d in self.ledger['decisions']))

    def test_json_pointer_root_is_valid(self):
        self.assertEqual([], gate.validate_refs(gate.frozen_ref('source-universes.json', '')))

    def test_coverage_status_change_rejected(self):
        catalog = copy.deepcopy(self.catalog)
        next(c for c in catalog['coverage'] if (c['jurisdiction_id'], c['domain']) == ('AU', 'political_executive'))['status'] = 'not_surveyed'
        self.assertIn('coverage:exact-append-only-one-cell', gate.validate_catalog(catalog, check_parent=False, check_files=False))

    def test_nonexecutive_coverage_expansion_rejected(self):
        catalog = copy.deepcopy(self.catalog)
        catalog['coverage'][0]['record_ids'].append('gpo-0662')
        self.assertIn('coverage:exact-append-only-one-cell', gate.validate_catalog(catalog, check_parent=False, check_files=False))

    def test_new_extra_position_rejected(self):
        catalog = copy.deepcopy(self.catalog)
        catalog['positions'].append(copy.deepcopy(catalog['positions'][-1]))
        self.assertIn('catalogue:count:positions', gate.validate_catalog(catalog, check_parent=False, check_files=False))

    def test_source_deep_link_change_rejected(self):
        additions = changed(self.additions, ('sources', 0, 'url'), 'https://www.pwss.gov.au/')
        catalog = changed(self.catalog, ('sources', 667, 'url'), 'https://www.pwss.gov.au/')
        self.assertIn('source:ps-s01:url', gate.validate_catalog(catalog, additions=additions, check_parent=False, check_files=False))

    def test_malformed_application_reference_fails_without_crash(self):
        ledger = changed(self.ledger, ('decisions', 0, 'recommendation_ref'), None)
        self.assertTrue(gate.validate_catalog(ledger=ledger, check_parent=False, check_files=False))

    def test_input_object_seal(self):
        ledger = changed(self.ledger, ('coverage_note',), 'Altered statement')
        errors = gate.validate_catalog(ledger=ledger, check_parent=False)
        self.assertIn('input:supplied-object-seal:application-ledger.json', errors)

    def test_missing_preserved_package_file_rejected(self):
        baseline = copy.deepcopy(self.baseline)
        baseline['prior_package_files'].pop()
        self.assertFalse(gate.preservation(baseline, check_files=False)['ok'])

    def test_prior_receipt_hash_mutation_rejected(self):
        baseline = changed(self.baseline, ('receipts', 0, 'sha256'), '0' * 64)
        self.assertFalse(gate.preservation(baseline, check_files=False)['ok'])

    def test_prior_canonical_hash_mutation_rejected(self):
        baseline = changed(self.baseline, ('canonical_files', 0, 'sha256'), '0' * 64)
        self.assertFalse(gate.preservation(baseline, check_files=False)['ok'])

    def test_manifest_hash_mutation_rejected(self):
        manifest = gate.read(gate.HERE / 'batch-manifest.json')
        manifest['dependencies'][0]['sha256'] = '0' * 64
        self.assertTrue(gate.validate_manifest(manifest))

    def test_manifest_missing_dependency_rejected(self):
        manifest = gate.read(gate.HERE / 'batch-manifest.json')
        manifest['dependencies'].pop()
        self.assertIn('manifest:dependency-set', gate.validate_manifest(manifest))

    def test_manifest_duplicate_dependency_rejected(self):
        manifest = gate.read(gate.HERE / 'batch-manifest.json')
        manifest['dependencies'].append(manifest['dependencies'][0])
        self.assertIn('manifest:dependency-set', gate.validate_manifest(manifest))


def application_test(which, path, value):
    def test(self):
        approval = changed(self.approval, path, value) if which == 'approval' else self.approval
        ledger = changed(self.ledger, path, value) if which == 'ledger' else self.ledger
        self.assertTrue(gate.validate_application(approval, ledger, self.additions, self.documents))
    return test


for name, which, path, value in [
    ('approval_actor', 'approval', ('approval_actor',), 'assistant'),
    ('approval_instruction', 'approval', ('user_instruction',), 'PS1 approved'),
    ('approval_partial', 'approval', ('approved_decisions',), ['PS1']),
    ('approval_holds', 'approval', ('retained_holds',), []),
    ('ledger_holds', 'ledger', ('retained_holds',), []),
    ('ledger_human_review', 'ledger', ('recommendation_actor', 'human_review_claimed'), True),
    ('ledger_wrong_title', 'ledger', ('decisions', 0, 'title'), 'Media Adviser'),
    ('ledger_wrong_context', 'ledger', ('decisions', 1, 'body_id'), 'gpb-0271'),
    ('ledger_opposition_current', 'ledger', ('decisions', 1, 'description_kind'), 'current_establishment'),
    ('ledger_missing_grade', 'ledger', ('decisions', 2, 'classification_qualifier'), None),
    ('ledger_wrong_template', 'ledger', ('decisions', 3, 'role_type_id'), 'private_secretary'),
    ('ledger_new_facet', 'ledger', ('decisions', 0, 'function_facets'), ['administration']),
    ('ledger_holder', 'ledger', ('decisions', 0, 'record_guards', 'holder'), 'Invented person'),
    ('ledger_currentness', 'ledger', ('decisions', 0, 'record_guards', 'current_status'), 'current'),
    ('ledger_validity', 'ledger', ('decisions', 1, 'record_guards', 'valid_from'), '2008-10-10'),
    ('ledger_capacity', 'ledger', ('decisions', 2, 'record_guards', 'capacity'), 1),
    ('ledger_context_identity', 'ledger', ('contexts', 0, 'identity_status'), 'confirmed'),
    ('ledger_context_full_inventory', 'ledger', ('contexts', 0, 'accepted_scope'), 'Full office establishment'),
    ('ledger_primary_id', 'ledger', ('decisions', 0, 'evidence', 0, 'catalogue_source_id'), 'b21-ps-s09'),
    ('ledger_generic_as_existence', 'ledger', ('decisions', 1, 'evidence', 1, 'role'), 'primary_description_evidence'),
    ('ledger_generic_import', 'ledger', ('decisions', 2, 'evidence', 1, 'catalogue_source_id'), 'b21-ps-s07'),
    ('ledger_wrong_date_kind', 'ledger', ('decisions', 0, 'date_observations', 0, 'kind'), 'publication_date'),
    ('ledger_wrong_date_value', 'ledger', ('decisions', 3, 'date_observations', 0, 'value'), '2026-10-11'),
    ('ledger_duplicate_counted', 'ledger', ('source_universe_reconciliation', 'occurrences', 1, 'application'), 'admitted_once'),
    ('ledger_duplicate_misassigned', 'ledger', ('source_universe_reconciliation', 'occurrences', 1, 'position_id'), 'gpo-0663'),
    ('ledger_universe_merge', 'ledger', ('source_universe_reconciliation', 'universes', 2, 'source_ids'), ['ps-s03', 'ps-s04']),
    ('ledger_count_inflation', 'ledger', ('source_universe_reconciliation', 'counts', 'admitted_descriptions'), 7),
]:
    setattr(BatchTests, 'test_reject_' + name, application_test(which, path, value))

for name, value in [('new_role_templates', 1), ('new_institutional_contexts', 4), ('holders_included', True),
                    ('aliases_approved', ['alias']), ('identity_cases_decided', 1), ('authority_edges_added', 1),
                    ('canonical_import', True), ('database_writes', True), ('outreach', 'permitted'),
                    ('mcp_deployment', True), ('new_source_reads_claimed', 1), ('prior_packages_unchanged', False)]:
    setattr(BatchTests, 'test_reject_boundary_' + name, application_test('approval', ('boundaries', name), value))


def adapter_test(path, value):
    def test(self):
        self.assertTrue(gate.validate_adapters(changed(self.adapters, path, value), self.documents))
    return test


for name, path, value in [
    ('retrieval', ('new_retrievals_claimed',), 1),
    ('read', ('adapters', 0, 'new_read_claimed'), True),
    ('attachment', ('adapters', 0, 'new_attachment_inspection_claimed'), True),
    ('archived', ('adapters', 0, 'source_binary_archived'), True),
    ('date_kind', ('adapters', 0, 'date_observations', 0, 'kind'), 'publication_date'),
    ('date_value', ('adapters', 1, 'date_observations', 0, 'value'), '2026-10-11'),
    ('validity', ('adapters', 1, 'dates_establish_position_validity'), True),
    ('verbatim_title', ('adapters', 0, 'title_label_kind'), 'verbatim_page_title'),
    ('role_grade', ('adapters', 2, 'classification_qualifier'), 'EOB'),
    ('generic_existence', ('adapters', 1, 'supplementary_refs', 0, 'claim_scope'), 'existence_and_label_only'),
    ('read_attachment', ('unread_attachments', 0, 'status'), 'read'),
    ('missing_controls', ('controls_not_projected',), []),
]:
    setattr(BatchTests, 'test_reject_adapter_' + name, adapter_test(path, value))


def reference_test(ref):
    def test(self):
        self.assertTrue(gate.validate_refs(ref))
    return test


for name, ref in [
    ('external_path', {'file': '/etc/passwd', 'sha256': '0' * 64}),
    ('escape_path', {'file': '../../../../../../etc/passwd', 'sha256': '0' * 64}),
    ('null_path', {'file': None, 'sha256': '0' * 64}),
    ('null_pointer', {**gate.frozen_ref('sources.json'), 'pointer': None}),
    ('negative_index', gate.frozen_ref('sources.json', '/observations/-1')),
    ('missing_pointer', gate.frozen_ref('sources.json', '/no-such-field')),
    ('pointer_scalar', gate.frozen_ref('sources.json', '/observations/0/id/no-field')),
    ('invalid_hash', {**gate.frozen_ref('sources.json'), 'sha256': '0' * 64}),
]:
    setattr(BatchTests, 'test_reject_reference_' + name, reference_test(ref))


def position_test(field, value):
    def test(self):
        additions = changed(self.additions, ('positions', 0, field), value)
        catalog = changed(self.catalog, ('positions', 661, field), value)
        errors = gate.validate_catalog(catalog, additions=additions, check_parent=False, check_files=False)
        self.assertTrue(errors)
        self.assertTrue(any('position:PS1:' + field in e or e.startswith('schema:') for e in errors), errors)
    return test


for field, value in [('title', 'Chief of Staff'), ('body_id', 'gpb-0272'), ('position_form', 'office'),
                     ('function_facets', ['administration']), ('review_status', 'verified'),
                     ('identity_status', 'confirmed'), ('valid_from', '2026-07-26'),
                     ('current_status', 'current'), ('vacancy_status', 'vacant'), ('capacity', 1),
                     ('role_type_ids', ['private_secretary']), ('canonical_entity_id', 'entity-1')]:
    setattr(BatchTests, 'test_reject_position_' + field, position_test(field, value))


if __name__ == '__main__':
    unittest.main()
