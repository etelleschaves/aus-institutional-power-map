"""Positive and semantic mutation tests for the pending research packet."""
import copy
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('deferred_role_research_gate', HERE / 'validate_research.py')
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.recommendations = gate.read(HERE / 'recommendations.json')
        self.sources = gate.read(HERE / 'sources.json')
        self.baseline = gate.read(HERE / 'preservation-baseline.json')

    def result(self, check_files=False):
        return gate.validate(self.recommendations, self.sources, self.baseline, check_files=check_files)

    def test_full_release_checks_actual_files(self):
        result = gate.validate()
        self.assertTrue(result['ok'], result['errors'])
        self.assertEqual(result['counts']['preservation'], {'receipts': 23, 'package_files': 347, 'canonical_files': 5})
        self.assertEqual(result['counts']['catalogue_descriptions'], 633)
        self.assertEqual(result['counts']['conditional_descriptions_if_approved'], 642)
        self.assertEqual(result['counts']['applied_descriptions'], 0)

    def test_semantic_positive(self):
        result = self.result()
        self.assertTrue(result['ok'], result['errors'])
        self.assertEqual(result['counts']['source_access_states'],
                         {'html_read': 17, 'pdf_text_read': 1, 'metadata_read': 1, 'unavailable': 7})
        self.assertFalse(result['counts']['preservation_checked'])

    def test_input_objects_not_mutated(self):
        originals = copy.deepcopy((self.recommendations, self.sources, self.baseline))
        self.result(check_files=True)
        self.assertEqual((self.recommendations, self.sources, self.baseline), originals)

    def test_dependency_set_exact_and_unique(self):
        paths = gate.dependencies(self.baseline)
        self.assertEqual(len(paths), 35)
        self.assertEqual(len(set(paths)), 35)
        self.assertTrue(all(p.exists() for p in paths))
        self.assertNotIn(HERE / 'verification.json', paths)
        self.assertNotIn(gate.ROOT / (gate.AREA + 'README.md'), paths)

    def test_r11_is_category_not_fabricated_exact_title(self):
        row = self.recommendations['proposals'][10]
        selection = gate.pointer(gate.read((HERE / row['origin_ref']['file']).resolve()), '/selections/1')
        self.assertNotIn('title', selection)
        self.assertEqual(selection['selection_key'], row['origin_id'])
        self.assertEqual(row['recommendation'], 'continue_hold')
        self.assertTrue(self.result(check_files=True)['ok'])

    def test_frozen_origin_drift_rejected(self):
        real_sha = gate.sha
        path = (HERE / gate.ORIGINS['ministry'][0]).resolve()
        with patch.object(gate, 'sha', side_effect=lambda p: '0' * 64 if Path(p).resolve() == path else real_sha(p)):
            result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertTrue(any('frozen-origin-hash' in e for e in result['errors']))

    def test_catalogue_drift_rejected(self):
        real_sha = gate.sha
        path = gate.safe(gate.CATALOGUE)
        with patch.object(gate, 'sha', side_effect=lambda p: '0' * 64 if Path(p).resolve() == path else real_sha(p)):
            result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertTrue(any('catalogue-baseline-hash' in e for e in result['errors']))

    def test_historical_receipt_drift_rejected(self):
        self.baseline['receipts'][0]['sha256'] = '0' * 64
        result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertTrue(any('receipt-hash' in e for e in result['errors']))

    def test_canonical_file_drift_rejected(self):
        self.baseline['canonical_files'][0]['sha256'] = '0' * 64
        result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertTrue(any('canonical-file' in e for e in result['errors']))

    def test_input_file_seal_drift_rejected(self):
        real_sha = gate.sha
        path = HERE / 'sources.json'
        with patch.object(gate, 'sha', side_effect=lambda p: '0' * 64 if Path(p).resolve() == path else real_sha(p)):
            result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertIn('input-file-seal:sources.json', result['errors'])

    def test_no_apply_api(self):
        self.assertFalse(any(name in vars(gate) for name in ('apply', 'apply_recommendations', 'write_catalogue', 'import_records')))

    def test_supplied_narrative_cannot_bypass_release_seal(self):
        self.recommendations['proposals'][0]['justification'] = 'A rewritten justification.'
        result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertIn('input-object-seal:recommendations.json', result['errors'])

    def test_supplied_source_locator_cannot_bypass_release_seal(self):
        self.sources['observations'][0]['locator'] = 'An unsupported locator.'
        result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertIn('input-object-seal:sources.json', result['errors'])

    def test_supplied_baseline_cannot_bypass_release_seal(self):
        self.baseline['scope'] = 'Changed preservation promise.'
        result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertIn('input-object-seal:preservation-baseline.json', result['errors'])


def set_at(document, path, value):
    for key in path[:-1]:
        document = document[key]
    document[path[-1]] = value


# These run with file checks disabled: failure must follow from semantic rules,
# not a seal mismatch or a mutated fixture written to the real filesystem.
MUTATIONS = [
    ('question_missing', 'recommendations', ['proposals'], []),
    ('duplicate_question_id', 'recommendations', ['proposals', 1, 'id'], 'R1'),
    ('unknown_question_id', 'recommendations', ['proposals', 0, 'id'], 'R12'),
    ('origin_id_changed', 'recommendations', ['proposals', 0, 'origin_id'], 'b16-ministry-observation-003'),
    ('origin_pointer_changed', 'recommendations', ['proposals', 0, 'origin_ref', 'pointer'], '/observations/2'),
    ('origin_hash_changed', 'recommendations', ['proposals', 0, 'origin_ref', 'sha256'], '0' * 64),
    ('origin_file_changed', 'recommendations', ['proposals', 0, 'origin_ref', 'file'], '../research.json'),
    ('r11_title_occurrence_invented', 'recommendations', ['proposals', 10, 'origin_ref', 'pointer'], '/observations/1'),
    ('r11_category_changed', 'recommendations', ['proposals', 10, 'origin_id'], 'au_senate_economics_legislation_committee'),
    ('title_normalized', 'recommendations', ['proposals', 8, 'title'], 'Shadow Minister for Choice in Childcare and Early Childhood'),
    ('hold_promoted', 'recommendations', ['proposals', 9, 'recommendation'], 'propose_description'),
    ('secretary_hold_promoted', 'recommendations', ['proposals', 10, 'recommendation'], 'propose_description'),
    ('admission_changed_to_hold', 'recommendations', ['proposals', 0, 'recommendation'], 'continue_hold'),
    ('unapproved_decision_accepted', 'recommendations', ['proposals', 0, 'decision_status'], 'approved'),
    ('proposal_applied', 'recommendations', ['proposals', 0, 'applied'], True),
    ('position_id_allocated', 'recommendations', ['proposals', 0, 'proposed_position_id'], 'gpo-0634'),
    ('wrong_chamber_context', 'recommendations', ['proposals', 1, 'proposed_context'], 'gpb-0004'),
    ('wrong_principal_template', 'recommendations', ['proposals', 3, 'proposed_role_template'], 'house_leader'),
    ('unreviewed_tier_template', 'recommendations', ['proposals', 9, 'proposed_role_template'], 'shadow_minister'),
    ('failed_source_support', 'recommendations', ['proposals', 0, 'evidence', 0, 'source_id'], 'dr-f01'),
    ('unknown_source_support', 'recommendations', ['proposals', 0, 'evidence', 0, 'source_id'], 'dr-s99'),
    ('metadata_title_support', 'recommendations', ['proposals', 10, 'evidence', 3, 'claim_scope'], 'exact_published_label'),
    ('pdf_primary_title_support', 'recommendations', ['proposals', 0, 'evidence', 2, 'claim_scope'], 'exact_dated_label'),
    ('evidence_missing', 'recommendations', ['proposals', 0, 'evidence'], []),
    ('source_date_becomes_valid_from', 'recommendations', ['proposals', 8, 'record_guards', 'valid_from'], '2026-09-23'),
    ('valid_to_invented', 'recommendations', ['proposals', 0, 'record_guards', 'valid_to'], '2026-10-07'),
    ('identity_approved', 'recommendations', ['proposals', 0, 'record_guards', 'identity_status'], 'confirmed'),
    ('identity_case_decided', 'recommendations', ['proposals', 0, 'record_guards', 'identity_cases_approved'], 1),
    ('alias_approved', 'recommendations', ['proposals', 8, 'record_guards', 'aliases_approved'], ['Early Childhood']),
    ('currentness_inferred', 'recommendations', ['proposals', 0, 'record_guards', 'current_status'], 'current'),
    ('vacancy_inferred', 'recommendations', ['proposals', 0, 'record_guards', 'vacancy_status'], 'occupied'),
    ('capacity_inferred', 'recommendations', ['proposals', 0, 'record_guards', 'capacity'], 1),
    ('holder_retained', 'recommendations', ['proposals', 0, 'record_guards', 'holder'], 'A person'),
    ('canonical_id_assigned', 'recommendations', ['proposals', 0, 'record_guards', 'canonical_entity_id'], 'entity-1'),
    ('unknown_record_guard', 'recommendations', ['proposals', 0, 'record_guards', 'authority'], 'approved'),
    ('approval_actor_invented', 'recommendations', ['approval_actor'], 'user'),
    ('human_p_claimed', 'recommendations', ['recommendation_actor', 'human_review_claimed'], True),
    ('assistant_recast_as_user', 'recommendations', ['recommendation_actor', 'kind'], 'user'),
    ('packet_approved', 'recommendations', ['status'], 'approved'),
    ('catalogue_count_changed', 'recommendations', ['catalogue_baseline'], 642),
    ('conditional_count_wrong', 'recommendations', ['conditional_effect', 'descriptions_after_application'], 644),
    ('conditional_holds_missing', 'recommendations', ['conditional_effect', 'continuing_holds'], []),
    ('templates_missing', 'recommendations', ['proposed_templates'], []),
    ('template_wrong_family', 'recommendations', ['proposed_templates', 1, 'family_id'], 'political_executive'),
    ('template_wrong_dependency', 'recommendations', ['proposed_templates', 1, 'depends_on'], ['R3', 'R5']),
    ('template_applied', 'recommendations', ['proposed_templates', 0, 'status'], 'analytical_template'),
    ('vice_template_without_read_primary_source', 'recommendations', ['proposed_templates', 0, 'existence_rule'], 'Requires a source expressly publishing the title. No powers follow.'),
    ('deputy_template_without_read_primary_source', 'recommendations', ['proposed_templates', 1, 'existence_rule'], 'Requires a source publishing the deputy title. No powers follow.'),
    ('context_missing', 'recommendations', ['proposed_contexts'], []),
    ('context_canonical', 'recommendations', ['proposed_contexts', 0, 'canonical_entity_id'], 'entity-2'),
    ('context_wrong_jurisdiction', 'recommendations', ['proposed_contexts', 0, 'jurisdiction_id'], 'AU-NSW'),
    ('context_wrong_source', 'recommendations', ['proposed_contexts', 0, 'source_ids'], ['dr-s03']),
    ('catalogue_write_claimed', 'recommendations', ['boundaries', 'catalogue_changed'], True),
    ('canonical_write_claimed', 'recommendations', ['boundaries', 'canonical_changed'], True),
    ('database_write_claimed', 'recommendations', ['boundaries', 'database_writes'], True),
    ('outreach_allowed', 'recommendations', ['boundaries', 'outreach'], 'allowed'),
    ('mcp_deployed', 'recommendations', ['boundaries', 'mcp_deployment'], True),
    ('authority_edge_added', 'recommendations', ['boundaries', 'authority_edges_added'], True),
    ('population_applied', 'recommendations', ['boundaries', 'population_applied'], True),
    ('unknown_top_field', 'recommendations', ['apply'], True),
    ('unknown_proposal_field', 'recommendations', ['proposals', 0, 'current'], True),
    ('unknown_template_field', 'recommendations', ['proposed_templates', 0, 'authority_edges'], []),
    ('source_missing', 'sources', ['observations'], []),
    ('duplicate_source', 'sources', ['observations', 1, 'id'], 'dr-s01'),
    ('source_future_read_date', 'sources', ['observations', 0, 'read_on'], '2026-10-08'),
    ('source_invalid_date', 'sources', ['observations', 0, 'date_observations', 0, 'value'], '2025-13-01'),
    ('source_date_kind_becomes_validity', 'sources', ['observations', 0, 'date_observations', 0, 'kind'], 'role_valid_from'),
    ('source_date_added_to_undated_page', 'sources', ['observations', 1, 'date_observations'], [{'kind': 'page_updated', 'value': '2026-10-07'}]),
    ('historical_date_promoted', 'sources', ['observations', 17, 'date_observations', 0, 'kind'], 'publication_date'),
    ('failed_source_promoted', 'sources', ['observations', 19, 'access_state'], 'html_read'),
    ('failed_source_read_date', 'sources', ['observations', 19, 'read_on'], '2026-10-07'),
    ('failed_source_limit_removed', 'sources', ['observations', 19, 'limits'], 'Role does not exist.'),
    ('pdf_visual_read_claimed', 'sources', ['observations', 2, 'access_state'], 'pdf_read'),
    ('pdf_html_promotion', 'sources', ['observations', 2, 'access_state'], 'html_read'),
    ('pdf_method_promotion', 'sources', ['observations', 2, 'method'], 'ordinary_browser'),
    ('pdf_full_inspection_claimed', 'sources', ['observations', 2, 'limits'], 'Entire PDF visually inspected.'),
    ('pdf_text_state_unknown', 'sources', ['observations', 2, 'visual_verified'], True),
    ('metadata_promoted', 'sources', ['observations', 18, 'access_state'], 'html_read'),
    ('metadata_limit_removed', 'sources', ['observations', 18, 'limits'], 'Secretary confirmed.'),
    ('source_url_invalid', 'sources', ['observations', 0, 'url'], 'javascript:alert(1)'),
    ('source_url_substituted', 'sources', ['observations', 0, 'url'], 'https://example.com/other-source'),
    ('source_holder_retained', 'sources', ['holders_retained'], True),
    ('source_person_field', 'sources', ['observations', 0, 'holder'], 'A person'),
    ('unknown_source_field', 'sources', ['observations', 0, 'full_pdf_read'], True),
    ('baseline_receipt_removed', 'baseline', ['receipts'], []),
    ('baseline_receipt_duplicate', 'baseline', ['receipts', 1, 'path'], gate.AREA + 'spine.v0.1.0/verification.json'),
    ('baseline_count_wrong', 'baseline', ['recorded_package_files'], 346),
    ('baseline_receipt_file_count_wrong', 'baseline', ['receipts', 0, 'files_checked'], 8),
    ('baseline_failure_hidden', 'baseline', ['receipts', 0, 'failures'], ['changed']),
    ('baseline_canonical_removed', 'baseline', ['canonical_files'], []),
    ('baseline_canonical_wrong_target', 'baseline', ['canonical_files', 0, 'path'], 'power-map/README.md'),
    ('baseline_catalogue_hash_replaced', 'baseline', ['catalogue_baseline', 'sha256'], '0' * 64),
    ('baseline_catalogue_count_replaced', 'baseline', ['catalogue_baseline', 'descriptions'], 642),
    ('baseline_unknown_field', 'baseline', ['approval'], True),
]


def mutation_test(document_name, path, value):
    def test(self):
        set_at(getattr(self, document_name), path, copy.deepcopy(value))
        result = self.result(check_files=False)
        self.assertFalse(result['ok'], (document_name, path, result))
        self.assertTrue(result['errors'])
        self.assertFalse(any(error.startswith('input-file-seal:') for error in result['errors']))
    return test


for name, document_name, path, value in MUTATIONS:
    setattr(ResearchTests, 'test_reject_' + name, mutation_test(document_name, path, value))


if __name__ == '__main__':
    unittest.main()
