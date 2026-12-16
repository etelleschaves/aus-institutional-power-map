"""Reproduce the approved C1-C10 source-description application on stdout.

The frozen supplement supplies prior visual observations. This module performs
no new source read, network request, holder extraction, canonical/database write,
identity resolution or file write. Approval is recorded in application-ledger.json.
"""
import argparse
import copy
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
AREA = HERE.parent
PARENT = AREA / 'population-batch-19.2026-10-08'
RESEARCH = AREA / 'sa-nt-chart-supplement.2026-10-09'
SOURCE_SELECTION = [
    ('research-sa.json', 0), ('research-sa.json', 1),
    ('research-nt.json', 0), ('research-nt.json', 2),
]
ROLE_MAPPING = {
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


def research_ref(filename, pointer):
    return {'file': '../'+RESEARCH.name+'/'+filename,
            'sha256': sha(RESEARCH/filename), 'pointer': pointer}


def binary_ref(path, digest):
    resolved = Path(path)
    relative = resolved.relative_to(RESEARCH) if resolved.is_absolute() else resolved
    return {'file': '../'+RESEARCH.name+'/'+relative.as_posix(), 'sha256': digest}


def candidate_rows():
    """Approved proposal order, with corroborations explicitly not allocated IDs."""
    proposals = read(RESEARCH/'recommendations.json')
    research = {n: read(RESEARCH/n) for n in ['research-sa.json', 'research-nt.json']}
    result = []
    next_id = 643
    for i, proposal in enumerate(proposals['candidate_proposals']):
        ref = proposal['evidence_refs'][0]
        detail = research[ref['file']]['candidates'][int(ref['pointer'].split('/')[-1])]
        sid = detail['source_id'] if 'source_id' in detail else detail['source_refs'][0]['source_id']
        admitted = proposal['proposal_kind'] != 'corroborating_source_observation'
        result.append({'candidate_id': proposal['candidate_id'],
            'position_id': f'gpo-{next_id:04d}' if admitted else None,
            'catalogue_source_id': 'b20-'+sid,
            'role_type_id': ROLE_MAPPING[proposal['candidate_id']] if admitted else None,
            'recommendation_ref': research_ref('recommendations.json', f'/candidate_proposals/{i}'),
            'research_ref': research_ref(ref['file'], ref['pointer']),
            'proposal': copy.deepcopy(proposal), 'detail': copy.deepcopy(detail)})
        if admitted:
            next_id += 1
    return result


def prepare():
    """Project four prior local visual observations and nineteen descriptions."""
    research = {n: read(RESEARCH/n) for n in ['research-sa.json', 'research-nt.json']}
    sources, adapters = [], []
    for filename, index in SOURCE_SELECTION:
        package = research[filename]
        s = package['sources'][index]
        is_sa = filename == 'research-sa.json'
        if is_sa:
            title, publisher = s['title'], s['publisher']
            date_observations = [{'kind': s['date_kind'], 'value': s['printed_date'],
                                  'printed_text': s['printed_date_literal']}]
            receipt_pairs = [(i, r) for i, r in enumerate(package['visual_receipts'])
                             if r['source_id'] == s['id']]
            receipts = [{'origin_ref': research_ref(filename, f'/visual_receipts/{i}'),
                         'page': r['page'], 'complete_page': r['complete_page'],
                         'render_ref': binary_ref(r['render_path'], r['sha256']),
                         'inspected_on': r['inspected_on']}
                        for i, r in receipt_pairs]
            locator = 'PDF page 1, complete chart visually inspected in the frozen supplement.'
            limitation = s['limits']
            scope = 'Selected printed role descriptions, title-to-unit associations and the printed chart date.'
            full_document = True
        else:
            title = ('Department of the Chief Minister and Cabinet — Organisational Structure'
                     if s['id'] == 'nt-local-cmc' else
                     'Department of Treasury and Finance — Annual Report 2024-25')
            publisher = ('Department of the Chief Minister and Cabinet, Northern Territory'
                         if s['id'] == 'nt-local-cmc' else
                         'Department of Treasury and Finance, Northern Territory')
            date_observations = copy.deepcopy(s['document_date_observations'])
            receipts = [{'origin_ref': research_ref(filename, f'/sources/{index}/visual_inspection/receipts/{i}'),
                         'page': r['page'], 'complete_page': r['complete_page'],
                         'render_ref': binary_ref(r['path'], r['sha256']),
                         'inspected_on': s['visual_inspection']['observed_on']}
                        for i, r in enumerate(s['visual_inspection']['receipts'])]
            locator = ('PDF page 1, complete undated chart visually inspected in the frozen supplement.'
                       if s['id'] == 'nt-local-cmc' else
                       'PDF page 1 (cover) and PDF/printed page 11 (Organisation, At 30 June 2025), '
                       'complete selected pages visually inspected in the frozen supplement; remaining pages not read.')
            limitation = ' '.join(s['limits'])
            scope = ('Six selected explicit chart role descriptions; no printed as-at date visible.'
                     if s['id'] == 'nt-local-cmc' else
                     'Six selected role descriptions from the organisation chart explicitly at 30 June 2025.')
            full_document = s['visual_inspection']['full_document_read']
        sid = 'b20-'+s['id']
        origin = research_ref(filename, f'/sources/{index}')
        sources.append({'id': sid, 'url': s['official_route'] if is_sa else s['url'],
            'title': title, 'publisher': publisher, 'accessed_on': s['observed_on'],
            'access_state': 'pdf_read', 'locator': locator, 'scope': scope,
            'limits': limitation+' User-supplied local bytes previously read on 9 October 2026; '
                'the URL is a source route, not a fresh retrieval or authenticated remote byte match. '
                'This application reuses frozen visual findings; no new read or inspection is claimed. '
                'Source observation/publication dates are not position-validity dates. '
                'Personal names in archived source material are not normalized into holder records.'})
        adapters.append({'catalogue_source_id': sid, 'research_source_id': s['id'],
            'origin_ref': origin,
            'source_pdf_ref': binary_ref(s['archived_path'] if is_sa else s['archive_path'], s['sha256']),
            'original_access_state': s['access_state'], 'original_observed_on': s['observed_on'],
            'date_observations': date_observations, 'visual_receipts': receipts,
            'full_document_previously_read': full_document,
            'new_read_claimed': False, 'new_visual_inspection_claimed': False,
            'remote_byte_equality_verified': False, 'dates_establish_position_validity': False})
    positions = []
    for row in candidate_rows():
        if row['position_id'] is None:
            continue
        p, detail = row['proposal'], row['detail']
        is_sa = p['institution_key'].startswith('sa_')
        is_coordinator = p['candidate_id'] == 'nt-cmc-01'
        page = detail['page'] if is_sa else detail['source_refs'][0]['page']
        locator = detail['visual_locator'] if is_sa else detail['source_refs'][0]['locator']
        date_note = ('Printed chart date '+p['source_date']+'.' if p['source_date'] else
                     'Undated chart: no printed source as-at date is established.')
        limits = [date_note,
            'User-approved source description only; the gpo ID identifies a bounded catalogue description, '
            'not a newly created, enduring or independently concurrent office.',
            ('The office form is descriptive catalogue bookkeeping, not certified statutory-office status. '
             if is_coordinator else
             'The organisational_job form is descriptive catalogue bookkeeping, not an employment finding. ')+
            'Institutional context records chart association, not departmental employment or legal ownership.',
            'No currentness, occupancy, tenure, capacity, vacancy, grade, powers, reporting/delegation edges, '
            'legal identity, aliases or continuity are established. Publication and observation dates are not validity dates.',
            'Role-type mapping is provisional analytical indexing, not an approved legal, employment-grade or hierarchy finding. '
            'Broad review_status remains unreviewed; bounded claim acceptance is in application-ledger.json.']
        if is_sa:
            limits.append(detail['rationale'])
            if detail['qualifier']:
                limits.append(detail['qualifier']['treatment'])
        else:
            # Pending-proposal process text remains frozen in research; carry forward only substantive limits.
            limits.extend(x for x in detail['limits'] if 'no gpo ID allocated' not in x)
        if row['role_type_id'] == 'unclassified_public_position':
            limits.append('Classification remains pending. The existing unclassified_public_position placeholder '
                          'and its professional family are bookkeeping only, not a professional/operational '
                          'function or occupational-coverage finding; no new role template is created.')
        if p['compared_position_ids']:
            limits.append('Historical comparison records '+', '.join(p['compared_position_ids'])+
                          ' remain unchanged; no split, merger, succession or permanent-office allocation is approved.')
        positions.append({'id': row['position_id'],
            'key': p['institution_key']+'_'+re.sub(r'[^a-z0-9]+', '_', p['description'].lower()).strip('_')+
                   '_chart_'+(p['source_date'].replace('-', '') if p['source_date'] else 'undated_20261009'),
            'title': p['description'], 'record_kind': 'identifiable_position',
            'position_form': 'office' if is_coordinator else 'organisational_job', 'body_id': p['body_id'],
            'jurisdiction_id': 'SA' if is_sa else 'NT', 'government_level': 'state' if is_sa else 'territory',
            'role_type_ids': [row['role_type_id']],
            'function_facets': ['unknown'] if is_coordinator else ['administration'],
            'classification_status': 'analyst_proposed', 'identity_status': 'provisional',
            'canonical_entity_id': None, 'existence_basis': 'public_source_description',
            'current_status': 'not_assessed', 'vacancy_status': 'not_assessed',
            'observed_on': p['observed_on'], 'valid_from': None, 'valid_to': None,
            'capacity': None, 'pool_boundary': None,
            'evidence': [{'source_id': row['catalogue_source_id'],
                         'locator': f'PDF page {page}. '+date_note+' '+locator,
                         'claim_scope': 'existence_and_label_only'}],
            'limitations': ' '.join(limits), 'review_status': 'unreviewed'})
    comparison = research['research-nt.json']['sources'][1]
    return {
        'additions': {'positions': positions, 'role_types': [], 'bodies': [], 'sources': sources},
        'source-adapters': {'recorded_on': '2026-10-09', 'new_source_reads_claimed': 0,
            'new_visual_inspections_claimed': 0, 'adapters': adapters,
            'comparison_not_projected': [{'research_source_id': comparison['id'],
                'origin_ref': research_ref('research-nt.json', '/sources/1'),
                'source_pdf_ref': binary_ref(comparison['archive_path'], comparison['sha256']),
                'reason': 'The 1 January 2022 chart remains historical comparison evidence only; '
                          'no second period-specific admissions batch or identity conclusion.'}],
            'limits': 'Four catalogue adapters for already inspected user-supplied local PDFs. '
                      'The source and render hashes bind prior evidence, not a new inspection. '
                      'The fifth PDF remains in the frozen comparison record. The catalogue remains reference-only: '
                      'no binary, holder name or contact value is embedded in the structured catalogue.'}}


def build(additions=None):
    data = copy.deepcopy(read(PARENT/'catalog.json'))
    overlay = prepare()['additions'] if additions is None else additions
    data['created_on'] = '2026-10-09'
    for key in ['positions', 'role_types', 'bodies', 'sources']:
        data[key].extend(copy.deepcopy(overlay[key]))
    role_families = {t['id']: t['family_id'] for t in data['role_types']}
    family_domains = {f['id']: f['domain'] for f in data['families']}
    for p in overlay['positions']:
        domains = {family_domains[role_families[t]] for t in p['role_type_ids']}
        for domain in sorted(domains):
            cell = next(c for c in data['coverage'] if
                        (c['jurisdiction_id'], c['domain']) == (p['jurisdiction_id'], domain))
            cell['record_ids'].append(p['id'])
            cell['source_ids'] = list(dict.fromkeys(cell['source_ids']+
                                                  [e['source_id'] for e in p['evidence']]))
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--artifact', choices=['catalog', 'additions', 'source-adapters'], default='catalog')
    parser.add_argument('--slice')
    args = parser.parse_args()
    result = build() if args.artifact == 'catalog' else prepare()[args.artifact]
    content = json.dumps(result, indent=2, ensure_ascii=False)+'\n'
    if args.slice:
        start, end = map(int, args.slice.split(':'))
        content = content[start:end]
    print(content, end='')
