"""Reproduce the approved DP1-DP7 description application on stdout.

Only frozen research is projected. No retrieval, source read, holder extraction,
identity resolution, file write, deployment or canonical/database operation is
performed. Bounded user approval is recorded in application-ledger.json.
"""
import argparse
import copy
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
AREA = HERE.parent
PARENT = AREA / 'population-batch-21.2026-10-11'
RESEARCH = AREA / 'diplomacy-review.2026-10-11'
CONTEXT_IDS = {
    'dp-context-tokyo': 'gpb-0274',
    'dp-context-wellington': 'gpb-0275',
    'dp-context-un-new-york': 'gpb-0276',
    'dp-context-los-angeles': 'gpb-0277',
}
PRIMARY_SOURCE_IDS = ['dp-s01', 'dp-s02', 'dp-s03', 'dp-s04']
PROJECTED_SOURCE_IDS = ['dp-s%02d' % i for i in range(1, 11)] + ['dp-s16']
CONTEXT_FIELDS = (
    'host_location', 'representation_target', 'representation_target_kind',
    'representation_target_basis', 'formal_accreditation', 'consular_district',
    'legal_identity_status', 'employment_status', 'collective_coverage_caution',
    'service_area',
)


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def research_ref(filename, pointer):
    return {'file': '../' + RESEARCH.name + '/' + filename,
            'sha256': sha(RESEARCH / filename), 'pointer': pointer}


def candidate_rows():
    """Seven descriptions in DP order; context controls instantiate no positions."""
    research = read(RESEARCH / 'recommendations.json')
    observations = read(RESEARCH / 'sources.json')['observations']
    if [p['id'] for p in research['proposals']] != ['DP' + str(i) for i in range(1, 8)]:
        raise ValueError('The approved selection must remain exactly DP1-DP7 in order.')
    result = []
    for index, proposal in enumerate(research['proposals']):
        context_index, context = next((i, c) for i, c in enumerate(research['contexts'])
                                      if c['id'] == proposal['context_id'])
        source_index, source = next((i, s) for i, s in enumerate(observations)
                                   if s['id'] == proposal['source_id'])
        result.append({
            'decision_id': proposal['id'], 'position_id': f'gpo-{666 + index:04d}',
            'body_id': CONTEXT_IDS[context['id']],
            'catalogue_source_id': 'b22-' + source['id'],
            'role_type_id': proposal['role_type_id'],
            'recommendation_ref': research_ref('recommendations.json', f'/proposals/{index}'),
            'context_ref': research_ref('recommendations.json', f'/contexts/{context_index}'),
            'source_ref': research_ref('sources.json', f'/observations/{source_index}'),
            'proposal': copy.deepcopy(proposal), 'context': copy.deepcopy(context),
            'source': copy.deepcopy(source)})
    return result


def date_note(source):
    return ' '.join(f"{d['kind']}: {d['value']} (precision {d['precision']}; {d['locator']})."
                    for d in source['date_observations'])


def context_limits(context):
    host = context['host_location']
    lines = [context['scope'],
             'Australian governmental jurisdiction AU remains separate from host location '
             f"{host['city']}, {host['country']}. Host-country basis: {host['country_basis']}.",
             'The context is source-scoped and provisional; no enduring legal identity, '
             'specific employer, formal accreditation, consular district or complete '
             'institutional establishment is certified.']
    if context['representation_target'] is not None:
        lines.append(f"Published representational destination: {context['representation_target']} "
                     f"({context['representation_target_kind']}); remit is not formal accreditation.")
    else:
        lines.append('Representational destination remains unassessed for this consular context.')
    if 'normalization_note' in host:
        lines.append(host['normalization_note'])
    if 'collective_coverage_caution' in context:
        caution = context['collective_coverage_caution']
        lines.append('Collective remit statement concerns ' + caution['subjects'] + ': ' +
                     ', '.join(caution['places']) + '. No allocation to either individual '
                     'office, holder or accreditation relation is inferred.')
    if 'service_area' in context:
        service = context['service_area']
        lines.append('Published consular and passport service area only: ' +
                     '; '.join(service['places']) + '. Southern California and southern '
                     'Nevada (Las Vegas and Clark County) are qualified partial-state '
                     'areas, not the entire states. No formal district or whole-US remit is inferred.')
    return ' '.join(lines)


def prepare():
    """Project eleven unique sources, four contexts and seven descriptions."""
    recommendations = read(RESEARCH / 'recommendations.json')
    source_package = read(RESEARCH / 'sources.json')
    observations = source_package['observations']
    candidates = candidate_rows()
    required_sources = {p['source_id'] for p in recommendations['proposals']}
    required_sources.update(s for c in recommendations['contexts'] for s in c['source_ids'])
    if required_sources != set(PROJECTED_SOURCE_IDS):
        raise ValueError('Projection must remain the exact approved source/context union.')
    sources, adapters, positions = [], [], []
    for source_index, source in enumerate(observations):
        if source['id'] not in required_sources:
            continue
        primary = source['id'] in PRIMARY_SOURCE_IDS
        related = [row for row in candidates if row['proposal']['source_id'] == source['id']]
        context_ids = [CONTEXT_IDS[c['id']] for c in recommendations['contexts']
                       if source['id'] in c['source_ids']]
        claim_scope = ('existence_and_label_only' if primary else
                       'context_or_service_scope_only_not_position_existence')
        source_limits = ' '.join([
            source['limits'], date_note(source),
            'Frozen 11 October 2026 HTML observation reused; no new retrieval, source read '
            'or attachment inspection is claimed. The catalogue title is a curated research '
            'label, not a verbatim page title. Anonymous reported holder events, source updates '
            'and observation dates do not establish office validity. URL digits and page-title '
            'years do not establish publication dates. No source binary, holder name or contact '
            'value is embedded.',
            ('Selected primary title evidence only; a shared page is one source, not one source '
             'per described position.' if primary else
             'Context or service-scope control only; not evidence that an additional position '
             'exists. Geographic location, collective remit and service scope are not formal '
             'accreditation, individual employer or authority findings.')])
        sources.append({
            'id': 'b22-' + source['id'], 'url': source['url'],
            'title': source['label'], 'publisher': source['publisher'],
            'accessed_on': source['read_on'], 'access_state': source['access_state'],
            'locator': source['locator'], 'scope': source['claim_summary'],
            'limits': source_limits})
        adapters.append({
            'catalogue_source_id': 'b22-' + source['id'],
            'research_source_id': source['id'],
            'origin_ref': research_ref('sources.json', f'/observations/{source_index}'),
            'original_access_state': source['access_state'],
            'original_read_on': source['read_on'],
            'original_attempted_on': source['attempted_on'],
            'title_label_kind': 'research_label_not_verbatim_page_title',
            'date_observations': copy.deepcopy(source['date_observations']),
            'source_publication_date': source['source_publication_date'],
            'source_updated_date': source['source_updated_date'],
            'source_binary_archived': source['source_binary_archived'],
            'new_read_claimed': False, 'new_retrieval_claimed': False,
            'new_attachment_inspection_claimed': False,
            'dates_establish_position_validity': False,
            'primary_claim_scope': claim_scope,
            'position_existence_evidence': primary,
            'decision_ids': [row['decision_id'] for row in related],
            'position_ids': [row['position_id'] for row in related],
            'body_ids': context_ids,
            'recommendation_refs': [row['recommendation_ref'] for row in related]})
    for row in candidates:
        p, context, source = row['proposal'], row['context'], row['source']
        limits = [
            p['limits'], p['rationale'], p['position_form_basis'],
            context_limits(context), date_note(source),
            'User-approved source description only: the gpo ID identifies a bounded description, '
            'not a newly created, enduring, filled or independently concurrent office. The '
            'complete source title is retained; a compound ambassador/representative label '
            'does not create extra offices or an approved permanent alias.',
            'Existing diplomatic-family template mapping is provisional analytical indexing, '
            'not a finding about powers, appointment mechanisms, formal accreditation or '
            'specific employment. Australian governmental jurisdiction is not changed by '
            'an overseas location.',
            'Detailed duties are unresearched; function_facets remains unknown. Broad '
            'review_status remains unreviewed; bounded approval and application are recorded '
            'separately in application-ledger.json.',
            'No currentness, occupancy, tenure, capacity, vacancy, legal identity, continuity, '
            'authority, reporting/delegation/appointment/accreditation edges or holder data '
            'are established. Source observations, updates and anonymous reported events are '
            'not position-validity dates. Context and service controls are not additional '
            'position-existence evidence. Five corroborating controls remain reference-only '
            'in frozen research, not catalogue source or position admissions.',
        ]
        positions.append({
            'id': row['position_id'],
            'key': 'au_' + context['id'].replace('dp-context-', '').replace('-', '_') + '_' +
                   re.sub(r'[^a-z0-9]+', '_', p['title'].lower()).strip('_') + '_source_20261011',
            'title': p['title'], 'record_kind': 'identifiable_position',
            'position_form': p['position_form'], 'body_id': row['body_id'],
            'jurisdiction_id': 'AU', 'government_level': 'commonwealth',
            'role_type_ids': [row['role_type_id']], 'function_facets': ['unknown'],
            'classification_status': 'analyst_proposed', 'identity_status': 'provisional',
            'canonical_entity_id': None, 'existence_basis': 'public_source_description',
            'current_status': 'not_assessed', 'vacancy_status': 'not_assessed',
            'observed_on': source['read_on'], 'valid_from': None, 'valid_to': None,
            'capacity': None, 'pool_boundary': None,
            'evidence': [{'source_id': row['catalogue_source_id'],
                         'locator': p['locator'], 'claim_scope': 'existence_and_label_only'}],
            'limitations': ' '.join(x for x in limits if x), 'review_status': 'unreviewed'})
    bodies = [{
        'id': CONTEXT_IDS[c['id']], 'label': c['label'],
        'jurisdiction_id': c['jurisdiction_id'], 'context_kind': c['context_kind'],
        'canonical_entity_id': None, 'source_ids': ['b22-' + s for s in c['source_ids']],
        'identity_status': 'provisional'} for c in recommendations['contexts']]
    context_projections = []
    for index, context in enumerate(recommendations['contexts']):
        projection = {
            'body_id': CONTEXT_IDS[context['id']], 'research_context_id': context['id'],
            'origin_ref': research_ref('recommendations.json', f'/contexts/{index}'),
            'context_kind': context['kind'], 'jurisdiction_id': context['jurisdiction_id'],
            'source_scope': context['scope'], 'depends_on': context['depends_on'],
            'research_source_ids': copy.deepcopy(context['source_ids']),
            'catalogue_source_ids': ['b22-' + s for s in context['source_ids']],
            'identity_status': 'provisional', 'holder_retained': False,
            'enduring_identity_established': False, 'complete_establishment_claimed': False,
            'geography_creates_jurisdiction_node': False, 'authority_edges_created': False,
            'limitations': context_limits(context)}
        projection.update({field: copy.deepcopy(context[field]) for field in CONTEXT_FIELDS
                           if field in context})
        # Source IDs inside retained cautions deliberately remain research IDs,
        # bound by origin_ref; catalogue_source_ids provides the explicit mapping.
        context_projections.append(projection)
    controls_not_projected = [{
        'research_source_id': s['id'],
        'origin_ref': research_ref('sources.json', f'/observations/{i}'),
        'claim_summary': s['claim_summary'], 'limits': s['limits'],
        'reason': 'Corroborating wording or temporal control remains frozen reference-only; '
                  'not a new source read, catalogue observation, position or alias decision.'}
        for i, s in enumerate(observations) if s['id'] not in required_sources]
    return {
        'additions': {'positions': positions, 'role_types': [], 'bodies': bodies, 'sources': sources},
        'source-adapters': {
            'recorded_on': '2026-10-11', 'new_source_reads_claimed': 0,
            'new_retrievals_claimed': 0, 'new_attachment_inspections_claimed': 0,
            'adapters': adapters, 'context_projections': context_projections,
            'controls_not_projected': controls_not_projected,
            'unread_attachments': copy.deepcopy(source_package['unread_attachments']),
            'unread_attachments_ref': research_ref('sources.json', '/unread_attachments'),
            'limits': 'Eleven unique observations are projected: four primary title sources '
                      'and seven context/service controls. Five corroborating observations '
                      'remain reference-only in frozen research. Position evidence uses only '
                      'the four primary title sources. Context projections preserve geographical '
                      'and representational distinctions without catalogue schema expansion, '
                      'new jurisdiction nodes, employment, accreditation or authority edges. '
                      'No holder/contact data, source binary or full-establishment finding imported.'}}


def build(additions=None):
    data = copy.deepcopy(read(PARENT / 'catalog.json'))
    overlay = prepare()['additions'] if additions is None else additions
    data['created_on'] = '2026-10-11'
    for key in ('positions', 'role_types', 'bodies', 'sources'):
        data[key].extend(copy.deepcopy(overlay[key]))
    cell = next(c for c in data['coverage'] if
                (c['jurisdiction_id'], c['domain']) == ('AU', 'diplomacy'))
    if cell['status'] != 'not_surveyed' or cell['record_ids'] or cell['source_ids']:
        raise ValueError('Expected the frozen parent AU/diplomacy cell to be unsurveyed and empty.')
    cell.update(
        status='sampled', record_ids=[p['id'] for p in overlay['positions']],
        source_ids=list(dict.fromkeys(e['source_id'] for p in overlay['positions'] for e in p['evidence'])),
        denominator=None, completion_percentage=None,
        next_action='Seven approved title descriptions across Tokyo, Wellington, UN New York and '
                    'Los Angeles are a bounded pilot, not whole-mission or national coverage. '
                    'Resolve the separate Tokyo charge-role temporal question; define a new '
                    'office-title universe for additional mission/consular roles before expanding. '
                    'Research role duties and formal accreditation separately; do not infer '
                    'currentness, a staffing denominator or institution completeness.')
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--artifact', choices=['catalog', 'additions', 'source-adapters'], default='catalog')
    parser.add_argument('--slice')
    args = parser.parse_args()
    result = build() if args.artifact == 'catalog' else prepare()[args.artifact]
    content = json.dumps(result, indent=2, ensure_ascii=False) + '\n'
    if args.slice:
        start, end = map(int, args.slice.split(':'))
        content = content[start:end]
    print(content, end='')
