"""Read-only gate for the user-approved C1-C10 source-description application.

Approval is bounded to 19 additional descriptions and three corroborations.
It does not decide identity, currentness, staffing, powers or template changes.
Historical evidence and all nested supplement PDF/render assets are preserved.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AREA = HERE.parent
PARENT = AREA / 'population-batch-19.2026-10-08'
RESEARCH = AREA / 'sa-nt-chart-supplement.2026-10-09'
SCHEMA_PATH = AREA / 'population-batch-16.2026-10-07/schema.json'
CORE = AREA / 'spine.v0.1.0'
DATE = '2026-10-09'
PARENT_SHA = '48bf284546143f4479a527ad8ffbb0c7294085750be9ca32d97db3d9ad6ec07d'
SCHEMA_SHA = '64898b6056d2afa21747e5f67d613bd2547510085191cf46190f4480f38c2ced'
RECOMMENDATIONS_SHA = 'adc0d9adbb698f9b1097df9d508839df16d02328f4e7221cf7692cc0345bd3fa'
RESEARCH_RECEIPT_SHA = 'e827198b21b6b0fc66f12ebc4861a254c9fadac0df8c5c918f868da4a6a7c34f'
RESEARCH_HASHES = {
    'recommendations.json': RECOMMENDATIONS_SHA,
    'research-sa.json': '67446f0bb371703623fb76a8b22d88af894c00dd0c6f853ef518611e7aec026a',
    'research-nt.json': '360203872235f8654a1cb81468210226ea3a0559bafad1ed9850ae2573b8a4b2',
}
INPUT_FILES = ('approval.json', 'preservation-baseline.json', 'additions.json',
               'source-adapters.json', 'application-ledger.json')
# These release seals are filled only after independent semantic checks pass.
INPUT_HASHES = {
    "approval.json": "46e123346000bae8354697fb7d2b7c96573c064900712be776ad66c291e34d22",
    "preservation-baseline.json": "958450bf10d81efd2f3d8832178b47f3d931e1c6126aa37fbf84a28e1da9a039",
    "additions.json": "caccaeaa80ecf3e13d31ccab9d697b231cdec7e047d1adaa788a2212bc90ee56",
    "source-adapters.json": "9793fb7f4a1188326c4ab3aade2aed43453c1bfa077e04059c9f8caa147c76ff",
    "application-ledger.json": "f47c369996673ab903eeac2a09bfbf9e24fe733256eeea636642e0d023cf70d4"
}
ACTOR = {'kind': 'assistant', 'role': 'P', 'human_review_claimed': False}
DECISIONS = [f'C{i}' for i in range(1, 11)]
HOLDS = ['R10', 'R11']
SOURCE_IDS = ['sa-dpc-local-20261009', 'sa-dtf-local-20261009',
              'nt-local-cmc', 'nt-local-dtf-2025']
CONTEXTS = {'sa_premier_cabinet': ('gpb-0122', 'SA'),
            'sa_treasury_finance': ('gpb-0123', 'SA'),
            'nt_cmc': ('gpb-0127', 'NT'), 'nt_dtf': ('gpb-0128', 'NT')}
CORROBORATIONS = {'sa-dpc-04': 'gpo-0244', 'sa-dtf-04': 'gpo-0248', 'sa-dtf-05': 'gpo-0249'}
POSITION_IDS = [f'gpo-{n:04d}' for n in range(643, 662)]
BOUNDARIES = {'new_role_templates': 0, 'new_institutional_contexts': 0, 'holders_included': False,
              'aliases_approved': [], 'identity_cases_decided': 0, 'authority_edges_added': 0,
              'canonical_import': False, 'database_writes': False, 'outreach': 'prohibited',
              'mcp_deployment': False, 'new_source_reads_claimed': 0, 'prior_packages_unchanged': True}
MAPPINGS = {
    'sa-dpc-01': 'unit_director',
    'sa-dpc-02': 'deputy_agency_head',
    'sa-dpc-03': 'deputy_agency_head',
    'sa-dtf-01': 'deputy_agency_head',
    'sa-dtf-02': 'chief_operating_officer',
    'sa-dtf-03': 'unclassified_public_position',
    'sa-dtf-06': 'branch_head',
    'nt-cmc-01': 'unclassified_public_position',
    'nt-cmc-02': 'unclassified_public_position',
    'nt-cmc-03': 'unclassified_public_position',
    'nt-cmc-04': 'deputy_agency_head',
    'nt-cmc-05': 'deputy_agency_head',
    'nt-cmc-06': 'parliamentary_counsel',
    'nt-dtf-01': 'deputy_agency_head',
    'nt-dtf-02': 'deputy_agency_head',
    'nt-dtf-03': 'unit_director',
    'nt-dtf-04': 'unit_director',
    'nt-dtf-05': 'unit_director',
    'nt-dtf-06': 'unit_director',
}


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def exact(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def require(errors, condition, message):
    if not condition:
        errors.append(message)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def safe(value, base=ROOT):
    path = (base / value).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError('out-of-repository dependency')
    return path


def supplied(value, filename):
    return read(HERE / filename) if value is None else value


def pointer(document, value):
    if not isinstance(value, str) or not value.startswith('/'):
        raise ValueError('JSON pointer required')
    for token in value[1:].split('/'):
        token = token.replace('~1', '/').replace('~0', '~')
        document = document[int(token)] if isinstance(document, list) else document[token]
    return document


def input_seals(inputs):
    errors = []
    require(errors, set(INPUT_HASHES) == set(INPUT_FILES), 'inputs:complete-seals-required')
    for filename in INPUT_FILES:
        require(errors, sha(HERE / filename) == INPUT_HASHES.get(filename), 'input:file-seal:' + filename)
        require(errors, exact(inputs[filename], read(HERE / filename)), 'input:supplied-object-seal:' + filename)
    return errors


def preservation(baseline=None, check_files=True):
    errors, counts = [], {'receipts': 0, 'package_files': 0, 'canonical_files': 0}
    try:
        baseline = supplied(baseline, 'preservation-baseline.json')
        old = read(RESEARCH / 'preservation-baseline.json')
        expected = old['receipts'] + [{
            'path': str((RESEARCH / 'verification.json').relative_to(ROOT)),
            'sha256': RESEARCH_RECEIPT_SHA, 'files_checked': 19,
            'include_descendants': True}]
        require(errors, exact(baseline['receipts'], expected), 'preservation:closed-receipt-chain')
        require(errors, baseline['recorded_on'] == DATE, 'preservation:recording-date')
        require(errors, baseline['recorded_package_files'] == 392, 'preservation:recorded-package-count')
        require(errors, exact(baseline['canonical_files'], old['canonical_files']), 'preservation:canonical-universe')
        require(errors, exact(baseline['catalogue_baseline'], old['catalogue_baseline']), 'preservation:catalogue-baseline')
        require(errors, exact(baseline['navigation_before'], {
            'path': 'power-map/13-government-positions/README.md',
            'sha256': 'bcabd932c220a6e9c9e6b5790bad68bf51156bcd3d5489fdf706ae3fbb427c7e'}), 'preservation:navigation-start')
        if check_files:
            require(errors, sha(HERE / 'preservation-baseline.json') == INPUT_HASHES.get('preservation-baseline.json')
                    and exact(baseline, read(HERE / 'preservation-baseline.json')), 'preservation:baseline-seal')
            for record in baseline['receipts']:
                receipt_path = safe(record['path'])
                require(errors, sha(receipt_path) == record['sha256'], 'preservation:receipt:' + record['path'])
                counts['receipts'] += 1
                # The supplement contains nested evidence. Its receipt explicitly
                # protects all descendants, unlike earlier immediate-file lists.
                entries = [entry for entry in read(receipt_path)['files']
                           if (safe(entry['path']).is_relative_to(receipt_path.parent)
                               if record.get('include_descendants') else
                               safe(entry['path']).parent == receipt_path.parent)]
                require(errors, len(entries) == record['files_checked'], 'preservation:receipt-file-count:' + record['path'])
                for entry in entries:
                    require(errors, sha(safe(entry['path'])) == entry['sha256'], 'preservation:historical:' + entry['path'])
                    counts['package_files'] += 1
            for entry in baseline['canonical_files']:
                require(errors, sha(safe(entry['path'])) == entry['sha256'], 'preservation:canonical:' + entry['path'])
                counts['canonical_files'] += 1
            require(errors, counts == {'receipts': 27, 'package_files': 392, 'canonical_files': 5}, 'preservation:counts')
            require(errors, sha(PARENT / 'catalog.json') == PARENT_SHA, 'preservation:catalogue-seal')
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        errors.append('preservation:input:' + type(exc).__name__ + ':' + str(exc))
    return {'ok': not errors, 'errors': errors, 'counts': counts}


def research():
    return {name: read(RESEARCH / name) for name in RESEARCH_HASHES}


def approved_candidates(documents):
    return documents['recommendations.json']['candidate_proposals']


def candidate_evidence(proposal, documents):
    ref = proposal['evidence_refs'][0]
    return pointer(documents[ref['file']], ref['pointer'])


def source_for_candidate(proposal, documents):
    candidate = candidate_evidence(proposal, documents)
    return candidate['source_id'] if 'source_id' in candidate else candidate['source_refs'][0]['source_id']


def locator_for_candidate(proposal, documents):
    candidate = candidate_evidence(proposal, documents)
    date_note = ('Printed chart date ' + proposal['source_date'] + '.' if proposal['source_date']
                 else 'Undated chart: no printed source as-at date is established.')
    if 'visual_locator' in candidate:
        return 'PDF page ' + str(candidate['page']) + '. ' + date_note + ' ' + candidate['visual_locator']
    source = candidate['source_refs'][0]
    return 'PDF page ' + str(source['page']) + '. ' + date_note + ' ' + source['locator']


def frozen_ref(filename, where):
    return {'file': '../' + RESEARCH.name + '/' + filename,
            'sha256': RESEARCH_HASHES[filename], 'pointer': where}


def binary_ref(path, digest):
    path = Path(path)
    relative = path.relative_to(RESEARCH) if path.is_absolute() else path
    return {'file': '../' + RESEARCH.name + '/' + relative.as_posix(), 'sha256': digest}


def expected_adapter(filename, index, documents):
    package = documents[filename]
    source = package['sources'][index]
    is_sa = filename == 'research-sa.json'
    if is_sa:
        dates = [{'kind': source['date_kind'], 'value': source['printed_date'],
                  'printed_text': source['printed_date_literal']}]
        receipts = [{'origin_ref': frozen_ref(filename, '/visual_receipts/' + str(i)),
            'page': receipt['page'], 'complete_page': receipt['complete_page'],
            'render_ref': binary_ref(receipt['render_path'], receipt['sha256']),
            'inspected_on': receipt['inspected_on']}
            for i, receipt in enumerate(package['visual_receipts']) if receipt['source_id'] == source['id']]
    else:
        dates = source['document_date_observations']
        receipts = [{'origin_ref': frozen_ref(filename, '/sources/' + str(index) + '/visual_inspection/receipts/' + str(i)),
            'page': receipt['page'], 'complete_page': receipt['complete_page'],
            'render_ref': binary_ref(receipt['path'], receipt['sha256']),
            'inspected_on': source['visual_inspection']['observed_on']}
            for i, receipt in enumerate(source['visual_inspection']['receipts'])]
    return {'catalogue_source_id': 'b20-' + source['id'], 'research_source_id': source['id'],
        'origin_ref': frozen_ref(filename, '/sources/' + str(index)),
        'source_pdf_ref': binary_ref(source['archived_path'] if is_sa else source['archive_path'], source['sha256']),
        'original_access_state': source['access_state'], 'original_observed_on': DATE,
        'date_observations': dates, 'visual_receipts': receipts,
        'full_document_previously_read': True if is_sa else source['visual_inspection']['full_document_read'],
        'new_read_claimed': False, 'new_visual_inspection_claimed': False,
        'remote_byte_equality_verified': False, 'dates_establish_position_validity': False}


def validate_adapters(adapters, documents, check_files=True):
    errors = []
    require(errors, set(adapters) == {'recorded_on', 'new_source_reads_claimed', 'new_visual_inspections_claimed',
        'adapters', 'comparison_not_projected', 'limits'}, 'adapters:closed-fields')
    for key, value in {'recorded_on': DATE, 'new_source_reads_claimed': 0,
                       'new_visual_inspections_claimed': 0}.items():
        require(errors, exact(adapters.get(key), value), 'adapters:' + key)
    expected = [expected_adapter(f, i, documents) for f, i in
                [('research-sa.json', 0), ('research-sa.json', 1), ('research-nt.json', 0), ('research-nt.json', 2)]]
    require(errors, exact(adapters['adapters'], expected), 'adapters:exact-four-projections')
    earlier = documents['research-nt.json']['sources'][1]
    comparisons = adapters['comparison_not_projected']
    require(errors, len(comparisons) == 1, 'adapters:one-comparison-only-source')
    for comparison in comparisons:
        require(errors, set(comparison) == {'research_source_id', 'origin_ref', 'source_pdf_ref', 'reason'}, 'adapters:comparison-fields')
        for key, value in {'research_source_id': 'nt-local-dtf-2022',
            'origin_ref': frozen_ref('research-nt.json', '/sources/1'),
            'source_pdf_ref': binary_ref(earlier['archive_path'], earlier['sha256'])}.items():
            require(errors, exact(comparison.get(key), value), 'adapters:comparison:' + key)
        require(errors, isinstance(comparison.get('reason'), str) and bool(comparison['reason'].strip()), 'adapters:comparison-reason')
    if check_files:
        for adapter in adapters['adapters']:
            refs = [adapter['source_pdf_ref']] + [r['render_ref'] for r in adapter['visual_receipts']]
            for ref in refs:
                require(errors, sha(safe(ref['file'], HERE)) == ref['sha256'], 'adapters:retained-binary:' + ref['file'])
        for comparison in comparisons:
            ref = comparison['source_pdf_ref']
            require(errors, sha(safe(ref['file'], HERE)) == ref['sha256'], 'adapters:retained-comparison:' + ref['file'])
    return errors


def validate_approval(approval, documents):
    errors = []
    expected = {'schema_version': '0.1.0', 'recorded_on': DATE,
        'approval_actor': 'user', 'recommendation_actor': ACTOR,
        'user_instruction': 'C1-C10 approved',
        'approved_recommendations': {'file': '../' + RESEARCH.name + '/recommendations.json',
                                     'sha256': RECOMMENDATIONS_SHA},
        'approved_decisions': DECISIONS,
        'approved_additional_description_candidates': [p['candidate_id'] for p in approved_candidates(documents)
            if p['proposal_kind'] != 'corroborating_source_observation'],
        'approved_corroboration_candidates': list(CORROBORATIONS),
        'retained_holds': HOLDS, 'boundaries': BOUNDARIES}
    require(errors, set(approval) == set(expected) | {'retained_questions', 'scope'}, 'approval:closed-fields')
    for key, value in expected.items():
        require(errors, exact(approval.get(key), value), 'approval:' + key)
    questions = approval['retained_questions']
    expected_questions = [('C1', 'gpo-0243'), ('C3', 'gpo-0245'), ('C4', 'gpo-0247'), ('C10', None)]
    require(errors, [(q['decision_id'], q['position_id']) for q in questions] == expected_questions, 'approval:retained-identity-questions')
    for question in questions:
        require(errors, set(question) == {'decision_id', 'position_id', 'scope'} and
                isinstance(question['scope'], str) and bool(question['scope'].strip()), 'approval:retained-question-fields')
    require(errors, 'Acting' in questions[2]['scope'], 'approval:historical-acting-retained')
    return errors


def prefixed_refs(refs):
    return [{**ref, 'file': '../' + RESEARCH.name + '/' + ref['file']} for ref in refs]


def validate_application(approval, ledger, additions, documents=None):
    """Approval and sidecar semantics checked independently of assembler equality."""
    documents = research() if documents is None else documents
    errors = validate_approval(approval, documents)
    proposals = approved_candidates(documents)
    recommendations = documents['recommendations.json']['decisions']
    admitted = [p for p in proposals if p['candidate_id'] not in CORROBORATIONS]
    ids = {p['candidate_id']: POSITION_IDS[i] for i, p in enumerate(admitted)}
    parent_positions = {p['id']: p for p in read(PARENT / 'catalog.json')['positions']}
    expected_top = {'schema_version': '0.1.0', 'recorded_on': DATE,
        'recommendation_actor': ACTOR, 'approval_actor': 'user', 'approval_ref': 'approval.json',
        'classification_pending_candidate_ids': [cid for cid, mapping in MAPPINGS.items() if mapping == 'unclassified_public_position'],
        'continuing_holds': HOLDS, 'aliases_approved': [], 'identity_cases_decided': 0,
        'authority_edges_added': 0, 'new_source_reads_claimed': 0,
        'historical_ledgers_unchanged': True, 'boundaries': BOUNDARIES,
        'counts': {'approved_decisions': 10, 'unique_proposal_applications': 22,
            'new_descriptions': 19, 'corroborating_observations': 3,
            'inherited_records_rewritten': 0, 'new_templates': 0, 'new_contexts': 0}}
    require(errors, set(ledger) == set(expected_top) | {'decisions', 'proposal_applications',
        'corroboration_storage', 'preserved_historical_comparisons', 'classification_note', 'supersession_scope'}, 'ledger:closed-fields')
    for key, value in expected_top.items():
        require(errors, exact(ledger.get(key), value), 'ledger:' + key)
    require(errors, [d['decision_id'] for d in ledger['decisions']] == DECISIONS, 'ledger:closed-ten-decisions')
    for index, (decision, prior) in enumerate(zip(ledger['decisions'], recommendations)):
        cid = prior['id']
        expected = {'decision_id': cid, 'approval_status': 'approved_by_user',
            'decision_applied': True, 'approved_on': DATE,
            'recommendation_ref': frozen_ref('recommendations.json', '/decisions/' + str(index)),
            'recommendation': prior['recommendation'], 'rationale': prior['rationale'],
            'related_candidate_ids': prior['candidate_refs'],
            'added_position_ids': [ids[c] for c in prior['candidate_refs'] if c in ids],
            'corroboration_candidate_ids': [c for c in prior['candidate_refs'] if c in CORROBORATIONS],
            'inherited_position_id': prior['position_id'],
            'outcome': 'retain_historical_description_and_unresolved_role_question' if cid == 'C3' else
                       'apply_bounded_sample_close_visual_access_hold' if index >= 6 else
                       'apply_scoped_source_treatment_preserve_historical_record',
            'visual_access_hold_closed': index >= 6,
            'identity_hold_retained': cid in ('C1', 'C3', 'C4', 'C10'),
            'identity_outcome': None, 'evidence_refs': prefixed_refs(prior['evidence_refs'])}
        require(errors, set(decision) == set(expected), 'ledger:decision:' + cid + ':closed-fields')
        for key, value in expected.items():
            require(errors, exact(decision.get(key), value), 'ledger:decision:' + cid + ':' + key)
    applications = ledger['proposal_applications']
    require(errors, [p['candidate_id'] for p in applications] == [p['candidate_id'] for p in proposals], 'ledger:closed-unique-twenty-two-applications')
    for index, (application, prior) in enumerate(zip(applications, proposals)):
        cid = prior['candidate_id']
        is_new = cid not in CORROBORATIONS
        old_id = CORROBORATIONS.get(cid)
        expected = {'candidate_id': cid, 'description': prior['description'], 'body_id': prior['body_id'],
            'institution_key': prior['institution_key'],
            'outcome': 'admit_source_description' if is_new else 'accept_corroborating_observation',
            'decision_applied': True, 'approval_actor': 'user', 'approved_on': DATE,
            'approved_under': [d['id'] for d in recommendations if cid in d['candidate_refs']],
            'catalogue_record_created': is_new, 'new_position_id': ids.get(cid), 'existing_position_id': old_id,
            'accepted_scope': 'published_source_description_only' if is_new else 'dated_label_comparison_only',
            'role_type_ids': [MAPPINGS[cid]] if is_new else parent_positions[old_id]['role_type_ids'],
            'classification_is_analyst_proposed': True, 'classification_approved_as_legal_fact': False,
            'catalogue_source_id': 'b20-' + source_for_candidate(prior, documents),
            'observed_on': DATE, 'source_date': prior['source_date'],
            'valid_from': None, 'valid_to': None, 'currentness': None,
            'recommendation_ref': frozen_ref('recommendations.json', '/candidate_proposals/' + str(index)),
            'evidence_refs': prefixed_refs(prior['evidence_refs']),
            'compared_position_ids': prior['compared_position_ids'], 'inherited_records_rewritten': False,
            'identity_outcome': None, 'alias_approved': False, 'authority_edges_added': 0}
        require(errors, set(application) == set(expected) | {'classification_treatment', 'limits'}, 'ledger:proposal:' + cid + ':closed-fields')
        for key, value in expected.items():
            require(errors, exact(application.get(key), value), 'ledger:proposal:' + cid + ':' + key)
        for key in ('classification_treatment', 'limits'):
            require(errors, isinstance(application.get(key), str) and bool(application[key].strip()), 'ledger:proposal:' + cid + ':' + key)
        if not is_new:
            require(errors, application['classification_treatment'] == 'No reclassification: inherited record and role template remain unchanged.',
                    'ledger:proposal:' + cid + ':corroboration-does-not-reclassify')
    historical = {'sa_position_ids': ['gpo-0243', 'gpo-0244', 'gpo-0245', 'gpo-0247', 'gpo-0248', 'gpo-0249'],
        'qualifier_reference': {'file': '../sa-nt-chart-review.2026-10-08/historical-comparison.json',
            'sha256': 'c00d34f264dda0589abed32d18e164ceedb95a0fa88b9f3ac197382706dcc792',
            'pointer': '/qualifier_observation'},
        'nt_comparison_reference': frozen_ref('research-nt.json', '/historical_comparisons'),
        'historical_combined_entry_unchanged': True, 'acting_qualifier_preserved': True,
        'dpc_a_prefix_unexpanded': True}
    require(errors, exact(ledger['preserved_historical_comparisons'], historical), 'ledger:historical-qualifiers-and-comparisons')
    require(errors, 'do not append evidence to or rewrite' in ledger['corroboration_storage'], 'ledger:sidecar-only-corroborations')
    require(errors, 'classification-pending' in ledger['classification_note'], 'ledger:classification-pending-boundary')
    return errors


def validate_catalog(data=None, additions=None, approval=None, adapters=None, ledger=None,
                     baseline=None, check_parent=True, check_files=True):
    errors = []
    try:
        catalog = supplied(data, 'catalog.json')
        additions = supplied(additions, 'additions.json')
        approval = supplied(approval, 'approval.json')
        adapters = supplied(adapters, 'source-adapters.json')
        ledger = supplied(ledger, 'application-ledger.json')
        baseline = supplied(baseline, 'preservation-baseline.json')
        inputs = dict(zip(INPUT_FILES, (approval, baseline, additions, adapters, ledger)))
        parent = read(PARENT / 'catalog.json')
        documents = research()
        require(errors, sha(PARENT / 'catalog.json') == PARENT_SHA, 'parent:catalogue-seal')
        require(errors, sha(SCHEMA_PATH) == SCHEMA_SHA, 'schema:file-seal')
        for filename, digest in RESEARCH_HASHES.items():
            require(errors, sha(RESEARCH / filename) == digest, 'research:file-seal:' + filename)
        if check_files:
            errors.extend(input_seals(inputs))
        schema = read(SCHEMA_PATH)
        Draft202012Validator.check_schema(schema)
        errors.extend('schema:' + e.json_path + ':' + str(e.validator) + ':' + e.message[:300]
            for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(catalog))
        for key in parent.keys() - {'positions', 'sources', 'coverage', 'created_on'}:
            require(errors, exact(catalog[key], parent[key]), 'inheritance:' + key)
        require(errors, catalog['created_on'] == DATE, 'catalogue:snapshot-date')
        require(errors, set(additions) == {'positions', 'role_types', 'bodies', 'sources'}, 'additions:closed-field-set')
        require(errors, additions['role_types'] == [], 'additions:no-template-changes')
        require(errors, additions['bodies'] == [], 'additions:no-context-changes')
        for key, start, total in [('positions', 642, 661), ('sources', 663, 667)]:
            require(errors, exact(catalog[key][:start], parent[key]), 'inheritance:' + key)
            require(errors, exact(catalog[key][start:], additions[key]), 'additions:' + key)
            require(errors, len(catalog[key]) == total, 'catalogue:count:' + key)
        proposals = approved_candidates(documents)
        admitted = [p for p in proposals if p['proposal_kind'] != 'corroborating_source_observation']
        require(errors, len(proposals) == 22 and len(admitted) == 19, 'research:proposal-counts')
        require(errors, [r['id'] for r in additions['positions']] == POSITION_IDS, 'positions:closed-nineteen-id-universe')
        for index, (row, proposal) in enumerate(zip(additions['positions'], admitted)):
            cid = proposal['candidate_id']
            body, jurisdiction = CONTEXTS[proposal['institution_key']]
            expected = {'id': POSITION_IDS[index], 'title': proposal['description'], 'body_id': body,
                'jurisdiction_id': jurisdiction, 'government_level': 'state' if jurisdiction == 'SA' else 'territory',
                'record_kind': 'identifiable_position',
                'position_form': 'office' if cid == 'nt-cmc-01' else 'organisational_job',
                'role_type_ids': [MAPPINGS[cid]],
                'function_facets': ['unknown'] if cid == 'nt-cmc-01' else ['administration'],
                'classification_status': 'analyst_proposed', 'identity_status': 'provisional',
                'canonical_entity_id': None, 'existence_basis': 'public_source_description',
                'current_status': 'not_assessed', 'vacancy_status': 'not_assessed', 'observed_on': DATE,
                'valid_from': None, 'valid_to': None, 'capacity': None, 'pool_boundary': None, 'review_status': 'unreviewed'}
            for key, value in expected.items():
                require(errors, exact(row.get(key), value), 'position:' + cid + ':' + key)
            evidence = [{'source_id': 'b20-' + source_for_candidate(proposal, documents),
                'locator': locator_for_candidate(proposal, documents), 'claim_scope': 'existence_and_label_only'}]
            require(errors, exact(row['evidence'], evidence), 'position:' + cid + ':exact-evidence')
            if MAPPINGS[cid] == 'unclassified_public_position':
                require(errors, 'Classification remains pending.' in row['limitations'] and
                    'bookkeeping only' in row['limitations'], 'position:' + cid + ':unclassified-limits')
            for compared in proposal['compared_position_ids']:
                require(errors, compared in row['limitations'], 'position:' + cid + ':historical-comparison-retained')
            detail = candidate_evidence(proposal, documents)
            if cid == 'sa-dpc-03':
                require(errors, detail['qualifier']['treatment'] in row['limitations'], 'position:literal-A-prefix-retained')
        require(errors, [s['id'] for s in additions['sources']] == ['b20-' + sid for sid in SOURCE_IDS], 'sources:closed-four-observations')
        for row, (filename, index) in zip(additions['sources'],
                [('research-sa.json', 0), ('research-sa.json', 1), ('research-nt.json', 0), ('research-nt.json', 2)]):
            source = documents[filename]['sources'][index]
            for key, value in {'id': 'b20-' + source['id'],
                'url': source.get('official_route', source.get('url')),
                'accessed_on': DATE, 'access_state': 'pdf_read'}.items():
                require(errors, exact(row.get(key), value), 'source:' + source['id'] + ':' + key)
            limitation = source['limits'] if isinstance(source['limits'], str) else ' '.join(source['limits'])
            require(errors, limitation in row['limits'], 'source:' + source['id'] + ':inherited-limits')
            require(errors, 'no new read or inspection is claimed' in row['limits'], 'source:' + source['id'] + ':no-new-read')
        expected_coverage = copy.deepcopy(parent['coverage'])
        families = {f['id']: f['domain'] for f in parent['families']}
        templates = {t['id']: families[t['family_id']] for t in parent['role_types']}
        for row in additions['positions']:
            for domain in sorted({templates[t] for t in row['role_type_ids']}):
                cell = next(c for c in expected_coverage if (c['jurisdiction_id'], c['domain']) == (row['jurisdiction_id'], domain))
                cell['record_ids'].append(row['id'])
                for evidence in row['evidence']:
                    if evidence['source_id'] not in cell['source_ids']:
                        cell['source_ids'].append(evidence['source_id'])
        require(errors, exact(catalog['coverage'], expected_coverage), 'coverage:exact-append-only-three-cells')
        errors.extend(validate_adapters(adapters, documents, check_files))
        errors.extend(validate_application(approval, ledger, additions, documents))
        assembler = module('b20_assembler', HERE / 'assemble_batch.py')
        generated = assembler.prepare()
        require(errors, exact(additions, generated['additions']), 'reproduction:additions')
        require(errors, exact(adapters, generated['source-adapters']), 'reproduction:adapters')
        require(errors, exact(catalog, assembler.build()), 'reproduction:catalogue')
        if not errors:
            # Private compatibility projection for the original structural gate;
            # source PDF states above remain unchanged and separately validated.
            projected = copy.deepcopy(catalog)
            projected['schema_version'] = '0.1.0'
            for source in projected['sources']:
                if source['access_state'] == 'pdf_read':
                    source['access_state'] = 'html_read'
            errors.extend(module('b20_core', CORE / 'validate.py').validate_catalog(projected, read(CORE / 'schema.json')))
        if check_parent:
            for label, result in parent_gates().items():
                if result.get('ok') is not True:
                    errors.extend(label + ':' + e for e in result.get('errors', ['gate-failed']))
    except (OSError, ValueError, KeyError, TypeError, IndexError, StopIteration) as exc:
        errors.append('input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def parent_gates():
    return {
        'parent_batch19': module('b20_parent_gate', PARENT / 'validate_batch.py').validate_release(),
        'frozen_supplement': module('b20_supplement_gate', RESEARCH / 'validate_review.py').validate(),
    }


def summary():
    catalog = read(HERE / 'catalog.json')
    return {'descriptions': len(catalog['positions']),
        'identifiable_descriptions': sum(r['record_kind'] == 'identifiable_position' for r in catalog['positions']),
        'pools': sum(r['record_kind'] != 'identifiable_position' for r in catalog['positions']),
        'role_templates': len(catalog['role_types']),
        'used_role_templates': len({t for p in catalog['positions'] for t in p['role_type_ids']}),
        'contexts': len(catalog['bodies']), 'sources': len(catalog['sources']),
        'sources_by_access': dict(Counter(r['access_state'] for r in catalog['sources'])),
        'new_descriptions': 19, 'corroborating_observations': 3,
        'new_templates': 0, 'new_contexts': 0, 'adopted_pdf_source_observations': 4,
        'historical_comparison_only_pdfs': 1, 'new_source_reads': 0,
        'new_descriptions_with_classification_pending': 4,
        'coverage': dict(Counter(r['status'] for r in catalog['coverage'])),
        'continuing_holds': HOLDS, 'individual_identity_cases_approved': 0,
        'aliases_approved': 0, 'canonical_import': False}


def dependencies():
    receipt = read(RESEARCH / 'verification.json')
    # Include every nested retained binary and render, not only JSON metadata.
    research_files = [safe(entry['path']) for entry in receipt['files']
                      if safe(entry['path']).is_relative_to(RESEARCH)]
    return ([SCHEMA_PATH] + [PARENT / f for f in ('catalog.json', 'verification.json', 'batch-manifest.json', 'validate_batch.py')]
            + research_files + [RESEARCH / 'verification.json']
            + [HERE / f for f in INPUT_FILES] + [HERE / 'assemble_batch.py'])


def validate_manifest(manifest=None):
    errors = []
    try:
        manifest = supplied(manifest, 'batch-manifest.json')
        expected = {str(path.relative_to(ROOT)) for path in dependencies()}
        actual = [entry['path'] for entry in manifest['dependencies']]
        require(errors, set(actual) == expected and len(actual) == len(expected), 'manifest:dependency-set')
        for entry in manifest['dependencies']:
            require(errors, set(entry) == {'path', 'sha256'}, 'manifest:dependency-fields')
            require(errors, sha(safe(entry['path'])) == entry['sha256'], 'manifest:hash:' + entry['path'])
        require(errors, exact(manifest['counts'], summary()), 'manifest:counts')
        require(errors, manifest['added_position_ids'] == POSITION_IDS, 'manifest:position-ids')
        require(errors, manifest['continuing_holds'] == HOLDS, 'manifest:holds')
        require(errors, manifest['batch'] == 20 and manifest['recorded_on'] == DATE, 'manifest:batch-and-date')
        require(errors, manifest['approval_file'] == 'approval.json', 'manifest:approval-file')
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append('manifest:input:' + type(exc).__name__ + ':' + str(exc))
    return errors


def validate_release(catalog=None):
    errors = validate_catalog(catalog, check_parent=False)
    checks = {'preservation': preservation()}
    errors.extend(checks['preservation']['errors'])
    for label, result in parent_gates().items():
        checks[label] = result
        if result.get('ok') is not True:
            errors.extend(label + ':' + e for e in result.get('errors', ['gate-failed']))
    errors.extend(validate_manifest())
    return {'ok': not errors, 'errors': errors, 'checks': checks,
            'summary': summary() if not errors else None}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=HERE / 'catalog.json')
    args = parser.parse_args()
    result = validate_release(read(args.catalog))
    print(json.dumps(result, indent=2))
    raise SystemExit(not result['ok'])
