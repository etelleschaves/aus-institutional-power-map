"""Reproduce the approved PS1-PS4 description application on stdout.

This module projects frozen research findings, not new website observations.
It performs no network request, file write, holder extraction, identity resolution
or canonical/database change. Bounded acceptance is in application-ledger.json.
"""
import argparse
import copy
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
AREA = HERE.parent
PARENT = AREA / 'population-batch-20.2026-10-09'
RESEARCH = AREA / 'political-staff-review.2026-10-11'
CONTEXT_IDS = {
    'ps-context-ministerial': 'gpb-0271',
    'ps-context-opposition': 'gpb-0272',
    'ps-context-electorate': 'gpb-0273',
}
PRIMARY_SOURCE_IDS = ['ps-s01', 'ps-s02', 'ps-s03', 'ps-s04']


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def research_ref(filename, pointer):
    return {'file': '../'+RESEARCH.name+'/'+filename,
            'sha256': sha(RESEARCH/filename), 'pointer': pointer}


def candidate_rows():
    """Four approved descriptions in PS order; no controls instantiate positions."""
    research = read(RESEARCH/'recommendations.json')
    observations = read(RESEARCH/'sources.json')['observations']
    result = []
    for index, proposal in enumerate(research['proposals']):
        context_index, context = next((i, c) for i, c in enumerate(research['contexts'])
                                      if c['id'] == proposal['context_id'])
        source_index, source = next((i, s) for i, s in enumerate(observations)
                                   if s['id'] == PRIMARY_SOURCE_IDS[index])
        result.append({
            'decision_id': proposal['id'], 'position_id': f'gpo-{662+index:04d}',
            'body_id': CONTEXT_IDS[context['id']],
            'catalogue_source_id': 'b21-'+source['id'],
            'role_type_id': proposal['proposed_role_template'],
            'recommendation_ref': research_ref('recommendations.json', f'/proposals/{index}'),
            'context_ref': research_ref('recommendations.json', f'/contexts/{context_index}'),
            'source_ref': research_ref('sources.json', f'/observations/{source_index}'),
            'proposal': copy.deepcopy(proposal), 'context': copy.deepcopy(context),
            'source': copy.deepcopy(source)})
    return result


def prepare():
    """Prepare four primary source projections, three contexts and four positions."""
    recommendations = read(RESEARCH/'recommendations.json')
    source_package = read(RESEARCH/'sources.json')
    observations = source_package['observations']
    sources, adapters, positions = [], [], []
    for row in candidate_rows():
        p, context, source = row['proposal'], row['context'], row['source']
        date_note = ' '.join(
            f"{d['kind']}: {d['value']} ({d['locator']})."
            for d in source['date_observations'])
        source_limits = (
            source['limits']+' '+date_note+' This application reuses the frozen 11 October 2026 '
            'HTML observation; no new retrieval, source read or attachment inspection is claimed. '
            'The catalogue title is a research label, not a verbatim page title. '
            'Publication, advertisement-closing and observation dates do not establish position validity. '
            'Source binaries and personal/contact details are not embedded in the catalogue.')
        sources.append({
            'id': row['catalogue_source_id'], 'url': source['url'],
            'title': source['label'], 'publisher': source['publisher'],
            'accessed_on': source['read_on'], 'access_state': source['access_state'],
            'locator': source['locator'], 'scope': source['claim_summary'],
            'limits': source_limits})
        supplementary_refs = [
            {'research_source_id': s['id'],
             'origin_ref': research_ref('sources.json', f'/observations/{i}'),
             'claim_scope': 'classification_or_generic_context_only_not_position_existence'}
            for i, s in enumerate(observations)
            if s['id'] in p['source_ids'] and s['id'] != source['id']]
        adapters.append({
            'catalogue_source_id': row['catalogue_source_id'],
            'research_source_id': source['id'], 'origin_ref': row['source_ref'],
            'original_access_state': source['access_state'],
            'original_read_on': source['read_on'], 'original_attempted_on': source['attempted_on'],
            'title_label_kind': source['label_kind'],
            'date_observations': copy.deepcopy(source['date_observations']),
            'source_binary_archived': source['source_binary_archived'],
            'new_read_claimed': False, 'new_retrieval_claimed': False,
            'new_attachment_inspection_claimed': False,
            'dates_establish_position_validity': False,
            'primary_claim_scope': 'existence_and_label_only',
            'decision_id': p['id'], 'position_id': row['position_id'],
            'recommendation_ref': row['recommendation_ref'],
            'description_kind': p['description_kind'],
            'title_treatment': p['title_treatment'],
            'classification_qualifier': p['classification_qualifier'],
            'supplementary_refs': supplementary_refs})
        limits = [
            p['limits'], context['scope'], p['title_treatment'], p['justification'], date_note,
            'User-approved source description only: the gpo ID identifies a bounded description, '
            'not a newly created, enduring, filled or independently concurrent office.',
            'The organisational_job form is descriptive bookkeeping, not a finding about an '
            'employment instrument, employing entity or statutory-office status.',
            'Institutional context is source-scoped and provisional.',
            'Existing role-template mapping is provisional analytical indexing; political_staff '
            'family membership is not a party-membership, partisan-activity, APS-employment or powers finding. '
            'The political_executive coverage bucket is inherited taxonomy, not an executive-authority claim.',
            'Detailed duties are unresearched; function_facets remains unknown. Broad review_status remains '
            'unreviewed; bounded approval and application are recorded separately in application-ledger.json.',
            'No currentness, occupancy, tenure, capacity, vacancy, powers, reporting/delegation edges, '
            'legal identity, aliases or continuity are established. Publication, advertisement-closing '
            'and observation dates are not position-validity dates. No holder or contact details are retained.',
        ]
        if p['classification_qualifier']:
            limits.append('Source classification qualifier retained without a pay, hierarchy, '
                          'headcount or second-position inference: '+p['classification_qualifier']+'.')
        if p['id'] in ['PS3', 'PS4']:
            limits.append('The shared Paddington context does not establish a permanent seat, '
                          'complete establishment or simultaneous staffing.')
        if p['id'] == 'PS2':
            limits.append('The 2008-10-10 publication is retrospective evidence of an earlier opposition '
                          'role; it does not date that service, place the role in the PM office, '
                          'or describe the current opposition establishment. The compound title remains one description.')
        if supplementary_refs:
            limits.append('Generic or classification-supporting sources remain in the frozen review '
                          'and source-adapters sidecar, not as position-existence evidence.')
        positions.append({
            'id': row['position_id'],
            'key': 'au_'+context['id'].replace('ps-context-', '')+'_'+
                   re.sub(r'[^a-z0-9]+', '_', p['title'].lower()).strip('_')+'_source_20261011',
            'title': p['title'], 'record_kind': 'identifiable_position',
            'position_form': 'organisational_job', 'body_id': row['body_id'],
            'jurisdiction_id': 'AU', 'government_level': 'commonwealth',
            'role_type_ids': [row['role_type_id']], 'function_facets': ['unknown'],
            'classification_status': 'analyst_proposed', 'identity_status': 'provisional',
            'canonical_entity_id': None, 'existence_basis': 'public_source_description',
            'current_status': 'not_assessed', 'vacancy_status': 'not_assessed',
            'observed_on': source['read_on'], 'valid_from': None, 'valid_to': None,
            'capacity': None, 'pool_boundary': None,
            'evidence': [{'source_id': row['catalogue_source_id'],
                         'locator': source['locator']+' '+date_note,
                         'claim_scope': 'existence_and_label_only'}],
            'limitations': ' '.join(limits), 'review_status': 'unreviewed'})
    bodies = [{
        'id': CONTEXT_IDS[c['id']], 'label': c['label'],
        'jurisdiction_id': c['jurisdiction_id'], 'context_kind': c['context_kind'],
        'canonical_entity_id': None, 'source_ids': ['b21-'+s for s in c['source_ids']],
        'identity_status': c['identity_status']} for c in recommendations['contexts']]
    context_projections = [{
        'body_id': CONTEXT_IDS[c['id']], 'research_context_id': c['id'],
        'origin_ref': research_ref('recommendations.json', f'/contexts/{i}'),
        'context_kind': c['kind'], 'source_scope': c['scope'],
        'depends_on': c['depends_on'], 'identity_status': 'provisional',
        'enduring_identity_established': False, 'complete_establishment_claimed': False}
        for i, c in enumerate(recommendations['contexts'])]
    controls_not_projected = [{
        'research_source_id': s['id'],
        'origin_ref': research_ref('sources.json', f'/observations/{i}'),
        'claim_summary': s['claim_summary'], 'limits': s['limits'],
        'reason': 'Boundary, classification or generic guidance only; does not instantiate a selected position.'}
        for i, s in enumerate(observations) if s['id'] not in PRIMARY_SOURCE_IDS]
    return {
        'additions': {'positions': positions, 'role_types': [], 'bodies': bodies, 'sources': sources},
        'source-adapters': {
            'recorded_on': '2026-10-11', 'new_source_reads_claimed': 0,
            'new_retrievals_claimed': 0, 'new_attachment_inspections_claimed': 0,
            'adapters': adapters, 'context_projections': context_projections,
            'controls_not_projected': controls_not_projected,
            'unread_attachments': copy.deepcopy(source_package['unread_attachments']),
            'unread_attachments_ref': research_ref('sources.json', '/unread_attachments'),
            'limits': 'Four primary observations are projected, not all ten research sources. '
                      'Six control/supplementary observations remain reference-only in frozen research. '
                      'Hash-and-pointer references bind prior findings, not a new source read. '
                      'No staffing count, full inventory, employment relation, personal holder, '
                      'source binary, attachment finding or contact value is imported.'}}


def build(additions=None):
    data = copy.deepcopy(read(PARENT/'catalog.json'))
    overlay = prepare()['additions'] if additions is None else additions
    data['created_on'] = '2026-10-11'
    for key in ['positions', 'role_types', 'bodies', 'sources']:
        data[key].extend(copy.deepcopy(overlay[key]))
    # Existing political_staff family domain is bookkeeping, not a powers finding.
    cell = next(c for c in data['coverage'] if
                (c['jurisdiction_id'], c['domain']) == ('AU', 'political_executive'))
    cell['record_ids'].extend(p['id'] for p in overlay['positions'])
    cell['source_ids'] = list(dict.fromkeys(
        cell['source_ids']+[e['source_id'] for p in overlay['positions'] for e in p['evidence']]))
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
