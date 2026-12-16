"""Semantic mutation and preservation tests; altered objects bypass input seals."""
import copy
import unittest
from unittest.mock import patch

import validate_batch as v


class BatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for name, filename in [('catalog', 'catalog.json'), ('additions', 'additions.json'),
                               ('approval', 'approval.json'), ('adapters', 'source-adapters.json'),
                               ('ledger', 'application-ledger.json')]:
            setattr(cls, name, v.read(v.HERE / filename))
        cls.documents = v.research()

    def application_mutation(self, field, change, prefix):
        values = {k: copy.deepcopy(getattr(self, k)) for k in ('approval', 'ledger')}
        change(values[field])
        errors = v.validate_application(values['approval'], values['ledger'], self.additions, self.documents)
        self.assertTrue(any(e.startswith(prefix) for e in errors), errors)

    def adapter_mutation(self, change, prefix='adapters:exact-four-projections'):
        adapters = copy.deepcopy(self.adapters)
        change(adapters)
        errors = v.validate_adapters(adapters, self.documents, check_files=False)
        self.assertTrue(any(e.startswith(prefix) for e in errors), errors)

    def catalog_mutation(self, change, prefix):
        catalog = copy.deepcopy(self.catalog)
        change(catalog)
        # Synchronize additions: semantic rejection must not merely rely on
        # unchanged overlays or seals detecting a supplied-object mismatch.
        additions = {'positions': catalog['positions'][642:], 'sources': catalog['sources'][663:],
                     'role_types': catalog['role_types'][217:], 'bodies': catalog['bodies'][270:]}
        errors = v.validate_catalog(catalog, additions=additions, check_parent=False, check_files=False)
        self.assertTrue(any(e.startswith(prefix) for e in errors), errors)

    def test_full_release(self):
        result = v.validate_release()
        self.assertTrue(result['ok'], result)
        self.assertEqual(set(result['checks']), {'preservation', 'parent_batch19', 'frozen_supplement'})
        self.assertEqual(result['summary']['descriptions'], 661)
        self.assertEqual(result['summary']['identifiable_descriptions'], 604)
        self.assertEqual(result['summary']['pools'], 57)
        self.assertEqual(result['summary']['used_role_templates'], 96)

    def test_semantics_without_seals(self):
        self.assertEqual(v.validate_catalog(check_parent=False, check_files=False), [])

    def test_application_without_seals(self):
        self.assertEqual(v.validate_application(self.approval, self.ledger, self.additions, self.documents), [])

    def test_adapters_without_seals(self):
        self.assertEqual(v.validate_adapters(self.adapters, self.documents, check_files=False), [])

    def test_preservation_includes_nested_evidence(self):
        result = v.preservation()
        self.assertTrue(result['ok'], result)
        self.assertEqual(result['counts'], {'receipts': 27, 'package_files': 392, 'canonical_files': 5})
        baseline = v.read(v.HERE / 'preservation-baseline.json')
        self.assertIs(baseline['receipts'][-1]['include_descendants'], True)

    def test_all_five_inputs_sealed(self):
        self.assertEqual(set(v.INPUT_HASHES), set(v.INPUT_FILES))
        for filename in v.INPUT_FILES:
            self.assertEqual(v.sha(v.HERE / filename), v.INPUT_HASHES[filename])

    def test_supplied_changed_object_rejected_by_seal(self):
        approval = copy.deepcopy(self.approval)
        approval['scope'] = 'Different scope'
        errors = v.validate_catalog(approval=approval, check_parent=False)
        self.assertIn('input:supplied-object-seal:approval.json', errors)

    def test_no_new_independent_office_count(self):
        self.catalog_mutation(lambda c: c['positions'][-1].update(capacity=1), 'position:nt-dtf-06:capacity')

    def test_literal_A_prefix_not_expanded(self):
        self.catalog_mutation(lambda c: c['positions'][644].update(title='Acting Deputy Chief Executive, Social and Intergovernmental Relations'), 'position:sa-dpc-03:title')

    def test_slash_compound_not_split(self):
        self.catalog_mutation(lambda c: c['positions'].append(copy.deepcopy(c['positions'][647])), 'catalogue:count:positions')

    def test_missing_new_description(self):
        self.catalog_mutation(lambda c: c['positions'].pop(), 'catalogue:count:positions')

    def test_inherited_descriptions_not_rewritten(self):
        self.catalog_mutation(lambda c: c['positions'][243].update(review_status='accepted'), 'inheritance:positions')

    def test_inherited_sources_not_upgraded(self):
        self.catalog_mutation(lambda c: c['sources'][0].update(accessed_on=v.DATE), 'inheritance:sources')

    def test_inherited_templates_not_modified(self):
        self.catalog_mutation(lambda c: c['role_types'][-1].update(existence_rule='All published labels are legal offices.'), 'inheritance:role_types')

    def test_inherited_contexts_not_merged(self):
        self.catalog_mutation(lambda c: c['bodies'][-1].update(label='Combined executive context'), 'inheritance:bodies')

    def test_no_schema_extension_for_holders(self):
        self.catalog_mutation(lambda c: c.update(holders=[]), 'schema:')

    def test_new_source_read_date_not_chart_date(self):
        self.catalog_mutation(lambda c: c['sources'][663].update(accessed_on='2026-09-10'), 'source:sa-dpc-local-20261009:accessed_on')

    def test_pdf_source_not_relabeled_html(self):
        self.catalog_mutation(lambda c: c['sources'][663].update(access_state='html_read'), 'source:sa-dpc-local-20261009:access_state')

    def test_old_2022_pdf_not_fifth_adopted_source(self):
        self.catalog_mutation(lambda c: c['sources'].append(copy.deepcopy(c['sources'][-1])), 'catalogue:count:sources')

    def test_coordinator_not_departmental_employee(self):
        self.catalog_mutation(lambda c: c['positions'][649].update(position_form='organisational_job'), 'position:nt-cmc-01:position_form')

    def test_general_manager_not_unit_director(self):
        self.catalog_mutation(lambda c: c['positions'][650].update(role_type_ids=['unit_director']), 'position:nt-cmc-02:role_type_ids')

    def test_unclassified_limit_must_stay(self):
        self.catalog_mutation(lambda c: c['positions'][647].update(limitations='Substantive professional office'), 'position:sa-dtf-03:unclassified-limits')

    def test_coverage_cannot_claim_completeness(self):
        self.catalog_mutation(lambda c: c['coverage'][0].update(next_action='Complete census'), 'coverage:exact-append-only-three-cells')

    def test_one_exact_candidate_evidence_only(self):
        self.catalog_mutation(lambda c: c['positions'][642]['evidence'][0].update(locator='Entire chart'), 'position:sa-dpc-01:exact-evidence')

    def test_manifest_all_nested_assets_required(self):
        dependencies = v.dependencies()
        nested = [p for p in dependencies if p.is_relative_to(v.RESEARCH / 'evidence')]
        self.assertEqual(len(nested), 11)
        manifest = v.read(v.HERE / 'batch-manifest.json')
        manifest['dependencies'] = [e for e in manifest['dependencies'] if '/evidence/nt/cmc-page-001.png' not in e['path']]
        self.assertIn('manifest:dependency-set', v.validate_manifest(manifest))

    def test_manifest_no_duplicate_dependency(self):
        manifest = v.read(v.HERE / 'batch-manifest.json')
        manifest['dependencies'].append(manifest['dependencies'][0])
        self.assertIn('manifest:dependency-set', v.validate_manifest(manifest))

    def test_manifest_counts_not_trusted(self):
        manifest = v.read(v.HERE / 'batch-manifest.json')
        manifest['counts']['descriptions'] = 999
        self.assertIn('manifest:counts', v.validate_manifest(manifest))

    def test_manifest_holds_required(self):
        manifest = v.read(v.HERE / 'batch-manifest.json')
        manifest['continuing_holds'] = []
        self.assertIn('manifest:holds', v.validate_manifest(manifest))

    def test_baseline_cannot_omit_last_receipt(self):
        baseline = v.read(v.HERE / 'preservation-baseline.json')
        baseline['receipts'].pop()
        self.assertIn('preservation:closed-receipt-chain', v.preservation(baseline, check_files=False)['errors'])

    def test_baseline_cannot_disable_descendants(self):
        baseline = v.read(v.HERE / 'preservation-baseline.json')
        baseline['receipts'][-1]['include_descendants'] = False
        self.assertIn('preservation:closed-receipt-chain', v.preservation(baseline, check_files=False)['errors'])

    def test_baseline_cannot_omit_canonical_file(self):
        baseline = v.read(v.HERE / 'preservation-baseline.json')
        baseline['canonical_files'].pop()
        self.assertIn('preservation:canonical-universe', v.preservation(baseline, check_files=False)['errors'])

    def test_nested_render_corruption_fails_preservation(self):
        target = v.RESEARCH / 'evidence/nt/cmc-page-001.png'
        original_sha = v.sha
        with patch.object(v, 'sha', side_effect=lambda p: '0' * 64 if v.Path(p) == target else original_sha(p)):
            errors = v.preservation()['errors']
        self.assertTrue(any(e.startswith('preservation:historical:') and e.endswith('cmc-page-001.png') for e in errors), errors)

    def test_comparison_pdf_corruption_fails_adapter_gate(self):
        target = v.RESEARCH / 'evidence/sources/1-January-2022-Org-Chart.pdf'
        original_sha = v.sha
        with patch.object(v, 'sha', side_effect=lambda p: '0' * 64 if v.Path(p) == target else original_sha(p)):
            errors = v.validate_adapters(self.adapters, self.documents)
        self.assertTrue(any(e.startswith('adapters:retained-comparison:') for e in errors), errors)

    def test_parent_failure_rejects_release(self):
        with patch.object(v, 'parent_gates', return_value={'parent_batch19': {'ok': False, 'errors': ['sentinel']}}):
            self.assertIn('parent_batch19:sentinel', v.validate_release()['errors'])

    def test_supplement_failure_rejects_release(self):
        with patch.object(v, 'parent_gates', return_value={'frozen_supplement': {'ok': False, 'errors': ['sentinel']}}):
            self.assertIn('frozen_supplement:sentinel', v.validate_release()['errors'])


def application_test(field, change, prefix):
    def test(self):
        self.application_mutation(field, change, prefix)
    return test


APPLICATION_CASES = [
    ('approval_user_not_P', 'approval', lambda x: x.update(approval_actor='P'), 'approval:approval_actor'),
    ('approval_instruction_bound', 'approval', lambda x: x.update(user_instruction='All offices approved'), 'approval:user_instruction'),
    ('approval_hash_bound', 'approval', lambda x: x['approved_recommendations'].update(sha256='0'*64), 'approval:approved_recommendations'),
    ('approval_closed_C1_C10', 'approval', lambda x: x['approved_decisions'].append('R10'), 'approval:approved_decisions'),
    ('approval_no_extra_description', 'approval', lambda x: x['approved_additional_description_candidates'].append('sa-dpc-04'), 'approval:approved_additional_description_candidates'),
    ('approval_all_corroborations', 'approval', lambda x: x['approved_corroboration_candidates'].pop(), 'approval:approved_corroboration_candidates'),
    ('approval_no_human_P', 'approval', lambda x: x['recommendation_actor'].update(human_review_claimed=True), 'approval:recommendation_actor'),
    ('approval_holds_retained', 'approval', lambda x: x.update(retained_holds=[]), 'approval:retained_holds'),
    ('approval_C3_retained', 'approval', lambda x: x['retained_questions'].pop(1), 'approval:retained-identity-questions'),
    ('approval_acting_retained', 'approval', lambda x: x['retained_questions'][2].update(scope='Permanent joint office'), 'approval:historical-acting-retained'),
    ('ledger_actor_user', 'ledger', lambda x: x.update(approval_actor='P'), 'ledger:approval_actor'),
    ('ledger_closed_decisions', 'ledger', lambda x: x['decisions'].pop(), 'ledger:closed-ten-decisions'),
    ('ledger_no_duplicated_decision', 'ledger', lambda x: x['decisions'].append(x['decisions'][6]), 'ledger:closed-ten-decisions'),
    ('ledger_C7_not_duplicate_application', 'ledger', lambda x: x['proposal_applications'].append(x['proposal_applications'][0]), 'ledger:closed-unique-twenty-two-applications'),
    ('ledger_missing_corroboration', 'ledger', lambda x: x['proposal_applications'].pop(3), 'ledger:closed-unique-twenty-two-applications'),
    ('ledger_C3_no_visual_corroboration', 'ledger', lambda x: x['decisions'][2].update(visual_access_hold_closed=True), 'ledger:decision:C3:visual_access_hold_closed'),
    ('ledger_C3_identity_held', 'ledger', lambda x: x['decisions'][2].update(identity_hold_retained=False), 'ledger:decision:C3:identity_hold_retained'),
    ('ledger_C1_no_split', 'ledger', lambda x: x['decisions'][0].update(identity_outcome='split'), 'ledger:decision:C1:identity_outcome'),
    ('ledger_C4_no_merge', 'ledger', lambda x: x['decisions'][3].update(identity_outcome='merge'), 'ledger:decision:C4:identity_outcome'),
    ('ledger_C7_same_ids', 'ledger', lambda x: x['decisions'][6]['added_position_ids'].append('gpo-0662'), 'ledger:decision:C7:added_position_ids'),
    ('ledger_C8_ref_binding', 'ledger', lambda x: x['decisions'][7]['recommendation_ref'].update(pointer='/decisions/6'), 'ledger:decision:C8:recommendation_ref'),
    ('ledger_C10_historical_identity_held', 'ledger', lambda x: x['decisions'][9].update(identity_hold_retained=False), 'ledger:decision:C10:identity_hold_retained'),
    ('ledger_corrob_no_new_ID', 'ledger', lambda x: x['proposal_applications'][3].update(new_position_id='gpo-0662'), 'ledger:proposal:sa-dpc-04:new_position_id'),
    ('ledger_corrob_no_new_record', 'ledger', lambda x: x['proposal_applications'][3].update(catalogue_record_created=True), 'ledger:proposal:sa-dpc-04:catalogue_record_created'),
    ('ledger_corrob_no_rewrite', 'ledger', lambda x: x['proposal_applications'][3].update(inherited_records_rewritten=True), 'ledger:proposal:sa-dpc-04:inherited_records_rewritten'),
    ('ledger_corrob_target_exact', 'ledger', lambda x: x['proposal_applications'][3].update(existing_position_id='gpo-0243'), 'ledger:proposal:sa-dpc-04:existing_position_id'),
    ('ledger_corrob_no_alias', 'ledger', lambda x: x['proposal_applications'][7].update(alias_approved=True), 'ledger:proposal:sa-dtf-04:alias_approved'),
    ('ledger_corrobs_sidecar_only', 'ledger', lambda x: x.update(corroboration_storage='Append the evidence to history'), 'ledger:sidecar-only-corroborations'),
    ('ledger_unclassified_four', 'ledger', lambda x: x['classification_pending_candidate_ids'].pop(), 'ledger:classification_pending_candidate_ids'),
    ('ledger_pending_not_professional_coverage', 'ledger', lambda x: x.update(classification_note='Professional coverage complete'), 'ledger:classification-pending-boundary'),
    ('ledger_historical_qualifier_true', 'ledger', lambda x: x['preserved_historical_comparisons'].update(acting_qualifier_preserved=False), 'ledger:historical-qualifiers-and-comparisons'),
    ('ledger_historical_qualifier_ref', 'ledger', lambda x: x['preserved_historical_comparisons']['qualifier_reference'].update(pointer='/unrelated'), 'ledger:historical-qualifiers-and-comparisons'),
    ('ledger_A_prefix_literal', 'ledger', lambda x: x['preserved_historical_comparisons'].update(dpc_a_prefix_unexpanded=False), 'ledger:historical-qualifiers-and-comparisons'),
    ('ledger_no_R10_R11_release', 'ledger', lambda x: x.update(continuing_holds=[]), 'ledger:continuing_holds'),
    ('ledger_no_identity_decision', 'ledger', lambda x: x.update(identity_cases_decided=1), 'ledger:identity_cases_decided'),
    ('ledger_no_authority', 'ledger', lambda x: x.update(authority_edges_added=1), 'ledger:authority_edges_added'),
    ('ledger_no_new_read', 'ledger', lambda x: x.update(new_source_reads_claimed=4), 'ledger:new_source_reads_claimed'),
    ('ledger_historical_ledgers_frozen', 'ledger', lambda x: x.update(historical_ledgers_unchanged=False), 'ledger:historical_ledgers_unchanged'),
]
for name, field, change, prefix in APPLICATION_CASES:
    setattr(BatchTests, 'test_' + name, application_test(field, change, prefix))


def boundary_test(field, value):
    return application_test('approval', lambda x: x['boundaries'].update({field: value}), 'approval:boundaries')


for field, value in [('new_role_templates', 1), ('new_institutional_contexts', 1), ('holders_included', True),
                     ('aliases_approved', ['alias']), ('identity_cases_decided', 1), ('authority_edges_added', 1),
                     ('canonical_import', True), ('database_writes', True), ('outreach', 'allowed'),
                     ('mcp_deployment', True), ('new_source_reads_claimed', 4), ('prior_packages_unchanged', False)]:
    setattr(BatchTests, 'test_boundary_' + field, boundary_test(field, value))


def proposal_test(field, value):
    return application_test('ledger', lambda x: x['proposal_applications'][0].update({field: value}), 'ledger:proposal:sa-dpc-01:' + field)


for field, value in [('observed_on', '2026-09-10'), ('source_date', '2026-10-09'), ('valid_from', '2026-09-10'),
                     ('valid_to', '2026-10-09'), ('currentness', 'current'), ('identity_outcome', 'same'),
                     ('alias_approved', True), ('authority_edges_added', 1), ('role_type_ids', ['minister']),
                     ('classification_approved_as_legal_fact', True), ('approved_under', ['C1']),
                     ('new_position_id', 'gpo-0242'), ('accepted_scope', 'statutory_office')]:
    setattr(BatchTests, 'test_proposal_' + field, proposal_test(field, value))


def adapter_test(change, prefix='adapters:exact-four-projections'):
    def test(self):
        self.adapter_mutation(change, prefix)
    return test


ADAPTER_CASES = [
    ('no_new_read_claim', lambda x: x.update(new_source_reads_claimed=4), 'adapters:new_source_reads_claimed'),
    ('no_new_visual_claim', lambda x: x.update(new_visual_inspections_claimed=4), 'adapters:new_visual_inspections_claimed'),
    ('no_missing_pdf', lambda x: x['adapters'].pop(), 'adapters:exact-four-projections'),
    ('no_duplicate_pdf', lambda x: x['adapters'].append(x['adapters'][0]), 'adapters:exact-four-projections'),
    ('bound_source_digest', lambda x: x['adapters'][0]['source_pdf_ref'].update(sha256='0'*64), 'adapters:exact-four-projections'),
    ('bound_render_digest', lambda x: x['adapters'][0]['visual_receipts'][0]['render_ref'].update(sha256='0'*64), 'adapters:exact-four-projections'),
    ('no_source_date_as_validity', lambda x: x['adapters'][0].update(dates_establish_position_validity=True), 'adapters:exact-four-projections'),
    ('no_authenticated_remote_claim', lambda x: x['adapters'][0].update(remote_byte_equality_verified=True), 'adapters:exact-four-projections'),
    ('no_entire_report_read', lambda x: x['adapters'][3].update(full_document_previously_read=True), 'adapters:exact-four-projections'),
    ('no_undated_chart_date', lambda x: x['adapters'][2]['date_observations'][0].update(value='2026-10-09'), 'adapters:exact-four-projections'),
    ('2022_remains_comparison', lambda x: x.update(comparison_not_projected=[]), 'adapters:one-comparison-only-source'),
    ('2022_ref_bound', lambda x: x['comparison_not_projected'][0]['origin_ref'].update(pointer='/sources/2'), 'adapters:comparison:origin_ref'),
]
for name, change, prefix in ADAPTER_CASES:
    setattr(BatchTests, 'test_adapter_' + name, adapter_test(change, prefix))


if __name__ == '__main__':
    unittest.main()
