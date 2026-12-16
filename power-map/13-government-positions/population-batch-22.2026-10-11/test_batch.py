"""Positive, preservation and mutation checks for the bounded DP1-DP7 application."""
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
        for key, filename in [('catalog', 'catalog.json'), ('additions', 'additions.json'),
                              ('approval', 'approval.json'), ('ledger', 'application-ledger.json'),
                              ('adapters', 'source-adapters.json'), ('baseline', 'preservation-baseline.json')]:
            setattr(cls, key, gate.read(gate.HERE / filename))
        cls.documents = gate.research()

    def test_full_release_including_parent_and_frozen_review(self):
        result = gate.validate_release()
        self.assertTrue(result['ok'], result['errors'])
        self.assertTrue(result['checks']['parent_batch21']['ok'])
        self.assertTrue(result['checks']['frozen_diplomacy_review']['ok'])

    def test_catalogue_positive(self):
        self.assertEqual([], gate.validate_catalog(check_parent=False))

    def test_application_positive(self):
        self.assertEqual([], gate.validate_application(self.approval, self.ledger, self.additions, self.documents))

    def test_adapter_positive(self):
        self.assertEqual([], gate.validate_adapters(self.adapters, self.documents))

    def test_preservation_positive(self):
        result = gate.preservation()
        self.assertTrue(result['ok'], result['errors'])
        self.assertEqual({'prior_package_files': 463, 'receipts': 31, 'canonical_files': 5}, result['counts'])

    def test_summary_counts(self):
        result = gate.summary()
        self.assertEqual([672, 615, 57, 277, 682, 217, 104, 18], [result[k] for k in
            ('descriptions', 'identifiable_descriptions', 'pools', 'contexts', 'sources',
             'role_templates', 'used_role_templates', 'mechanically_represented_families')])
        self.assertEqual({'sampled': 101, 'not_surveyed': 371, 'route_only': 8}, result['coverage'])
        self.assertEqual({'html_read': 547, 'pdf_read': 7, 'unavailable': 112, 'discovery_only': 16}, result['sources_by_access'])

    def test_frozen_recommendations_remain_historically_pending(self):
        data = self.documents['recommendations.json']
        self.assertEqual('pending_user_review', data['status'])
        self.assertIsNone(data['approval_actor'])
        self.assertTrue(all(not p['applied'] and p['proposed_position_id'] is None for p in data['proposals']))

    def test_exact_seven_titles_and_templates(self):
        for actual, proposed in zip(self.additions['positions'], self.documents['recommendations.json']['proposals']):
            self.assertEqual(proposed['title'], actual['title'])
            self.assertEqual([proposed['role_type_id']], actual['role_type_ids'])
        self.assertEqual(7, len(self.additions['positions']))
        self.assertEqual([], self.additions['role_types'])

    def test_compounds_remain_one_description_each(self):
        self.assertEqual('Permanent Representative and Ambassador to the United Nations', self.additions['positions'][4]['title'])
        self.assertEqual('Deputy Permanent Representative and Ambassador to the United Nations', self.additions['positions'][5]['title'])
        self.assertEqual('Consul-General Los Angeles', self.additions['positions'][6]['title'])

    def test_all_inherited_content_preserved(self):
        parent = gate.read(gate.PARENT / 'catalog.json')
        for key in ('positions', 'sources', 'bodies'):
            self.assertEqual(parent[key], self.catalog[key][:len(parent[key])])
        for key in ('families', 'role_types', 'jurisdictions', 'domains', 'protected_files'):
            self.assertEqual(parent[key], self.catalog[key])

    def test_au_jurisdiction_and_unknown_functions(self):
        for p in self.additions['positions']:
            self.assertEqual('AU', p['jurisdiction_id'])
            self.assertEqual(['unknown'], p['function_facets'])
            self.assertIsNone(p['valid_from'])
            self.assertIsNone(p['valid_to'])
            self.assertIsNone(p['capacity'])

    def test_un_geography_and_representation_are_different(self):
        context = self.ledger['contexts'][2]['frozen_context']
        self.assertEqual('New York', context['host_location']['city'])
        self.assertEqual('United States', context['host_location']['country'])
        self.assertIn('analyst_geographic_normalization', context['host_location']['country_basis'])
        self.assertEqual('United Nations', context['representation_target'])
        self.assertIsNone(context['formal_accreditation'])

    def test_wellington_collective_and_la_partial_states_preserved(self):
        wellington = self.ledger['contexts'][1]['frozen_context']
        self.assertFalse(wellington['collective_coverage_caution']['allocation_to_individual_office'])
        la = self.ledger['contexts'][3]['frozen_context']
        self.assertIn('Southern California', la['service_area']['places'])
        self.assertIn('southern Nevada (Las Vegas and Clark County)', la['service_area']['places'])
        self.assertIsNone(la['consular_district'])
        self.assertIsNone(la['representation_target'])

    def test_only_primary_sources_in_position_evidence(self):
        for p in self.additions['positions']:
            self.assertEqual(1, len(p['evidence']))
            self.assertIn(p['evidence'][0]['source_id'], gate.PRIMARY_SOURCE_IDS)
        self.assertEqual(11, len(self.additions['sources']))

    def test_four_universes_seven_admissions_no_repeats(self):
        data = self.ledger['source_universe_reconciliation']
        self.assertEqual([2, 2, 2, 1], [u['expected_occurrences'] for u in data['universes']])
        self.assertEqual(gate.POSITION_IDS, [o['position_id'] for o in data['occurrences']])
        self.assertTrue(all(o['application'] == 'admitted_once' and o['duplicate_of'] is None for o in data['occurrences']))

    def test_source_dates_never_become_position_dates(self):
        tokyo = self.ledger['decisions'][1]['date_observations']
        self.assertEqual(['holder_appointment_event', 'holder_commencement_event'], [d['kind'] for d in tokyo])
        self.assertEqual(['2026-01', '2025-07'], [d['value'] for d in tokyo])
        self.assertTrue(all(not d['role_validity_inferred'] for d in tokyo))
        self.assertEqual('source_updated', self.ledger['decisions'][2]['date_observations'][0]['kind'])

    def test_unknown_denominator_and_unchanged_other_cells(self):
        parent = gate.read(gate.PARENT / 'catalog.json')
        for old, new in zip(parent['coverage'], self.catalog['coverage']):
            if (old['jurisdiction_id'], old['domain']) == ('AU', 'diplomacy'):
                self.assertEqual('sampled', new['status'])
                self.assertIsNone(new['denominator'])
                self.assertIsNone(new['completion_percentage'])
                self.assertEqual(gate.PRIMARY_SOURCE_IDS, new['source_ids'])
            else:
                self.assertEqual(old, new)

    def test_root_pointer_valid(self):
        self.assertEqual([], gate.validate_refs(gate.frozen_ref('source-universes.json', '')))

    def test_malformed_application_fails_without_crash(self):
        self.assertTrue(gate.validate_application(None, self.ledger, self.additions))

    def test_catalogue_extra_position_rejected(self):
        data = copy.deepcopy(self.catalog)
        data['positions'].append(copy.deepcopy(data['positions'][-1]))
        self.assertIn('catalogue:count:positions', gate.validate_catalog(data, check_parent=False, check_files=False))

    def test_non_diplomacy_cell_mutation_rejected(self):
        data = changed(self.catalog, ('coverage', 0, 'status'), 'not_surveyed')
        self.assertIn('coverage:exact-one-cell-change', gate.validate_catalog(data, check_parent=False, check_files=False))

    def test_input_object_seal_rejects_free_text_mutation(self):
        ledger = changed(self.ledger, ('coverage_note',), 'A full national census')
        self.assertIn('input:supplied-object-seal:application-ledger.json', gate.validate_catalog(
            ledger=ledger, check_parent=False))


def application_test(which, path, value):
    def test(self):
        approval = changed(self.approval, path, value) if which == 'approval' else self.approval
        ledger = changed(self.ledger, path, value) if which == 'ledger' else self.ledger
        self.assertTrue(gate.validate_application(approval, ledger, self.additions, self.documents))
    return test


for name, which, path, value in [
    ('approval_actor', 'approval', ('approval_actor',), 'assistant'),
    ('approval_instruction', 'approval', ('user_instruction',), 'DP1 approved'),
    ('approval_partial', 'approval', ('approved_decisions',), ['DP1']),
    ('approval_holds', 'approval', ('retained_holds',), []),
    ('ledger_human_review', 'ledger', ('recommendation_actor', 'human_review_claimed'), True),
    ('ledger_wrong_title', 'ledger', ('decisions', 4, 'title'), 'Ambassador'),
    ('ledger_wrong_context', 'ledger', ('decisions', 6, 'body_id'), 'gpb-0276'),
    ('ledger_wrong_template', 'ledger', ('decisions', 1, 'role_type_id'), 'ambassador'),
    ('ledger_holder', 'ledger', ('decisions', 0, 'record_guards', 'holder'), 'Invented person'),
    ('ledger_validity', 'ledger', ('decisions', 1, 'record_guards', 'valid_from'), '2026-01-01'),
    ('ledger_currentness', 'ledger', ('decisions', 0, 'record_guards', 'current_status'), 'current'),
    ('ledger_new_facet', 'ledger', ('decisions', 0, 'function_facets'), ['executive']),
    ('ledger_context_evidence', 'ledger', ('decisions', 0, 'evidence', 0, 'catalogue_source_id'), 'b22-dp-s05'),
    ('ledger_date_kind', 'ledger', ('decisions', 1, 'date_observations', 0, 'kind'), 'source_updated'),
    ('ledger_date_precision', 'ledger', ('decisions', 1, 'date_observations', 0, 'precision'), 'day'),
    ('ledger_date_scope', 'ledger', ('decisions', 1, 'date_observations', 0, 'role_validity_inferred'), True),
    ('ledger_update_validity', 'ledger', ('decisions', 2, 'date_observations', 0, 'value'), '2026-10-11'),
    ('ledger_missing_universes', 'ledger', ('source_universe_reconciliation', 'universes'), []),
    ('ledger_wrong_occurrence', 'ledger', ('source_universe_reconciliation', 'occurrences', 0, 'position_id'), 'gpo-0667'),
    ('ledger_count_inflation', 'ledger', ('source_universe_reconciliation', 'counts', 'admitted_descriptions'), 8),
    ('un_country_source_claim', 'ledger', ('contexts', 2, 'frozen_context', 'host_location', 'country_basis'), 'source_reported'),
    ('un_country_org', 'ledger', ('contexts', 2, 'frozen_context', 'host_location', 'country'), 'United Nations'),
    ('un_accreditation', 'ledger', ('contexts', 2, 'frozen_context', 'formal_accreditation'), 'United Nations'),
    ('wellington_individual', 'ledger', ('contexts', 1, 'frozen_context', 'collective_coverage_caution', 'allocation_to_individual_office'), True),
    ('la_partial_state', 'ledger', ('contexts', 3, 'frozen_context', 'service_area', 'places', 2), 'California'),
    ('la_formal_district', 'ledger', ('contexts', 3, 'frozen_context', 'service_area', 'formal_district_inferred'), True),
]:
    setattr(BatchTests, 'test_reject_' + name, application_test(which, path, value))

for name, value in [('new_role_templates', 1), ('new_institutional_contexts', 5), ('holders_included', True),
                    ('aliases_approved', ['alias']), ('identity_cases_decided', 1), ('authority_edges_added', 1),
                    ('canonical_import', True), ('database_writes', True), ('outreach', 'permitted'),
                    ('mcp_deployment', True), ('new_source_reads_claimed', 1), ('prior_packages_unchanged', False),
                    ('formal_accreditation_established', True)]:
    setattr(BatchTests, 'test_reject_boundary_' + name, application_test('approval', ('boundaries', name), value))


def catalogue_test(path, value):
    def test(self):
        additions = changed(self.additions, path, value)
        catalog_path = (path[0], {'positions': 665, 'bodies': 273, 'sources': 671}[path[0]] + path[1]) + path[2:]
        catalog = changed(self.catalog, catalog_path, value)
        self.assertTrue(gate.validate_catalog(catalog, additions=additions, check_parent=False, check_files=False))
    return test


for name, path, value in [
    ('title', ('positions', 4, 'title'), 'Ambassador'),
    ('role', ('positions', 1, 'role_type_ids'), ['ambassador']),
    ('jurisdiction', ('positions', 0, 'jurisdiction_id'), 'Japan'),
    ('form', ('positions', 0, 'position_form'), 'organisational_job'),
    ('validity', ('positions', 1, 'valid_from'), '2025-07-01'),
    ('capacity', ('positions', 0, 'capacity'), 1),
    ('functions', ('positions', 0, 'function_facets'), ['unknown', 'diplomatic']),
    ('existence_control', ('positions', 0, 'evidence', 0, 'source_id'), 'b22-dp-s05'),
    ('wrong_body', ('positions', 6, 'body_id'), 'gpb-0276'),
    ('source_url', ('sources', 0, 'url'), 'https://japan.embassy.gov.au/'),
    ('body_country', ('bodies', 2, 'jurisdiction_id'), 'United States'),
]:
    setattr(BatchTests, 'test_reject_catalogue_' + name, catalogue_test(path, value))


def preservation_test(key):
    def test(self):
        baseline = copy.deepcopy(self.baseline)
        baseline[key][0]['sha256'] = '0' * 64
        self.assertFalse(gate.preservation(baseline, check_files=False)['ok'])
    return test


for key in ('prior_package_files', 'receipts', 'canonical_files'):
    setattr(BatchTests, 'test_reject_preservation_' + key, preservation_test(key))


def adapter_test(path, value):
    def test(self):
        self.assertTrue(gate.validate_adapters(changed(self.adapters, path, value), self.documents))
    return test


for name, path, value in [
    ('new_read', ('new_source_reads_claimed',), 1),
    ('new_retrieval', ('adapters', 0, 'new_retrieval_claimed'), True),
    ('archived', ('adapters', 0, 'source_binary_archived'), True),
    ('date_precision', ('adapters', 0, 'date_observations', 0, 'precision'), 'day'),
    ('publication_fabricated', ('adapters', 1, 'source_publication_date'), '2026-03-05'),
    ('control_existence', ('adapters', 4, 'position_existence_evidence'), True),
    ('control_position', ('adapters', 4, 'position_ids'), ['gpo-0666']),
    ('control_claim', ('adapters', 4, 'primary_claim_scope'), 'existence_and_label_only'),
    ('missing_corroborations', ('controls_not_projected',), []),
    ('un_source_country', ('context_projections', 2, 'host_location', 'country_basis'), 'source_reported'),
    ('la_whole_state', ('context_projections', 3, 'service_area', 'places', 5), 'Nevada'),
]:
    setattr(BatchTests, 'test_reject_adapter_' + name, adapter_test(path, value))


def manifest_test(path, value):
    def test(self):
        manifest = changed(gate.read(gate.HERE / 'batch-manifest.json'), path, value)
        self.assertTrue(gate.validate_manifest(manifest))
    return test


for name, path, value in [('hash', ('dependencies', 0, 'sha256'), '0' * 64),
                          ('missing_dependencies', ('dependencies',), []),
                          ('context_ids', ('added_context_ids',), []),
                          ('count', ('counts', 'descriptions'), 673)]:
    setattr(BatchTests, 'test_reject_manifest_' + name, manifest_test(path, value))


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
    ('leading_zero', gate.frozen_ref('sources.json', '/observations/01')),
    ('invalid_escape', gate.frozen_ref('sources.json', '/observations~2')),
    ('missing_pointer', gate.frozen_ref('sources.json', '/no-such-field')),
    ('pointer_scalar', gate.frozen_ref('sources.json', '/observations/0/id/no-field')),
    ('invalid_hash', {**gate.frozen_ref('sources.json'), 'sha256': '0' * 64}),
]:
    setattr(BatchTests, 'test_reject_reference_' + name, reference_test(ref))


if __name__ == '__main__':
    unittest.main()
