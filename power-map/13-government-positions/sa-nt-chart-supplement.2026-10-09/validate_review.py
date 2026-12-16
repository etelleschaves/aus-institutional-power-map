"""Read-only local-PDF supplement gate. No catalogue-application API.

Release mode binds normalized research, retained source binaries, inspected-page
renders, and all earlier receipts. It does not approve P's recommendations or
prove office continuity, legal authority, staffing, or present-day currentness.
"""
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AREA = HERE.parent
PRIOR = AREA / 'sa-nt-chart-review.2026-10-08'
CATALOGUE = AREA / 'population-batch-19.2026-10-08'
DATE = '2026-10-09'
CATALOGUE_SHA = '48bf284546143f4479a527ad8ffbb0c7294085750be9ca32d97db3d9ad6ec07d'
PRIOR_RECEIPT_SHA = 'bedc66ccbd76601d58ea4f238dbeb753e6e1f2609f755daad63f895b85f54f9f'
INPUT_FILES = ('scope.json', 'preservation-baseline.json', 'research-sa.json', 'research-nt.json', 'recommendations.json')
# Populated only after independent semantic review, never by this validator.
INPUT_HASHES = {
    "scope.json": "fbadd092995d90605b3792c25ec2f63499aa05a6898ac4f1a40e01b44186faec",
    "preservation-baseline.json": "bff7be7539879e731afaccdf666332711b53c9aa01d3eb7b1d5af31e2bf37032",
    "research-sa.json": "67446f0bb371703623fb76a8b22d88af894c00dd0c6f853ef518611e7aec026a",
    "research-nt.json": "360203872235f8654a1cb81468210226ea3a0559bafad1ed9850ae2573b8a4b2",
    "recommendations.json": "adc0d9adbb698f9b1097df9d508839df16d02328f4e7221cf7692cc0345bd3fa"
}
ACTOR = {'kind': 'assistant', 'role': 'P', 'human_review_claimed': False}
CONTEXTS = {'sa_premier_cabinet': 'gpb-0122', 'sa_treasury_finance': 'gpb-0123',
            'nt_cmc': 'gpb-0127', 'nt_dtf': 'gpb-0128'}
COMPARISONS = ['gpo-0243', 'gpo-0244', 'gpo-0245', 'gpo-0247', 'gpo-0248', 'gpo-0249']
BOUNDARIES = {'catalogue_changed': False, 'catalogue_descriptions': 642,
              'new_position_ids_allocated': False, 'holders_retained': False,
              'identity_cases_decided': 0, 'aliases_approved': False,
              'authority_edges_added': False, 'canonical_changed': False,
              'database_writes': False, 'outreach': 'prohibited', 'mcp_deployment': False}


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def exact(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def require(errors, condition, message):
    if not condition:
        errors.append(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def digest(value):
    return isinstance(value, str) and re.fullmatch('[a-f0-9]{64}', value) is not None


def safe(value, base=ROOT):
    path = (base / value).resolve()
    if not path.is_relative_to(base):
        raise ValueError('out-of-scope dependency: ' + value)
    return path


def pointer(document, value):
    if not nonempty(value) or not value.startswith('/'):
        raise ValueError('nonempty JSON pointer required')
    for part in value[1:].split('/'):
        part = part.replace('~1', '/').replace('~0', '~')
        document = document[int(part)] if isinstance(document, list) else document[part]
    return document


def no_application(value, prefix='input'):
    """Structured claims cannot silently turn a proposal into an admission."""
    errors = []
    null_fields = {'new_position_id', 'proposed_position_id', 'holder', 'valid_from', 'valid_to',
                   'position_valid_from', 'position_valid_to', 'canonical_entity_id',
                   'identity_outcome', 'currentness', 'approval_actor', 'approval', 'capacity'}
    false_fields = {'applied', 'catalogue_changed', 'new_position_ids_allocated', 'holders_retained',
                    'identity_changes', 'aliases_approved', 'authority_edges_added', 'canonical_changed',
                    'database_writes', 'mcp_deployment', 'outreach_performed', 'human_review_claimed',
                    'currentness_inferred', 'validity_dates_inferred', 'catalogue_record_created', 'aliases_added'}
    zero_fields = {'identity_cases_decided', 'applied_descriptions', 'admissions'}
    if isinstance(value, dict):
        for key, child in value.items():
            label = prefix + '/' + key
            if key in null_fields:
                require(errors, child is None, label + ':must-remain-null')
            if key in false_fields:
                require(errors, child is False, label + ':must-remain-false')
            if key in zero_fields:
                require(errors, type(child) is int and child == 0, label + ':must-remain-zero')
            if key in ('current_status', 'vacancy_status'):
                require(errors, child == 'not_assessed', label + ':not-assessed')
            if key in ('authority_edges', 'aliases', 'holders', 'new_position_ids'):
                require(errors, child == [], label + ':must-remain-empty')
            if key in ('review_status', 'approval_status', 'decision_status'):
                require(errors, child == 'pending_user_review', label + ':pending')
            errors.extend(no_application(child, label))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            errors.extend(no_application(child, prefix + '/' + str(index)))
    return errors


def preservation(baseline, check_files=True):
    errors, counts = [], {'receipts': 0, 'package_files': 0, 'canonical_files': 0}
    previous = read(PRIOR / 'preservation-baseline.json')
    expected = previous['receipts'] + [{
        'path': str((PRIOR / 'verification.json').relative_to(ROOT)),
        'sha256': PRIOR_RECEIPT_SHA, 'files_checked': 9, 'failures': []}]
    require(errors, exact(baseline['receipts'], expected), 'preservation:closed-receipt-chain')
    require(errors, baseline['recorded_on'] == DATE, 'preservation:date')
    require(errors, baseline['recorded_package_files'] == 373, 'preservation:recorded-count')
    require(errors, exact(baseline['canonical_files'], previous['canonical_files']), 'preservation:canonical-universe')
    require(errors, exact(baseline['catalogue_baseline'], previous['catalogue_baseline']), 'preservation:catalogue-baseline')
    require(errors, baseline['navigation_before'] == {
        'path': 'power-map/13-government-positions/README.md',
        'sha256': 'f268212bea33e25602af6ecdd0d5f5082d388dddc29c795779dc75babe5114e5'}, 'preservation:navigation-start')
    if not check_files:
        return errors, counts
    for record in baseline['receipts']:
        path = safe(record['path'])
        require(errors, sha(path) == record['sha256'], 'preservation:receipt-hash:' + record['path'])
        counts['receipts'] += 1
        entries = [r for r in read(path)['files'] if safe(r['path']).parent == path.parent]
        require(errors, len(entries) == record['files_checked'], 'preservation:receipt-file-count:' + record['path'])
        for entry in entries:
            require(errors, sha(safe(entry['path'])) == entry['sha256'], 'preservation:package-file:' + entry['path'])
            counts['package_files'] += 1
    for record in baseline['canonical_files']:
        require(errors, sha(safe(record['path'])) == record['sha256'], 'preservation:canonical-file:' + record['path'])
        counts['canonical_files'] += 1
    require(errors, counts == {'receipts': 26, 'package_files': 373, 'canonical_files': 5}, 'preservation:actual-counts')
    require(errors, sha(CATALOGUE / 'catalog.json') == CATALOGUE_SHA, 'preservation:catalogue-hash')
    return errors, counts


def validate_scope(document):
    errors = []
    expected = {'schema_version': '0.1.0', 'recorded_on': DATE,
                'status': 'research_complete_decisions_pending', 'actor': ACTOR,
                'approval_actor': None, 'applied': False,
                'inherited_sa_comparisons': COMPARISONS,
                'unchanged_holds': ['R10', 'R11'], 'boundaries': BOUNDARIES}
    for field, value in expected.items():
        require(errors, exact(document.get(field), value), 'scope:' + field)
    require(errors, {r['key']: r['body_id'] for r in document['institutions']} == CONTEXTS,
            'scope:institution-contexts')
    require(errors, len(document['institutions']) == 4, 'scope:institution-count')
    selection = document['candidate_selection']
    require(errors, selection['maximum_per_institution'] == 6 and
            selection['corroboration_is_not_new_admission'] is True, 'scope:candidate-cap')
    require(errors, document['evidence_scope']['supplied_pdf_count'] == 5 and
            document['evidence_scope']['entire_annual_report_reviewed'] is False,
            'scope:bounded-pdf-review')
    return errors


def source_binary(source, errors, label, check_files):
    original = Path(source['original_path'])
    archive = safe(source['archive_path'], HERE)
    require(errors, original.parent == Path('<local-workspace>'), label + ':original-folder')
    require(errors, archive.parent == HERE / 'evidence/sources', label + ':archive-folder')
    require(errors, original.name == archive.name and archive.suffix == '.pdf', label + ':pdf-filename')
    require(errors, digest(source['sha256']), label + ':binary-digest')
    require(errors, type(source['bytes']) is int and source['bytes'] > 0, label + ':binary-size')
    if check_files:
        for path in (original, archive):
            require(errors, sha(path) == source['sha256'], label + ':binary-hash:' + str(path))
            require(errors, path.stat().st_size == source['bytes'], label + ':binary-bytes:' + str(path))
            with path.open('rb') as stream:
                require(errors, stream.read(5) == b'%PDF-', label + ':pdf-signature:' + str(path))


def render_file(record, errors, label, check_files):
    path = safe(record['path'], HERE)
    require(errors, path.parent in (HERE / 'evidence/sa', HERE / 'evidence/nt'), label + ':render-folder')
    require(errors, path.suffix == '.png' and digest(record['sha256']), label + ':render-digest')
    require(errors, type(record['page']) is int and record['page'] > 0, label + ':render-page')
    if check_files:
        require(errors, sha(path) == record['sha256'], label + ':render-hash:' + record['path'])
        with path.open('rb') as stream:
            require(errors, stream.read(8) == b'\x89PNG\r\n\x1a\n', label + ':png-signature')


def evidence_refs(refs, inputs, errors, label, check_files):
    require(errors, isinstance(refs, list) and bool(refs), label + ':evidence-required')
    seen = set()
    for ref in refs:
        require(errors, set(ref) == {'file', 'pointer', 'sha256'}, label + ':evidence-fields')
        name = ref['file']
        require(errors, name in ('research-sa.json', 'research-nt.json'), label + ':evidence-file')
        require(errors, digest(ref['sha256']), label + ':evidence-digest')
        key = (name, ref['pointer'])
        require(errors, key not in seen, label + ':duplicate-evidence')
        seen.add(key)
        if check_files:
            require(errors, sha(HERE / name) == ref['sha256'], label + ':evidence-hash')
        require(errors, isinstance(pointer(inputs[name], ref['pointer']), dict), label + ':evidence-object')


def old_ref(ref, errors, label, check_files):
    path = safe(str((HERE / ref['path']).relative_to(ROOT)))
    require(errors, path.parent in (PRIOR, CATALOGUE), label + ':historical-package')
    require(errors, digest(ref['sha256']), label + ':historical-digest')
    if check_files:
        require(errors, sha(path) == ref['sha256'], label + ':historical-hash')
    return pointer(read(path), ref['pointer'])


def validate_sa(sa, errors, check_files):
    require(errors, sa['recorded_on'] == DATE and sa['status'] == 'visual_review_complete_recommendations_pending', 'SA:status')
    require(errors, sa['provenance']['actor'] == ACTOR, 'SA:actor')
    require(errors, sa['provenance']['normalized_holder_values_retained'] is False and
            sa['provenance']['unaltered_source_files_contain_public_names'] is True, 'SA:source-name-distinction')
    expected_sources = ['sa-dpc-local-20261009', 'sa-dtf-local-20261009']
    expected_dates = ['2026-09-10', '2026-09-14']
    require(errors, [s['id'] for s in sa['sources']] == expected_sources, 'SA:source-universe')
    require(errors, len(sa['visual_receipts']) == 2, 'SA:render-count')
    receipts = {r['id']: r for r in sa['visual_receipts']}
    sources = {s['id']: s for s in sa['sources']}
    for i, source in enumerate(sa['sources']):
        label = 'SA:source:' + source['id']
        normalized = {'original_path': source['supplied_original_path'], 'archive_path': source['archived_path'],
                      'sha256': source['sha256'], 'bytes': source['size_bytes']}
        source_binary(normalized, errors, label, check_files)
        require(errors, source['printed_date'] == expected_dates[i] and
                source['page_count'] == 1 and source['complete_pages_visually_inspected'] == [1], label + ':scoped-date-and-pages')
        require(errors, all(source[f] == DATE for f in ('observed_on', 'read_on', 'visual_inspected_on')), label + ':inspection-dates')
        require(errors, source['access_state'] == 'local_pdf_complete_page_visually_inspected', label + ':access-state')
        require(errors, len(source['visual_receipt_ids']) == 1, label + ':receipt-required')
        receipt = receipts[source['visual_receipt_ids'][0]]
        require(errors, receipt['source_id'] == source['id'] and receipt['page'] == 1, label + ':scoped-render')
    for receipt in sa['visual_receipts']:
        label = 'SA:render:' + receipt['id']
        render_file(dict(receipt, path=receipt['render_path']), errors, label, check_files)
        require(errors, all(receipt[f] is True for f in ('complete_page', 'title_and_date_legible',
                'selected_title_to_box_associations_legible', 'inspection_completed')), label + ':visual-completion')
        require(errors, receipt['inspected_on'] == DATE and receipt['inspector'] == ACTOR, label + ':inspector')
    require(errors, [r['position_id'] for r in sa['reconciliation_rows']] == COMPARISONS, 'SA:comparison-universe')
    for i, row in enumerate(sa['reconciliation_rows']):
        label = 'SA:comparison:' + row['position_id']
        original = old_ref(row['inherited_reference'], errors, label, check_files)
        require(errors, original['id'] == row['position_id'] and original['title'] == row['inherited_title'], label + ':frozen-title')
        for field in ('prior_review_reference', 'historical_comparison_reference'):
            old_ref(row[field], errors, label, check_files)
        require(errors, row['source_id'] == expected_sources[i // 3] and row['source_date'] == expected_dates[i // 3], label + ':source-date')
        require(errors, row['inherited_date'] == '2025-06-30' and row['identity_status'] == 'undecided', label + ':historical-not-identity')
        require(errors, row['visual_receipt_id'] in receipts and bool(row['visually_verified_labels']), label + ':visual-evidence')
        require(errors, row['review_status'] == 'pending_user_review' and row['applied'] is False, label + ':pending')
    require(errors, sa['reconciliation_rows'][2]['candidate_ids'] == [] and
            sa['reconciliation_rows'][2]['proposed_outcome'] == 'retain_historical_record_no_chart_role_corroboration_hold_identity',
            'SA:policy-unit-not-role')
    combined = sa['reconciliation_rows'][3]
    require(errors, '** Acting' in combined['inherited_qualifier'], 'SA:historical-acting-qualifier')
    old_ref(combined['qualifier_reference'], errors, 'SA:qualifier', check_files)
    expected_ids = [f'sa-dpc-{i:02}' for i in range(1, 5)] + [f'sa-dtf-{i:02}' for i in range(1, 7)]
    require(errors, [c['id'] for c in sa['candidates']] == expected_ids, 'SA:candidate-universe')
    corroborations = {'sa-dpc-04', 'sa-dtf-04', 'sa-dtf-05'}
    for candidate in sa['candidates']:
        label = 'SA:candidate:' + candidate['id']
        source = sources[candidate['source_id']]
        receipt = receipts[candidate['visual_receipt_id']]
        require(errors, receipt['source_id'] == source['id'] and candidate['page'] == receipt['page'], label + ':visual-association')
        require(errors, candidate['source_date'] == source['printed_date'] and candidate['observed_on'] == DATE, label + ':source-date')
        expected_kind = 'corroborating_source_observation' if candidate['id'] in corroborations else 'dated_description_only'
        require(errors, candidate['proposal_kind'] == expected_kind, label + ':corroboration-not-admission')
        require(errors, nonempty(candidate['printed_role_label']) and nonempty(candidate['proposed_description']) and
                nonempty(candidate['visual_locator']), label + ':role-and-locator')
        require(errors, set(candidate['compared_position_ids']).issubset(COMPARISONS), label + ':comparison-links')
    qualified = next(c for c in sa['candidates'] if c['id'] == 'sa-dpc-03')
    require(errors, qualified['printed_role_label'] == 'A/DEPUTY CHIEF EXECUTIVE' and
            qualified['proposed_description'].startswith('A/Deputy') and qualified['qualifier'] is not None, 'SA:printed-A-prefix')


def validate_nt(nt, errors, check_files):
    require(errors, nt['package_id'] == HERE.name and nt['review_date'] == DATE and
            nt['status'] == 'visual_evidence_review_complete_proposals_pending', 'NT:status')
    require(errors, nt['actor'] == {'role': 'P', 'kind': 'assistant_as_reviewer', 'human_review_claimed': False}, 'NT:actor')
    require(errors, nt['preserved_catalogue_descriptions'] == 642, 'NT:catalogue-count')
    require(errors, nt['constraints']['outreach'] is False and nt['constraints']['unchanged_holds'] == ['R10', 'R11'], 'NT:constraints')
    expected_ids = ['nt-local-cmc', 'nt-local-dtf-2022', 'nt-local-dtf-2025']
    require(errors, [s['id'] for s in nt['sources']] == expected_ids, 'NT:source-universe')
    sources = {s['id']: s for s in nt['sources']}
    for i, source in enumerate(nt['sources']):
        label = 'NT:source:' + source['id']
        source_binary(source, errors, label, check_files)
        require(errors, source['observed_on'] == DATE and source['access_state'] == 'local_pdf_visually_inspected', label + ':read-date')
        require(errors, source['page_count'] == (127 if i == 2 else 1), label + ':page-count')
        inspection = source['visual_inspection']
        pages = [1, 11] if i == 2 else [1]
        require(errors, inspection['completed'] is True and inspection['observed_on'] == DATE and
                inspection['pages'] == pages and inspection['full_document_read'] is (i != 2), label + ':bounded-inspection')
        require(errors, [r['page'] for r in inspection['receipts']] == pages, label + ':receipt-pages')
        for receipt in inspection['receipts']:
            render_file(receipt, errors, label, check_files)
            require(errors, receipt['complete_page'] is True and receipt['viewed'] is True, label + ':actual-full-page-view')
        as_at = [r['value'] for r in source['document_date_observations'] if r['kind'] == 'chart_as_at']
        require(errors, as_at == [[None], ['2022-01-01'], ['2025-06-30']][i], label + ':scoped-chart-date')
    require(errors, len(nt['historical_comparisons']) == 8, 'NT:comparison-count')
    for row in nt['historical_comparisons']:
        require(errors, row['earlier']['source_id'] == expected_ids[1] and row['earlier']['page'] == 1 and
                row['later']['source_id'] == expected_ids[2] and row['later']['page'] == 11 and
                row['identity_outcome'] is None, 'NT:comparison:time-not-identity:' + row['id'])
    expected_candidates = [f'nt-cmc-{i:02}' for i in range(1, 7)] + [f'nt-dtf-{i:02}' for i in range(1, 7)]
    require(errors, [c['candidate_id'] for c in nt['candidates']] == expected_candidates, 'NT:candidate-universe')
    for candidate in nt['candidates']:
        label = 'NT:candidate:' + candidate['candidate_id']
        cmc = candidate['institution_key'] == 'nt_cmc'
        source_id = expected_ids[0] if cmc else expected_ids[2]
        require(errors, candidate['chart_as_at'] == (None if cmc else '2025-06-30'), label + ':chart-not-current-date')
        require(errors, candidate['evidence_scope'] == ('undated_chart_description_only' if cmc else 'dated_chart_description_only'), label + ':date-scope')
        require(errors, candidate['exact_title'] in sources[source_id]['role_labels'] and
                candidate['exact_title'] not in ('Chief Executive Officer', 'Under Treasurer'), label + ':explicit-non-head-role')
        require(errors, len(candidate['source_refs']) == 1, label + ':one-period-candidate')
        ref = candidate['source_refs'][0]
        require(errors, ref['source_id'] == source_id and ref['page'] == (1 if cmc else 11) and
                nonempty(ref['locator']), label + ':role-evidence')
    for i, finding in enumerate(nt['institution_findings']):
        head = finding['head_reconciliation']
        require(errors, head['position_id'] == ['gpo-0258', 'gpo-0259'][i] and
                head['observed_title'] == ['Chief Executive Officer', 'Under Treasurer'][i], 'NT:existing-head-not-duplicate')


def validate_recommendations(document, sa, nt, errors, check_files):
    inputs = {'research-sa.json': sa, 'research-nt.json': nt}
    expected = {'recorded_on': DATE, 'status': 'pending_user_review', 'actor': ACTOR,
                'approval_actor': None, 'applied': False, 'identity_cases_decided': 0,
                'review_completion': 'bounded_visual_review_complete',
                'unchanged_holds': ['R10', 'R11'], 'boundaries': BOUNDARIES}
    for field, value in expected.items():
        require(errors, exact(document.get(field), value), 'recommendations:' + field)
    research_rows = [('research-sa.json', i, c) for i, c in enumerate(sa['candidates'])] + [
        ('research-nt.json', i, c) for i, c in enumerate(nt['candidates'])]
    expected_ids = [r.get('id', r.get('candidate_id')) for _, _, r in research_rows]
    proposals = document['candidate_proposals']
    ids = [r['candidate_id'] for r in proposals]
    require(errors, ids == expected_ids and len(ids) == len(set(ids)), 'recommendations:exact-candidate-aggregation')
    require(errors, len(proposals) == 22, 'recommendations:proposal-count')
    counts = Counter(r['institution_key'] for r in proposals)
    require(errors, set(counts) == set(CONTEXTS) and all(n <= 6 for n in counts.values()), 'recommendations:candidate-cap')
    keys = [(r['institution_key'], ' '.join(r['description'].casefold().split())) for r in proposals]
    require(errors, len(keys) == len(set(keys)), 'recommendations:no-double-counted-description')
    proposal_by_id = {r['candidate_id']: r for r in proposals}
    for proposal, (name, index, source) in zip(proposals, research_rows):
        label = 'proposal:' + proposal['candidate_id']
        is_sa = name == 'research-sa.json'
        expected_description = source['proposed_description'] if is_sa else source['exact_title']
        expected_kind = source['proposal_kind'] if is_sa else (
            'undated_description_only' if source['chart_as_at'] is None else 'dated_description_only')
        require(errors, proposal['description'] == expected_description and proposal['proposal_kind'] == expected_kind, label + ':source-faithful')
        require(errors, proposal['institution_key'] == source['institution_key'] and
                proposal['body_id'] == source['body_id'] == CONTEXTS[source['institution_key']], label + ':institution-context')
        require(errors, proposal['source_date'] == (source['source_date'] if is_sa else source['chart_as_at']) and
                proposal['observed_on'] == DATE, label + ':source-date-not-currentness')
        require(errors, proposal['compared_position_ids'] == (source['compared_position_ids'] if is_sa else []), label + ':comparison-scope')
        evidence_refs(proposal['evidence_refs'], inputs, errors, label, check_files)
        require(errors, [(r['file'], r['pointer']) for r in proposal['evidence_refs']] == [(name, '/candidates/' + str(index))], label + ':exact-evidence')
    require(errors, document['counts'] == {'proposal_rows': 22, 'additional_description_proposals': 19,
        'corroborating_source_observations': 3, 'dated_additional_description_proposals': 13,
        'undated_additional_description_proposals': 6, 'applied_descriptions': 0,
        'catalogue_descriptions': 642}, 'recommendations:separate-proposal-counts')
    kinds = Counter(r['proposal_kind'] for r in proposals)
    require(errors, kinds == {'dated_description_only': 13, 'undated_description_only': 6,
                             'corroborating_source_observation': 3}, 'recommendations:actual-proposal-kinds')
    decisions = document['decisions']
    require(errors, [d['id'] for d in decisions] == [f'C{i}' for i in range(1, 11)], 'recommendations:decision-universe')
    institutions = list(CONTEXTS)
    for index, decision in enumerate(decisions):
        label = 'decision:' + decision['id']
        require(errors, decision['status'] == 'pending_user_review' and decision['applied'] is False, label + ':pending')
        if index < 6:
            source = sa['reconciliation_rows'][index]
            require(errors, decision['position_id'] == COMPARISONS[index] and
                    decision['recommendation'] == source['proposed_outcome'], label + ':comparison-outcome')
            name, ptr = 'research-sa.json', '/reconciliation_rows/' + str(index)
            expected_candidates = source['candidate_ids']
            context = source['institution_key']
        else:
            context = institutions[index - 6]
            name = 'research-sa.json' if index < 8 else 'research-nt.json'
            source = inputs[name]['institution_findings'][(index - 6) % 2]
            ptr = '/institution_findings/' + str((index - 6) % 2)
            expected_candidates = source['candidate_ids']
            require(errors, decision['position_id'] is None, label + ':no-position-allocation')
        require(errors, decision['institution_key'] == context, label + ':institution')
        require(errors, decision['candidate_refs'] == expected_candidates and
                len(decision['candidate_refs']) == len(set(decision['candidate_refs'])), label + ':exact-candidate-refs')
        require(errors, all(proposal_by_id[r]['institution_key'] == context for r in decision['candidate_refs']), label + ':no-cross-context-proposal')
        evidence_refs(decision['evidence_refs'], inputs, errors, label, check_files)
        require(errors, [(r['file'], r['pointer']) for r in decision['evidence_refs']] == [(name, ptr)], label + ':exact-evidence')
        require(errors, nonempty(decision['rationale']) and nonempty(decision['recommendation']), label + ':rationale')
    for name, research in inputs.items():
        for finding in research['institution_findings']:
            context = finding['institution_key']
            require(errors, finding['body_id'] == CONTEXTS[context], name + ':finding-context')
            expected_candidates = [p['candidate_id'] for p in proposals if p['institution_key'] == context]
            require(errors, finding['candidate_ids'] == expected_candidates, name + ':finding-candidates')
    duplicate_check = document['catalogue_duplicate_check']
    require(errors, duplicate_check['sha256'] == CATALOGUE_SHA and duplicate_check['heads_duplicated'] is False and
            duplicate_check['existing_head_ids'] == ['gpo-0242', 'gpo-0246', 'gpo-0258', 'gpo-0259'], 'recommendations:head-duplicate-check')


def validate(scope=None, baseline=None, sa=None, nt=None, recommendations=None, check_files=True):
    errors, counts = [], {'preservation_checked': check_files, 'applied_descriptions': 0}
    try:
        values = (scope, baseline, sa, nt, recommendations)
        inputs = {name: read(HERE / name) if value is None else value for name, value in zip(INPUT_FILES, values)}
        scope, baseline, sa, nt, recommendations = [inputs[name] for name in INPUT_FILES]
        if check_files:
            require(errors, set(INPUT_HASHES) == set(INPUT_FILES), 'input:complete-release-seals')
            for name, value in inputs.items():
                require(errors, sha(HERE / name) == INPUT_HASHES.get(name), 'input:file-seal:' + name)
                require(errors, exact(value, read(HERE / name)), 'input:object-seal:' + name)
        for name in ('scope.json', 'research-sa.json', 'research-nt.json', 'recommendations.json'):
            errors.extend(no_application(inputs[name], name))
        errors.extend(validate_scope(scope))
        preservation_errors, counts['preservation'] = preservation(baseline, check_files)
        errors.extend(preservation_errors)
        catalogue = read(CATALOGUE / 'catalog.json')
        for key, number in {'positions': 642, 'role_types': 217, 'bodies': 270, 'sources': 663}.items():
            require(errors, len(catalogue[key]) == number, 'catalogue:' + key)
        ledger = read(CATALOGUE / 'application-ledger.json')
        holds = [r for r in ledger['decisions'] if r['decision_id'] in ('R10', 'R11')]
        require(errors, len(holds) == 2 and all(r['decision'] == 'retain_hold' and r['new_position_id'] is None and
                r['catalogue_record_created'] is False for r in holds), 'catalogue:r10-r11-held')
        validate_sa(sa, errors, check_files)
        validate_nt(nt, errors, check_files)
        validate_recommendations(recommendations, sa, nt, errors, check_files)
        counts.update(catalogue_descriptions=642, supplied_pdfs=5, complete_page_renders=6,
                      institutions=4, sa_comparisons=6, nt_historical_comparisons=8,
                      recommendations=10, proposal_rows=22, additional_description_proposals=19,
                      corroborating_source_observations=3, dated_additional_description_proposals=13,
                      undated_additional_description_proposals=6)
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
        errors.append('input:' + type(exc).__name__ + ':' + str(exc))
    return {'ok': not errors, 'errors': errors, 'counts': counts}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--semantic-only', action='store_true', help='Skip input/file seals; not a release receipt.')
    args = parser.parse_args()
    result = validate(check_files=not args.semantic_only)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
