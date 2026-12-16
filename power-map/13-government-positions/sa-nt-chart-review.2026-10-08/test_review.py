"""Release preservation and independent semantic-mutation tests."""
import copy
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('sa_nt_review_gate', HERE / 'validate_review.py')
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.documents = {name: gate.read(HERE / name) for name in gate.INPUT_FILES}

    def result(self, check_files=False):
        d = self.documents
        return gate.validate(recommendations=d['recommendations.json'], sa=d['research-sa.json'],
                             nt=d['research-nt.json'], scope=d['scope.json'],
                             historical=d['historical-comparison.json'],
                             baseline=d['preservation-baseline.json'], check_files=check_files)

    def test_actual_release(self):
        result = self.result(check_files=True)
        self.assertTrue(result['ok'], result['errors'])
        self.assertEqual(result['counts']['preservation'],
                         {'receipts': 25, 'package_files': 364, 'canonical_files': 5})
        self.assertEqual(result['counts']['catalogue_descriptions'], 642)
        self.assertEqual(result['counts']['applied_descriptions'], 0)

    def test_semantic_positive(self):
        result = self.result()
        self.assertTrue(result['ok'], result['errors'])
        self.assertFalse(result['counts']['preservation_checked'])

    def test_inputs_not_mutated(self):
        before = copy.deepcopy(self.documents)
        self.result(check_files=True)
        self.assertEqual(before, self.documents)

    def test_no_apply_api(self):
        self.assertFalse(any(name in vars(gate) for name in
                             ('apply', 'apply_recommendations', 'write_catalogue', 'import_records')))

    def test_catalogue_drift(self):
        original = gate.sha
        target = gate.PARENT / 'catalog.json'
        with patch.object(gate, 'sha', side_effect=lambda p: '0' * 64 if Path(p) == target else original(p)):
            result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertIn('preservation:catalogue-hash', result['errors'])

    def test_canonical_drift(self):
        original = gate.sha
        entry = self.documents['preservation-baseline.json']['canonical_files'][0]
        target = gate.safe(entry['path'])
        with patch.object(gate, 'sha', side_effect=lambda p: '0' * 64 if Path(p) == target else original(p)):
            result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertIn('preservation:canonical-file:' + entry['path'], result['errors'])

    def test_historical_receipt_drift(self):
        original = gate.sha
        entry = self.documents['preservation-baseline.json']['receipts'][0]
        target = gate.safe(entry['path'])
        with patch.object(gate, 'sha', side_effect=lambda p: '0' * 64 if Path(p) == target else original(p)):
            result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertIn('preservation:receipt-hash:' + entry['path'], result['errors'])

    def test_old_package_file_drift(self):
        original = gate.sha
        receipt = gate.safe(self.documents['preservation-baseline.json']['receipts'][0]['path'])
        entry = next(r for r in gate.read(receipt)['files'] if gate.safe(r['path']).parent == receipt.parent)
        target = gate.safe(entry['path'])
        with patch.object(gate, 'sha', side_effect=lambda p: '0' * 64 if Path(p) == target else original(p)):
            result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertIn('preservation:package-file:' + entry['path'], result['errors'])

    def test_object_narrative_seal(self):
        self.documents['recommendations.json']['decisions'][0]['justification'] = 'Changed.'
        result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertIn('input:object-seal:recommendations.json', result['errors'])

    def test_unresolved_json_pointer_rejected(self):
        self.documents['recommendations.json']['decisions'][0]['evidence_refs'][0]['pointer'] = '/does-not-exist'
        self.assertFalse(self.result()['ok'])

    def test_malformed_research_document_rejected(self):
        self.documents['research-sa.json'] = []
        self.assertFalse(self.result()['ok'])

    def test_json_boolean_and_integer_are_not_equivalent(self):
        self.assertFalse(gate.exact(False, 0))
        self.assertFalse(gate.exact(True, 1))


def set_at(document, path, value):
    for key in path[:-1]:
        document = document[key]
    document[path[-1]] = value


# File seals are disabled here. Each mutation must fail an independent semantic
# rule, not merely a different hash, without writing the mutated fixture to disk.
MUTATIONS = [
    ('scope_approval_invented', 'scope.json', ['approval_actor'], 'user'),
    ('scope_approved_status', 'scope.json', ['status'], 'approved'),
    ('scope_human_p_invented', 'scope.json', ['recommendation_actor', 'human_review_claimed'], True),
    ('scope_agency_missing', 'scope.json', ['institutions'], []),
    ('scope_sa_comparison_missing', 'scope.json', ['inherited_sa_comparisons'], []),
    ('scope_heads_changed', 'scope.json', ['head_contexts'], []),
    ('scope_budget_increased', 'scope.json', ['candidate_selection', 'maximum_per_institution'], 7),
    ('scope_visual_rule_removed', 'scope.json', ['candidate_selection', 'new_role_from_chart_requires'], ''),
    ('scope_hold_dropped', 'scope.json', ['unchanged_holds'], ['R10']),
    ('scope_catalogue_changed', 'scope.json', ['boundaries', 'catalogue_changed'], True),
    ('scope_new_position_id', 'scope.json', ['boundaries', 'new_position_ids_allocated'], True),
    ('scope_holder_retained', 'scope.json', ['boundaries', 'holders_retained'], True),
    ('scope_identity_decided', 'scope.json', ['boundaries', 'identity_cases_decided'], 1),
    ('scope_alias_approved', 'scope.json', ['boundaries', 'aliases_approved'], True),
    ('scope_authority_edge', 'scope.json', ['boundaries', 'authority_edges_added'], True),
    ('scope_db_write', 'scope.json', ['boundaries', 'database_writes'], True),
    ('scope_outreach_allowed', 'scope.json', ['boundaries', 'outreach'], 'allowed'),
    ('scope_mcp_deployed', 'scope.json', ['boundaries', 'mcp_deployment'], True),
    ('historical_current_date', 'historical-comparison.json', ['sources', 0, 'date_observations', 0, 'value'], '2026-10-08'),
    ('historical_visual_claim', 'historical-comparison.json', ['sources', 0, 'access_state'], 'pdf_visual_read'),
    ('historical_fresh_read_redated', 'historical-comparison.json', ['sources', 0, 'read_on'], '2026-10-07'),
    ('historical_targets_missing', 'historical-comparison.json', ['sources', 0, 'supports_position_ids'], []),
    ('historical_acting_dropped', 'historical-comparison.json', ['qualifier_observation', 'footnote'], ''),
    ('historical_acting_scope_extended', 'historical-comparison.json', ['qualifier_observation', 'published_role_text'], 'Deputy Under Treasurer and Chief Operating Officer**'),
    ('historical_qualifier_applied', 'historical-comparison.json', ['qualifier_observation', 'applied'], True),
    ('historical_identity_decided', 'historical-comparison.json', ['qualifier_observation', 'identity_outcome'], 'same'),
    ('historical_holders_retained', 'historical-comparison.json', ['holders_retained'], True),
    ('baseline_count_changed', 'preservation-baseline.json', ['recorded_package_files'], 365),
    ('baseline_receipts_dropped', 'preservation-baseline.json', ['receipts'], []),
    ('baseline_canonical_dropped', 'preservation-baseline.json', ['canonical_files'], []),
    ('baseline_catalogue_changed', 'preservation-baseline.json', ['catalogue_baseline', 'descriptions'], 643),
    ('recommendations_status_approved', 'recommendations.json', ['status'], 'approved'),
    ('recommendations_actor_approved', 'recommendations.json', ['approval_actor'], 'user'),
    ('recommendations_human_p', 'recommendations.json', ['recommendation_actor', 'human_review_claimed'], True),
    ('recommendations_decisions_missing', 'recommendations.json', ['decisions'], []),
    ('recommendation_duplicated_id', 'recommendations.json', ['decisions', 1, 'id'], 'C1'),
    ('recommendation_wrong_target', 'recommendations.json', ['decisions', 0, 'target_id'], 'gpo-0242'),
    ('recommendation_wrong_kind', 'recommendations.json', ['decisions', 0, 'target_kind'], 'institution_chart_task'),
    ('recommendation_applied', 'recommendations.json', ['decisions', 0, 'applied'], True),
    ('recommendation_approved', 'recommendations.json', ['decisions', 0, 'decision_status'], 'approved'),
    ('recommendation_identity_decided', 'recommendations.json', ['decisions', 0, 'identity_outcome'], 'split'),
    ('recommendation_no_evidence', 'recommendations.json', ['decisions', 0, 'evidence_refs'], []),
    ('recommendation_external_evidence', 'recommendations.json', ['decisions', 0, 'evidence_refs', 0, 'file'], '/tmp/other.json'),
    ('recommendation_root_evidence', 'recommendations.json', ['decisions', 0, 'evidence_refs', 0, 'pointer'], ''),
    ('recommendation_bad_digest', 'recommendations.json', ['decisions', 0, 'evidence_refs', 0, 'sha256'], 'bad'),
    ('recommendation_releases_r10', 'recommendations.json', ['unchanged_holds'], ['R11']),
    ('recommendation_retains_holder', 'recommendations.json', ['boundaries', 'holders_retained'], True),
    ('recommendation_sends_email', 'recommendations.json', ['boundaries', 'outreach'], 'allowed'),
    ('recommendation_candidate_invented', 'recommendations.json', ['candidate_proposals'], [{'id': 'gpo-0643'}]),
    ('recommendation_candidate_ref_invented', 'recommendations.json', ['decisions', 0, 'candidate_ids'], ['new-role']),
    ('sa_complete_status_invented', 'research-sa.json', ['status'], 'complete'),
    ('sa_decision_applied', 'research-sa.json', ['applied'], True),
    ('sa_visual_receipt_invented', 'research-sa.json', ['visual_receipts'], [{'source_id': 'sa-dpc-chart-20261008'}]),
    ('sa_candidate_invented', 'research-sa.json', ['candidates'], [{'id': 'new-role'}]),
    ('sa_source_missing', 'research-sa.json', ['sources'], []),
    ('sa_visual_date_invented', 'research-sa.json', ['sources', 1, 'visual_inspected_on'], '2026-10-08'),
    ('sa_pdf_read_promoted', 'research-sa.json', ['sources', 1, 'access_state'], 'pdf_visual_read'),
    ('sa_pdf_read_date_removed', 'research-sa.json', ['sources', 1, 'read_on'], None),
    ('sa_read_date_backdated', 'research-sa.json', ['sources', 1, 'read_on'], '2026-09-10'),
    ('sa_attempt_date_backdated', 'research-sa.json', ['sources', 1, 'attempted_on'], '2026-09-10'),
    ('sa_chart_date_becomes_validity', 'research-sa.json', ['sources', 1, 'source_date_observations', 0, 'not_position_validity'], False),
    ('sa_chart_date_kind_changed', 'research-sa.json', ['sources', 1, 'source_date_observations', 0, 'kind'], 'valid_from'),
    ('sa_chart_date_redated', 'research-sa.json', ['sources', 1, 'source_date_observations', 0, 'date'], '2026-10-08'),
    ('sa_wrong_chart_url', 'research-sa.json', ['sources', 3, 'url'], 'https://www.treasury.sa.gov.au/older.pdf'),
    ('sa_unofficial_chart_url', 'research-sa.json', ['sources', 1, 'url'], 'https://example.com/chart.pdf'),
    ('sa_attempt_log_missing', 'research-sa.json', ['sources', 1, 'attempts'], []),
    ('sa_attempt_date_wrong', 'research-sa.json', ['sources', 1, 'attempts', 0, 'on'], '2025-06-30'),
    ('sa_binary_download_invented', 'research-sa.json', ['sources', 1, 'binary_downloaded'], True),
    ('sa_binary_hash_invented', 'research-sa.json', ['sources', 1, 'sha256'], '0' * 64),
    ('sa_visual_page_invented', 'research-sa.json', ['sources', 1, 'complete_pages_visually_inspected'], [1]),
    ('sa_comparison_missing', 'research-sa.json', ['reconciliation_rows'], []),
    ('sa_comparison_title_rewritten', 'research-sa.json', ['reconciliation_rows', 0, 'inherited_title'], 'Director'),
    ('sa_comparison_identity_decided', 'research-sa.json', ['reconciliation_rows', 0, 'identity_status'], 'same'),
    ('sa_comparison_accepted', 'research-sa.json', ['reconciliation_rows', 0, 'review_status'], 'approved'),
    ('sa_comparison_applied', 'research-sa.json', ['reconciliation_rows', 0, 'applied'], True),
    ('sa_comparison_head_used', 'research-sa.json', ['reconciliation_rows', 0, 'position_id'], 'gpo-0242'),
    ('sa_comparison_merged', 'research-sa.json', ['reconciliation_rows', 0, 'proposed_outcome'], 'merge'),
    ('sa_comparison_wrong_agency', 'research-sa.json', ['reconciliation_rows', 0, 'institution_key'], 'sa_treasury_finance'),
    ('sa_comparison_unknown_source', 'research-sa.json', ['reconciliation_rows', 0, 'evidence_source_ids'], ['missing']),
    ('sa_comparison_historical_date_changed', 'research-sa.json', ['reconciliation_rows', 0, 'inherited_date'], '2026-09-10'),
    ('sa_comparison_acting_qualifier_dropped', 'research-sa.json', ['reconciliation_rows', 3, 'inherited_qualifier'], 'No qualifier'),
    ('sa_agency_task_missing', 'research-sa.json', ['institution_findings'], []),
    ('sa_agency_task_candidate_invented', 'research-sa.json', ['institution_findings', 0, 'candidate_count'], 1),
    ('sa_agency_task_completed', 'research-sa.json', ['institution_findings', 0, 'status'], 'complete'),
    ('sa_boundary_new_identity', 'research-sa.json', ['boundary', 'identity_cases_decided'], 1),
    ('sa_boundary_new_authority', 'research-sa.json', ['boundary', 'authority_edges_added'], True),
    ('sa_wrong_inherited_pointer', 'research-sa.json', ['reconciliation_rows', 0, 'inherited_reference', 'pointer'], '/positions/241'),
    ('sa_wrong_inherited_hash', 'research-sa.json', ['reconciliation_rows', 0, 'inherited_reference', 'sha256'], '0' * 64),
    ('nt_complete_status_invented', 'research-nt.json', ['status'], 'complete'),
    ('nt_decision_applied', 'research-nt.json', ['applied'], True),
    ('nt_candidate_invented', 'research-nt.json', ['candidates'], [{'id': 'new-role'}]),
    ('nt_source_missing', 'research-nt.json', ['sources'], []),
    ('nt_cmc_chart_date_invented', 'research-nt.json', ['sources', 1, 'document_date_observations', 0, 'value'], '2026-10-08'),
    ('nt_dtf_chart_redated', 'research-nt.json', ['sources', 3, 'document_date_observations', 0, 'value'], '2026-10-08'),
    ('nt_dtf_report_period_becomes_chart_date', 'research-nt.json', ['sources', 5, 'document_date_observations', 0, 'kind'], 'chart_as_at'),
    ('nt_chart_promoted_to_visual_read', 'research-nt.json', ['sources', 1, 'access_state'], 'pdf_visual_read'),
    ('nt_visual_inspection_invented', 'research-nt.json', ['sources', 1, 'visual_inspection', 'completed'], True),
    ('nt_visual_page_invented', 'research-nt.json', ['sources', 1, 'visual_inspection', 'pages_claimed'], [1]),
    ('nt_binary_hash_invented', 'research-nt.json', ['sources', 1, 'visual_inspection', 'source_sha256'], '0' * 64),
    ('nt_binary_path_invented', 'research-nt.json', ['sources', 1, 'visual_inspection', 'local_pdf_path'], '/tmp/a.pdf'),
    ('nt_unread_report_promoted', 'research-nt.json', ['sources', 5, 'access_state'], 'pdf_text_read_visual_unverified'),
    ('nt_unread_report_read_date', 'research-nt.json', ['sources', 5, 'read_on'], '2026-10-08'),
    ('nt_unread_report_holder_invented', 'research-nt.json', ['sources', 5, 'holder'], 'A person'),
    ('nt_inspection_missing', 'research-nt.json', ['document_inspections'], []),
    ('nt_inspection_completed', 'research-nt.json', ['document_inspections', 0, 'completed'], True),
    ('nt_inspection_date_invented', 'research-nt.json', ['document_inspections', 0, 'inspection_date'], '2026-10-08'),
    ('nt_inspection_pages_invented', 'research-nt.json', ['document_inspections', 0, 'pages_inspected'], [1]),
    ('nt_agency_missing', 'research-nt.json', ['institution_findings'], []),
    ('nt_agency_head_approved', 'research-nt.json', ['institution_findings', 0, 'head_reconciliation', 'approval_status'], 'approved'),
    ('nt_agency_head_applied', 'research-nt.json', ['institution_findings', 0, 'head_reconciliation', 'applied'], True),
    ('nt_agency_head_identity_decided', 'research-nt.json', ['institution_findings', 0, 'head_reconciliation', 'outcome'], 'same_permanent_office'),
    ('nt_agency_head_wrong_title', 'research-nt.json', ['institution_findings', 0, 'head_reconciliation', 'observed_title'], 'Under Treasurer'),
    ('nt_agency_head_wrong_source', 'research-nt.json', ['institution_findings', 0, 'head_reconciliation', 'source_ids'], ['sant-nt-s06']),
    ('nt_agency_task_complete', 'research-nt.json', ['institution_findings', 0, 'status'], 'complete'),
    ('nt_constraint_approved', 'research-nt.json', ['constraints', 'approval_status'], 'approved'),
    ('nt_constraint_holder_retained', 'research-nt.json', ['constraints', 'holders_retained'], True),
    ('nt_constraint_outreach', 'research-nt.json', ['constraints', 'outreach'], True),
    ('nt_constraint_identity_decided', 'research-nt.json', ['constraints', 'identity_changes'], True),
    ('review_claimed_complete', 'recommendations.json', ['review_completion'], 'complete'),
    ('recommendation_hold_released', 'recommendations.json', ['decisions', 0, 'recommendation'], 'admit'),
    ('recommendation_mislinked_row', 'recommendations.json', ['decisions', 0, 'evidence_refs', 0, 'pointer'], '/reconciliation_rows/1'),
    ('recommendation_qualifier_evidence_dropped', 'recommendations.json', ['decisions', 3, 'evidence_refs'], []),
    ('recommendation_embedded_id', 'recommendations.json', ['decisions', 0, 'new_position_id'], 'gpo-0643'),
    ('sa_embedded_holder', 'research-sa.json', ['reconciliation_rows', 0, 'holder'], 'A person'),
    ('sa_inferred_capacity', 'research-sa.json', ['reconciliation_rows', 0, 'capacity'], 1),
    ('sa_inferred_currency', 'research-sa.json', ['reconciliation_rows', 0, 'current_status'], 'current'),
    ('sa_inferred_validity', 'research-sa.json', ['reconciliation_rows', 0, 'valid_from'], '2026-09-10'),
    ('sa_inferred_alias', 'research-sa.json', ['reconciliation_rows', 0, 'aliases'], ['other-title']),
    ('nt_embedded_id', 'research-nt.json', ['institution_findings', 0, 'head_reconciliation', 'new_position_id'], 'gpo-0643'),
    ('nt_embedded_authority', 'research-nt.json', ['institution_findings', 0, 'head_reconciliation', 'authority_edges'], [{'target': 'x'}]),
    ('nt_inferred_vacancy', 'research-nt.json', ['institution_findings', 0, 'head_reconciliation', 'vacancy_status'], 'vacant'),
    ('sa_institution_body_mislinked', 'research-sa.json', ['institution_findings', 0, 'body_id'], 'gpb-0123'),
    ('nt_institution_body_mislinked', 'research-nt.json', ['institution_findings', 0, 'body_id'], 'gpb-0128'),
    ('nt_institution_label_mislinked', 'research-nt.json', ['institution_findings', 0, 'label'], 'Treasury'),
    ('nt_institution_jurisdiction_mislinked', 'research-nt.json', ['institution_findings', 0, 'jurisdiction'], 'SA'),
]


def mutation_test(filename, path, value):
    def test(self):
        set_at(self.documents[filename], path, copy.deepcopy(value))
        result = self.result()
        self.assertFalse(result['ok'], f'Mutation accepted: {filename} {path}')
    return test


for name, filename, path, value in MUTATIONS:
    setattr(ReviewTests, 'test_mutation_' + name, mutation_test(filename, path, value))


def seal_test(filename):
    def test(self):
        original = gate.sha
        target = HERE / filename
        with patch.object(gate, 'sha', side_effect=lambda p: '0' * 64 if Path(p) == target else original(p)):
            result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertIn('input:file-seal:' + filename, result['errors'])
    return test


def object_seal_test(filename):
    def test(self):
        self.documents[filename]['unauthorized_narrative'] = 'Changed without review.'
        result = self.result(check_files=True)
        self.assertFalse(result['ok'])
        self.assertIn('input:object-seal:' + filename, result['errors'])
    return test


for filename in gate.INPUT_FILES:
    slug = filename.replace('-', '_').replace('.', '_')
    setattr(ReviewTests, 'test_input_file_seal_' + slug, seal_test(filename))
    setattr(ReviewTests, 'test_input_object_seal_' + slug, object_seal_test(filename))


if __name__ == '__main__':
    unittest.main()
