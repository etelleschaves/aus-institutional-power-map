"""Reproduce three approved inquiry descriptions and no joint-arrangement rows.

JI1-JI4 approve continued holds; only JI5-JI7 are catalogue additions. This
stdout-only assembler reuses frozen research without network requests, file
writes, holder extraction or canonical/database changes. Approval and hold
application are recorded separately in application-ledger.json.
"""
import argparse
import copy
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
AREA = HERE.parent
PARENT = AREA / 'population-batch-22.2026-10-11'
RESEARCH = AREA / 'joint-inquiry-review.2026-10-12'
ADMITTED_DECISIONS = ['JI5', 'JI6', 'JI7']
HELD_DECISIONS = ['JI1', 'JI2', 'JI3', 'JI4']
CONTEXT_IDS = {'ji-context-robodebt': 'gpb-0278', 'ji-context-covid': 'gpb-0279'}
PRIMARY_SOURCE_IDS = ['ji-s04', 'ji-s06']
PROJECTED_SOURCE_IDS = ['ji-s04', 'ji-s05', 'ji-s06', 'ji-s07']


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def research_ref(filename, pointer):
    return {'file': '../' + RESEARCH.name + '/' + filename,
            'sha256': sha(RESEARCH / filename), 'pointer': pointer}


def candidate_rows():
    """Only JI5-JI7 instantiate descriptions; repeated Member rows form one pool."""
    research = read(RESEARCH / 'recommendations.json')
    observations = read(RESEARCH / 'sources.json')['observations']
    occurrences = read(RESEARCH / 'source-universes.json')['occurrences']
    if [p['id'] for p in research['proposals']] != HELD_DECISIONS + ADMITTED_DECISIONS:
        raise ValueError('Expected frozen JI1-JI7 order and bounded admission selection.')
    result = []
    for proposal_index, proposal in enumerate(research['proposals']):
        if proposal['id'] not in ADMITTED_DECISIONS:
            if proposal['recommendation'] != 'defer_catalogue_admission':
                raise ValueError('Joint-arrangement outcomes must remain holds, not admissions.')
            continue
        context_index, context = next((i, c) for i, c in enumerate(research['contexts'])
                                      if c['id'] == proposal['context_id'])
        source_index, source = next((i, s) for i, s in enumerate(observations)
                                   if s['id'] == proposal['source_id'])
        result.append({
            'decision_id': proposal['id'], 'position_id': f'gpo-{673 + len(result):04d}',
            'body_id': CONTEXT_IDS[context['id']], 'catalogue_source_id': 'b23-' + source['id'],
            'role_type_id': proposal['role_type_id'],
            'recommendation_ref': research_ref('recommendations.json', f'/proposals/{proposal_index}'),
            'context_ref': research_ref('recommendations.json', f'/contexts/{context_index}'),
            'source_ref': research_ref('sources.json', f'/observations/{source_index}'),
            'occurrence_refs': [research_ref('source-universes.json', f'/occurrences/{i}')
                                for i, o in enumerate(occurrences) if o['id'] in proposal['occurrence_ids']],
            'proposal': copy.deepcopy(proposal), 'context': copy.deepcopy(context),
            'source': copy.deepcopy(source)})
    return result


def date_note(source):
    return ' '.join(f"{d['kind']}: {d['value']} (precision {d['precision']}; {d['locator']})."
                    for d in source['date_observations'])


def prepare():
    """Four unique frozen observations, two Commonwealth contexts, three records."""
    research = read(RESEARCH / 'recommendations.json')
    source_package = read(RESEARCH / 'sources.json')
    observations = source_package['observations']
    selected_contexts = [c for c in research['contexts'] if c['id'] in CONTEXT_IDS]
    candidates = candidate_rows()
    required = {row['proposal']['source_id'] for row in candidates}
    required.update(s for c in selected_contexts for s in c['source_ids'])
    if required != set(PROJECTED_SOURCE_IDS):
        raise ValueError('Only the four inquiry observations may be projected.')
    sources, adapters, positions = [], [], []
    for index, source in enumerate(observations):
        if source['id'] not in required:
            continue
        primary = source['id'] in PRIMARY_SOURCE_IDS
        related = [row for row in candidates if row['proposal']['source_id'] == source['id']]
        claim_scope = ('existence_and_label_only' if primary else
                       'context_or_lifecycle_only_not_position_existence')
        sources.append({
            'id': 'b23-' + source['id'], 'url': source['url'], 'title': source['label'],
            'publisher': source['publisher'], 'accessed_on': source['read_on'],
            'access_state': source['access_state'], 'locator': source['locator'],
            'scope': source['claim_summary'],
            'limits': ' '.join([source['limits'], date_note(source),
                'Frozen 12 October 2026 HTML observation reused; no new retrieval, source read '
                'or attachment inspection. The title is a curated research label, not a '
                'verbatim page title. Commission establishment, report deadlines, delivery, '
                'receipt and publication events do not establish office-validity dates. '
                'No source binary, holder name or contact value imported.',
                'Selected title evidence only.' if primary else
                'Context/lifecycle control only, not position-existence evidence.'])})
        adapters.append({
            'catalogue_source_id': 'b23-' + source['id'], 'research_source_id': source['id'],
            'origin_ref': research_ref('sources.json', f'/observations/{index}'),
            'original_access_state': source['access_state'], 'original_read_on': source['read_on'],
            'original_attempted_on': source['attempted_on'],
            'title_label_kind': 'research_label_not_verbatim_page_title',
            'date_observations': copy.deepcopy(source['date_observations']),
            'source_publication_date': source['source_publication_date'],
            'source_updated_date': source['source_updated_date'],
            'source_binary_archived': source['source_binary_archived'],
            'new_read_claimed': False, 'new_retrieval_claimed': False,
            'new_attachment_inspection_claimed': False, 'dates_establish_position_validity': False,
            'primary_claim_scope': claim_scope, 'position_existence_evidence': primary,
            'decision_ids': [row['decision_id'] for row in related],
            'position_ids': [row['position_id'] for row in related],
            'body_ids': [CONTEXT_IDS[c['id']] for c in selected_contexts if source['id'] in c['source_ids']],
            'recommendation_refs': [row['recommendation_ref'] for row in related]})
    for row in candidates:
        p, c, source = row['proposal'], row['context'], row['source']
        limits = [p['limits'], p['rationale'], p['position_form_basis'], c['lifecycle_limits'],
            c['participant_scope_basis'], date_note(source),
            'User-approved historical source description only, not a current or independently '
            'occupied establishment. The gpo ID identifies a bounded description, not proof '
            'of a newly created, enduring or independently concurrent post.',
            'Existing joint_inquiry templates and the boards coverage domain are analytical '
            'indexing, not legal board status, shared jurisdiction or a statutory-powers finding. '
            'Royal-commission powers are not transferred to the non-royal COVID inquiry.',
            'Detailed duties are unresearched; function_facets remains unknown. Provisional '
            'identity and broad review_status unreviewed are retained; scoped approval and '
            'application are in application-ledger.json.',
            'No individual tenure, currentness, vacancy, capacity, legal identity, continuity, '
            'holder, aliases, employment or authority/appointment/reporting edges are established. '
            'Inquiry lifecycle and report events are not valid_from or valid_to. Context/lifecycle '
            'controls do not instantiate additional positions.',
            'JI1-JI4 remain approved holds: no National Cabinet or Basin Council description, '
            'context, jurisdiction, source projection or underlying-office link is created.']
        if p['id'] == 'JI7':
            limits.extend([p['pool_boundary'],
                'Two selected Member-labelled occurrences reconcile to one bounded pool. '
                'They do not identify two permanent seats or set capacity to two.'])
        positions.append({
            'id': row['position_id'],
            'key': 'au_' + c['id'].replace('ji-context-', '').replace('-', '_') + '_' +
                   re.sub(r'[^a-z0-9]+', '_', p['title'].lower()).strip('_') + '_source_20261012',
            'title': p['title'], 'record_kind': p['record_kind'], 'position_form': p['position_form'],
            'body_id': row['body_id'], 'jurisdiction_id': 'AU', 'government_level': 'commonwealth',
            'role_type_ids': [row['role_type_id']], 'function_facets': ['unknown'],
            'classification_status': 'analyst_proposed', 'identity_status': 'provisional',
            'canonical_entity_id': None, 'existence_basis': 'public_source_description',
            'current_status': 'not_assessed', 'vacancy_status': 'not_assessed',
            'observed_on': source['read_on'], 'valid_from': None, 'valid_to': None,
            'capacity': None, 'pool_boundary': p['pool_boundary'],
            'evidence': [{'source_id': row['catalogue_source_id'], 'locator': p['locator'],
                         'claim_scope': 'existence_and_label_only'}],
            'limitations': ' '.join(x for x in limits if x), 'review_status': 'unreviewed'})
    bodies = [{'id': CONTEXT_IDS[c['id']], 'label': c['label'],
        'jurisdiction_id': 'AU', 'context_kind': c['context_kind'], 'canonical_entity_id': None,
        'source_ids': ['b23-' + s for s in c['source_ids']], 'identity_status': 'provisional'}
        for c in selected_contexts]
    context_projections = []
    for index, c in enumerate(research['contexts']):
        if c['id'] not in CONTEXT_IDS:
            continue
        context_projections.append({
            'body_id': CONTEXT_IDS[c['id']], 'research_context_id': c['id'],
            'origin_ref': research_ref('recommendations.json', f'/contexts/{index}'),
            'context_kind': c['kind'], 'jurisdiction_id': 'AU', 'scope_kind': c['scope_kind'],
            'participant_jurisdictions': copy.deepcopy(c['participant_jurisdictions']),
            'participant_scope_basis': c['participant_scope_basis'],
            'research_source_ids': copy.deepcopy(c['source_ids']),
            'catalogue_source_ids': ['b23-' + s for s in c['source_ids']],
            'depends_on': copy.deepcopy(c['depends_on']), 'identity_status': 'provisional',
            'legal_identity_status': c['legal_identity_status'], 'employment_status': c['employment_status'],
            'holder_retained': False, 'lifecycle_status': c['lifecycle_status'],
            'lifecycle_limits': c['lifecycle_limits'],
            'date_observations': [{'research_source_id': s['id'], 'catalogue_source_id': 'b23-' + s['id'],
                                  'observations': copy.deepcopy(s['date_observations'])}
                                 for s in observations if s['id'] in c['source_ids']],
            'dates_establish_position_validity': False, 'enduring_identity_established': False,
            'complete_establishment_claimed': False, 'authority_edges_created': False})
    controls_not_projected = [{'research_source_id': s['id'],
        'origin_ref': research_ref('sources.json', f'/observations/{i}'),
        'claim_summary': s['claim_summary'], 'limits': s['limits'],
        'reason': 'Joint-arrangement research remains reference-only under approved JI1-JI4 holds; '
                  'not a catalogue source, context, position, jurisdiction or authority-edge admission.'}
        for i, s in enumerate(observations) if s['id'] not in required]
    return {'additions': {'positions': positions, 'role_types': [], 'bodies': bodies, 'sources': sources},
        'source-adapters': {
            'recorded_on': '2026-10-12', 'new_source_reads_claimed': 0, 'new_retrievals_claimed': 0,
            'new_attachment_inspections_claimed': 0, 'adapters': adapters,
            'context_projections': context_projections, 'controls_not_projected': controls_not_projected,
            'failed_retrievals_ref': research_ref('sources.json', '/retrieval_attempts'),
            'failed_retrievals_projected_as_sources': False,
            'limits': 'Four unique inquiry observations reused: two primary title sources and two '
                      'lifecycle controls. Four joint-arrangement observations and all failed routes '
                      'stay frozen reference-only. Three descriptions include one Member class pool, '
                      'not two permanent seats. No new retrieval, holder, currentness, powers, '
                      'office-validity, legal dissolution or institutional completeness finding.'}}


def build(additions=None):
    data = copy.deepcopy(read(PARENT / 'catalog.json'))
    overlay = prepare()['additions'] if additions is None else additions
    data['created_on'] = '2026-10-12'
    for key in ('positions', 'role_types', 'bodies', 'sources'):
        data[key].extend(copy.deepcopy(overlay[key]))
    cell = next(c for c in data['coverage'] if
                (c['jurisdiction_id'], c['domain']) == ('AU', 'boards'))
    if cell['status'] != 'sampled':
        raise ValueError('The parent AU/boards cell must already be sampled.')
    cell['record_ids'].extend(p['id'] for p in overlay['positions'])
    cell['source_ids'] = list(dict.fromkeys(cell['source_ids'] +
        [e['source_id'] for p in overlay['positions'] for e in p['evidence']]))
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
