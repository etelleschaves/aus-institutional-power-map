"""Mutation tests for bounded admissions; semantic tests bypass object seals."""
import copy
import unittest
from unittest.mock import patch

import validate_batch as v


class BatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = v.read(v.HERE / 'catalog.json')
        cls.additions = v.read(v.HERE / 'additions.json')
        cls.approval = v.read(v.HERE / 'approval.json')
        cls.adapters = v.read(v.HERE / 'source-adapters.json')
        cls.ledger = v.read(v.HERE / 'application-ledger.json')
        cls.recommendations = v.read(v.RESEARCH / 'recommendations.json')
        cls.sources = {r['id']: r for r in v.read(v.RESEARCH / 'sources.json')['observations']}

    def semantic(self, field, change, prefix):
        inputs = {k: copy.deepcopy(getattr(self, k)) for k in ('approval', 'adapters', 'ledger')}
        change(inputs[field])
        errors = v.validate_application(inputs['approval'], inputs['adapters'], inputs['ledger'],
                                        self.additions, self.recommendations, self.sources)
        self.assertTrue(any(e.startswith(prefix) for e in errors), errors)

    def reject_catalog(self, change, prefix):
        catalog = copy.deepcopy(self.catalog)
        change(catalog)
        # Pass synchronized additions so append equality cannot alone reject a
        # semantically invalid new record. Do not rely on input seals here.
        additions = {k: copy.deepcopy(catalog[k][start:]) for k, start in
                     [('positions', 633), ('role_types', 215), ('bodies', 269), ('sources', 652)]}
        errors = v.validate_catalog(catalog, additions=additions, check_parent=False, check_files=False)
        self.assertTrue(any(e.startswith(prefix) for e in errors), errors)

    def test_full_release(self):
        result = v.validate_release()
        self.assertTrue(result['ok'], result)
        self.assertEqual(set(result['checks']), {'preservation', 'parent_batch18', 'frozen_research'})
        self.assertEqual(result['summary']['descriptions'], 642)
        self.assertEqual(result['summary']['identifiable_descriptions'], 585)
        self.assertEqual(result['summary']['pools'], 57)
        self.assertEqual(result['summary']['continuing_holds'], ['R10', 'R11'])

    def test_good_semantics_without_seals(self):
        self.assertEqual(v.validate_application(self.approval, self.adapters, self.ledger,
                         self.additions, self.recommendations, self.sources), [])

    def test_catalogue_without_seals_still_passes(self):
        self.assertEqual(v.validate_catalog(check_parent=False, check_files=False), [])

    def test_preservation(self):
        result = v.preservation()
        self.assertTrue(result['ok'], result)
        self.assertEqual(result['counts'], {'receipts': 24, 'package_files': 353, 'canonical_files': 5})

    def test_missing_description(self):
        self.reject_catalog(lambda c: c['positions'].pop(), 'catalogue:count:positions')

    def test_duplicate_new_description(self):
        self.reject_catalog(lambda c: c['positions'].append(copy.deepcopy(c['positions'][-1])), 'catalogue:count:positions')

    def test_parent_position_not_rewritten(self):
        self.reject_catalog(lambda c: c['positions'][0].update(review_status='accepted'), 'inheritance:positions')

    def test_old_shadow_template_not_broadened(self):
        self.reject_catalog(lambda c: c['role_types'][214].update(existence_rule='Accept all variants and tiers.'), 'inheritance:role_types')

    def test_old_pdf_provenance_preserved(self):
        self.reject_catalog(lambda c: next(s for s in c['sources'] if s['access_state'] == 'pdf_read').update(access_state='html_read'), 'inheritance:sources')

    def test_old_context_not_merged(self):
        self.reject_catalog(lambda c: c['bodies'][-2].update(label='Cabinet and Shadow Ministry'), 'inheritance:bodies')

    def test_no_automatic_clock_based_currentness_update(self):
        self.reject_catalog(lambda c: c['positions'][0].update(observed_on='2026-10-08'), 'inheritance:positions')

    def test_new_snapshot_date_is_not_read_date(self):
        self.reject_catalog(lambda c: c.update(created_on='2026-10-07'), 'catalogue:snapshot-date')

    def test_no_schema_extension(self):
        self.reject_catalog(lambda c: c.update(holders=[]), 'schema:')

    def test_no_national_completeness_claim(self):
        self.reject_catalog(lambda c: c['coverage'][0].update(completion_percentage=100), 'coverage:exact-append-only')

    def test_coverage_other_jurisdiction_unchanged(self):
        self.reject_catalog(lambda c: next(r for r in c['coverage'] if r['jurisdiction_id'] != 'AU').update(next_action='Complete'), 'coverage:exact-append-only')

    def test_context_support_not_omitted_from_coverage(self):
        self.reject_catalog(lambda c: next(r for r in c['coverage'] if (r['jurisdiction_id'], r['domain']) == ('AU', 'political_executive'))['source_ids'].remove('b19-dr-s02'), 'coverage:exact-append-only')

    def test_context_source_cannot_become_title_evidence(self):
        self.reject_catalog(lambda c: c['positions'][633]['evidence'].append({'source_id': 'b19-dr-s02', 'locator': 'Context', 'claim_scope': 'existence_and_label_only'}), 'position:R1:exact-label-evidence')

    def test_evidence_locator_exact(self):
        self.reject_catalog(lambda c: c['positions'][634]['evidence'][0].update(locator='Entire page'), 'position:R2:exact-label-evidence')

    def test_template_existence_rule_not_expanded(self):
        self.reject_catalog(lambda c: c['role_types'][-1].update(existence_rule='Every deputy acts as principal.'), 'templates:exact-approved-definitions')

    def test_council_context_distinct_from_cabinet(self):
        self.reject_catalog(lambda c: c['bodies'][-1].update(label='Cabinet'), 'context:exact-distinct-executive-council')

    def test_context_sources_not_omitted(self):
        self.reject_catalog(lambda c: c['bodies'][-1]['source_ids'].pop(), 'context:exact-distinct-executive-council')

    def test_html_source_not_upgraded_pdf(self):
        self.reject_catalog(lambda c: c['sources'][-1].update(access_state='pdf_read'), 'source:dr-s15:access_state')

    def test_source_read_date_not_approval_date(self):
        self.reject_catalog(lambda c: c['sources'][-1].update(accessed_on='2026-10-08'), 'source:dr-s15:accessed_on')

    def test_source_url_unchanged(self):
        self.reject_catalog(lambda c: c['sources'][-1].update(url='https://example.org/'), 'source:dr-s15:url')

    def test_source_limit_cannot_disappear(self):
        self.reject_catalog(lambda c: c['sources'][-1].update(limits='All current roles confirmed.'), 'source:dr-s15:limits')

    def test_research_metadata_not_adopted(self):
        self.reject_catalog(lambda c: c['sources'][-1].update(id='b19-dr-s19'), 'sources:closed-eleven-html-observations')

    def test_held_title_not_substituted(self):
        self.reject_catalog(lambda c: c['positions'][-1].update(title='Shadow Assistant Treasurer'), 'position:R9:title')

    def test_principal_and_deputy_not_merged(self):
        self.reject_catalog(lambda c: c['positions'][636].update(role_type_ids=['house_leader']), 'position:R4:role_type_ids')

    def test_house_and_senate_not_merged(self):
        self.reject_catalog(lambda c: c['positions'][638].update(body_id='gpb-0003'), 'position:R6:body_id')

    def test_shadow_not_assigned_executive_facet(self):
        self.reject_catalog(lambda c: c['positions'][639].update(function_facets=['political_executive']), 'position:R7:function_facets')

    def test_approved_limits_not_removed(self):
        self.reject_catalog(lambda c: c['positions'][639].update(limitations='Two independent permanent offices.'), 'position:R7:approved-limits-retained')

    def test_supplied_additions_checked_against_seal(self):
        additions = copy.deepcopy(self.additions)
        additions['positions'][0]['capacity'] = 1
        errors = v.validate_catalog(additions=additions, check_parent=False)
        self.assertIn('input:supplied-object-seal:additions.json', errors)

    def test_all_five_inputs_sealed(self):
        self.assertEqual(set(v.INPUT_HASHES), set(v.INPUT_FILES))
        for name in v.INPUT_FILES:
            self.assertEqual(v.sha(v.HERE / name), v.INPUT_HASHES[name])

    def test_missing_manifest_dependency(self):
        manifest = v.read(v.HERE / 'batch-manifest.json')
        manifest['dependencies'].pop()
        self.assertIn('manifest:dependency-set', v.validate_manifest(manifest))

    def test_duplicate_manifest_dependency(self):
        manifest = v.read(v.HERE / 'batch-manifest.json')
        manifest['dependencies'].append(manifest['dependencies'][0])
        self.assertIn('manifest:dependency-set', v.validate_manifest(manifest))

    def test_manifest_counts_not_accepted_blindly(self):
        manifest = v.read(v.HERE / 'batch-manifest.json')
        manifest['counts']['descriptions'] = 999
        self.assertIn('manifest:counts', v.validate_manifest(manifest))

    def test_manifest_holds_mandatory(self):
        manifest = v.read(v.HERE / 'batch-manifest.json')
        manifest['continuing_holds'] = []
        self.assertIn('manifest:holds', v.validate_manifest(manifest))

    def test_baseline_cannot_drop_receipt(self):
        baseline = v.read(v.HERE / 'preservation-baseline.json')
        baseline['receipts'].pop()
        self.assertIn('preservation:closed-receipt-chain', v.preservation(baseline, check_files=False)['errors'])

    def test_baseline_cannot_drop_canonical_file(self):
        baseline = v.read(v.HERE / 'preservation-baseline.json')
        baseline['canonical_files'].pop()
        self.assertIn('preservation:closed-canonical-universe', v.preservation(baseline, check_files=False)['errors'])

    def test_failed_parent_gate_rejects_release(self):
        with patch.object(v, 'parent_gates', return_value={'parent_batch18': {'ok': False, 'errors': ['sentinel']}}):
            self.assertIn('parent_batch18:sentinel', v.validate_release()['errors'])

    def test_failed_frozen_research_gate_rejects_release(self):
        with patch.object(v, 'parent_gates', return_value={'frozen_research': {'ok': False, 'errors': ['sentinel']}}):
            self.assertIn('frozen_research:sentinel', v.validate_release()['errors'])


def make_position_guard_test(field, value):
    def test(self):
        self.reject_catalog(lambda c: c['positions'][633].update({field: value}), 'position:R1:' + field)
    return test


for _field, _value in [('identity_status', 'verified'), ('current_status', 'current'),
    ('vacancy_status', 'vacant'), ('valid_from', '2025-07-01'), ('valid_to', '2026-10-08'),
    ('capacity', 1), ('canonical_entity_id', 'entity-invented'), ('review_status', 'accepted'),
    ('observed_on', '2026-10-08'), ('body_id', 'gpb-0002'), ('role_type_ids', ['minister'])]:
    setattr(BatchTests, 'test_position_guard_' + _field, make_position_guard_test(_field, _value))


def make_semantic_test(field, change, prefix):
    def test(self):
        self.semantic(field, change, prefix)
    return test


_semantic_cases = [
    ('approval_user_not_p', 'approval', lambda x: x.update(approval_actor='P'), 'approval:approval_actor'),
    ('approval_no_human_p_claim', 'approval', lambda x: x['recommendation_actor'].update(human_review_claimed=True), 'approval:recommendation_actor'),
    ('approval_date', 'approval', lambda x: x.update(recorded_on='2026-10-07'), 'approval:recorded_on'),
    ('approval_hold_not_admitted', 'approval', lambda x: x['admit_source_descriptions'].append('R10'), 'approval:admit_source_descriptions'),
    ('approval_holds_not_dropped', 'approval', lambda x: x.update(retain_holds=[]), 'approval:retain_holds'),
    ('approval_no_extra_templates', 'approval', lambda x: x['approved_new_templates'].append('shadow_assistant_treasurer'), 'approval:approved_new_templates'),
    ('approval_no_holders', 'approval', lambda x: x['boundaries'].update(holders_included=True), 'approval:boundaries'),
    ('approval_no_aliases', 'approval', lambda x: x['boundaries'].update(aliases_approved=['Childhood=Learning']), 'approval:boundaries'),
    ('approval_no_identity', 'approval', lambda x: x['boundaries'].update(identity_cases_decided=1), 'approval:boundaries'),
    ('approval_no_authority', 'approval', lambda x: x['boundaries'].update(authority_edges_added=1), 'approval:boundaries'),
    ('approval_no_outreach', 'approval', lambda x: x['boundaries'].update(outreach='allowed'), 'approval:boundaries'),
    ('approval_no_database', 'approval', lambda x: x['boundaries'].update(database_writes=True), 'approval:boundaries'),
    ('approval_no_mcp', 'approval', lambda x: x['boundaries'].update(mcp_deployment=True), 'approval:boundaries'),
    ('approval_no_canonical', 'approval', lambda x: x['boundaries'].update(canonical_import=True), 'approval:boundaries'),
    ('adapter_no_new_read', 'adapters', lambda x: x.update(new_source_reads_claimed=11), 'adapters:new_source_reads_claimed'),
    ('adapter_no_pdf_promotion', 'adapters', lambda x: x.update(supplementary_not_projected=[]), 'adapters:supplementary_not_projected'),
    ('adapter_source_pointer', 'adapters', lambda x: x['adapters'][0]['origin_ref'].update(pointer='/observations/1'), 'adapters:exact-'),
    ('adapter_date_not_validity', 'adapters', lambda x: x['adapters'][0].update(dates_establish_position_validity=True), 'adapters:exact-'),
    ('adapter_read_date', 'adapters', lambda x: x['adapters'][0].update(read_on='2026-10-08'), 'adapters:exact-'),
    ('adapter_attempt_date', 'adapters', lambda x: x['adapters'][0].update(attempted_on='2026-10-08'), 'adapters:exact-'),
    ('adapter_publisher_date', 'adapters', lambda x: x['adapters'][0]['date_observations'][0].update(value='2026-10-08'), 'adapters:exact-'),
    ('adapter_not_independent_new_read', 'adapters', lambda x: x['adapters'][0].update(new_read_claimed=True), 'adapters:exact-'),
    ('adapter_no_source_substitution', 'adapters', lambda x: x['adapters'][0].update(research_source_id='dr-s19'), 'adapters:exact-'),
    ('adapter_no_limitation_loss', 'adapters', lambda x: x['adapters'][0].update(limits=''), 'adapters:exact-'),
    ('adapter_no_duplicate', 'adapters', lambda x: x['adapters'].append(x['adapters'][0]), 'adapters:exact-'),
    ('ledger_no_human_p', 'ledger', lambda x: x.update(approval_actor='P'), 'ledger:approval_actor'),
    ('ledger_no_blanket_identity', 'ledger', lambda x: x.update(identity_cases_decided=9), 'ledger:identity_cases_decided'),
    ('ledger_no_alias', 'ledger', lambda x: x.update(aliases_approved=['Childhood=Learning']), 'ledger:aliases_approved'),
    ('ledger_holds_preserved', 'ledger', lambda x: x.update(continuing_holds=[]), 'ledger:continuing_holds'),
    ('ledger_history_preserved', 'ledger', lambda x: x.update(historical_ledgers_unchanged=False), 'ledger:historical_ledgers_unchanged'),
    ('ledger_missing_decision', 'ledger', lambda x: x['decisions'].pop(), 'ledger:closed-eleven-'),
    ('ledger_duplicate_decision', 'ledger', lambda x: x['decisions'].append(x['decisions'][0]), 'ledger:closed-eleven-'),
    ('ledger_held_treasurer_no_record', 'ledger', lambda x: x['decisions'][9].update(new_position_id='gpo-0643'), 'ledger:R10:new_position_id'),
    ('ledger_held_secretary_no_record', 'ledger', lambda x: x['decisions'][10].update(catalogue_record_created=True), 'ledger:R11:catalogue_record_created'),
    ('ledger_hold_no_scope_acceptance', 'ledger', lambda x: x['decisions'][10].update(accepted_scope='current_staffing'), 'ledger:R11:accepted_scope'),
    ('ledger_hold_not_absence', 'ledger', lambda x: x['decisions'][10].update(remaining_limits='No secretary exists.'), 'ledger:R11:remaining_limits'),
    ('ledger_treasurer_no_tier_inference', 'ledger', lambda x: x['decisions'][9].update(role_type_id='shadow_minister'), 'ledger:R10:role_type_id'),
    ('ledger_approval_is_user', 'ledger', lambda x: x['decisions'][0].update(approved_by='P'), 'ledger:R1:approved_by'),
    ('ledger_approval_date', 'ledger', lambda x: x['decisions'][0].update(approved_on='2026-10-07'), 'ledger:R1:approved_on'),
    ('ledger_original_locator', 'ledger', lambda x: x['decisions'][0]['origin_ref'].update(pointer='/observations/4'), 'ledger:R1:origin_ref'),
    ('ledger_supplementary_pdf_scope', 'ledger', lambda x: x['decisions'][0]['evidence'][2].update(role='label_evidence'), 'ledger:R1:evidence'),
    ('ledger_pdf_not_projected', 'ledger', lambda x: x['decisions'][0]['evidence'][2].update(catalogue_source_id='b19-dr-s03'), 'ledger:R1:evidence'),
    ('ledger_correlated_source_remains_correlated', 'ledger', lambda x: x['decisions'][6]['evidence'][2].update(claim_scope='independent_corroboration'), 'ledger:R7:evidence'),
    ('ledger_discovery_not_read', 'ledger', lambda x: x['decisions'][10]['evidence'][3].update(claim_scope='exact_current_label'), 'ledger:R11:evidence'),
    ('ledger_r11_category_not_exact_title', 'ledger', lambda x: x['decisions'][10].update(title_kind='exact_published_label'), 'ledger:R11:title_kind'),
    ('ledger_exception_not_blanket', 'ledger', lambda x: x['decisions'][6]['variant_deferral_exception'].update(only_this_description=False), 'ledger:R7:variant_deferral_exception'),
    ('ledger_exception_no_identity_split', 'ledger', lambda x: x['decisions'][7]['variant_deferral_exception'].update(identity_outcome='separate_office'), 'ledger:R8:variant_deferral_exception'),
    ('ledger_exception_no_alias', 'ledger', lambda x: x['decisions'][8]['variant_deferral_exception'].update(alias_approved=True), 'ledger:R9:variant_deferral_exception'),
    ('ledger_exception_required', 'ledger', lambda x: x['decisions'][6].update(variant_deferral_exception=None), 'ledger:R7:variant_deferral_exception'),
    ('ledger_no_holder', 'ledger', lambda x: x['decisions'][0]['record_guards'].update(holder='Invented'), 'ledger:R1:record_guards'),
    ('ledger_template_scope', 'ledger', lambda x: x['template_admissions'][0].update(scope='statutory_office'), 'ledger:bounded-template-admissions'),
    ('ledger_context_not_cabinet', 'ledger', lambda x: x['context_admission'].update(body_id='gpb-0002'), 'ledger:bounded-context-admission'),
]
for _name, _kind, _change, _prefix in _semantic_cases:
    setattr(BatchTests, 'test_' + _name, make_semantic_test(_kind, _change, _prefix))


if __name__ == '__main__':
    unittest.main()
