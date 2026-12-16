"""Reproduce the bounded R1–R11 application. Output is stdout only.

Frozen research remains unchanged; reference adapters do not claim new reads.
No database, network, canonical-write or identity-resolution operation exists.
"""
import argparse
import copy
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
AREA = HERE.parent
PARENT = AREA / 'population-batch-18.2026-10-07'
RESEARCH = AREA / 'deferred-role-review.2026-10-07'
ADOPTED = ['dr-s01','dr-s02','dr-s04','dr-s05','dr-s06','dr-s07',
           'dr-s08','dr-s09','dr-s10','dr-s14','dr-s15']
LABEL_SOURCES = [['dr-s01'],['dr-s01','dr-s06'],['dr-s01','dr-s06'],
                 ['dr-s01','dr-s06'],['dr-s01'],['dr-s01'],
                 ['dr-s07','dr-s14'],['dr-s08','dr-s14'],['dr-s10','dr-s14']]
PMC_LOCATORS = [
    'Title column, Prime Minister and Cabinet portfolio, data row 3: Vice-President parenthesis; headers excluded.',
    'Title column, Prime Minister and Cabinet portfolio, data row 3: Manager of Government Business parenthesis; headers excluded.',
    'Title column, Foreign Affairs and Trade portfolio, data row 1: Leader of the Government parenthesis; headers excluded.',
    'Title column, Foreign Affairs and Trade portfolio, data row 2: Deputy Leader of the Government parenthesis; headers excluded.',
    'Title column, Home Affairs portfolio, data row 3: Leader of the House parenthesis; headers excluded.',
    'Title column, Health, Disability and Ageing portfolio, data row 2: Deputy Leader of the House parenthesis; headers excluded.'
]


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_ref(index):
    return {'file':'../deferred-role-review.2026-10-07/sources.json',
            'sha256':sha(RESEARCH/'sources.json'), 'pointer':f'/observations/{index}'}


def prepare():
    """Create schema projections plus a ledger retaining original claim scopes."""
    proposals = read(RESEARCH/'recommendations.json')
    observations = read(RESEARCH/'sources.json')['observations']
    by_source = {s['id']:s for s in observations}
    adapters = []
    sources = []
    for sid in ADOPTED:
        s = by_source[sid]
        publisher = ('Department of the Prime Minister and Cabinet' if sid=='dr-s01' else
                     'Australian Government Directory' if sid in ['dr-s07','dr-s08','dr-s09'] else
                     'Political-office media release' if sid=='dr-s10' else
                     'Liberal Party of Australia' if sid=='dr-s14' else
                     'Parliamentary Education Office' if sid=='dr-s15' else 'Parliament of Australia')
        sources.append({'id':'b19-'+sid, 'url':s['url'], 'title':s['title'],
            'publisher':publisher, 'accessed_on':s['read_on'], 'access_state':s['access_state'],
            'locator':s['locator'], 'scope':s['claim_summary'],
            'limits':s['limits']+' Adapted from the frozen 7 October research observation; no new read on the approval date.'})
        adapters.append({'catalogue_source_id':'b19-'+sid, 'research_source_id':sid,
            'origin_ref':source_ref(observations.index(s)), 'method':s['method'],
            'attempted_on':s['attempted_on'], 'read_on':s['read_on'],
            'date_observations':copy.deepcopy(s['date_observations']),
            'claim_summary':s['claim_summary'], 'limits':s['limits'],
            'new_read_claimed':False, 'dates_establish_position_validity':False})
    positions = []
    decisions = []
    for i,p in enumerate(proposals['proposals']):
        admitted = i < 9
        pid = f'gpo-{634+i:04d}' if admitted else None
        evidence = []
        for e in p['evidence']:
            s = by_source[e['source_id']]
            evidence.append({**copy.deepcopy(e), 'origin_ref':source_ref(observations.index(s)),
                'catalogue_source_id':'b19-'+s['id'] if s['id'] in ADOPTED else None,
                'role':'label_evidence' if admitted and s['id'] in LABEL_SOURCES[i] else
                       'supplementary_text_only' if s['id']=='dr-s03' else 'context_or_hold_evidence',
                'locator':s['locator'], 'limits':s['limits']})
        decisions.append({'decision_id':p['id'], 'decision':'admit_source_description' if admitted else 'retain_hold',
            'decision_applied':True, 'approved_by':'user', 'approved_on':'2026-10-08',
            'new_position_id':pid, 'catalogue_record_created':admitted,
            'title':p['title'], 'title_kind':'research_category' if i==10 else 'exact_published_label',
            'origin_id':p['origin_id'], 'origin_ref':copy.deepcopy(p['origin_ref']),
            'recommendation_ref':{'file':'../deferred-role-review.2026-10-07/recommendations.json',
                'sha256':sha(RESEARCH/'recommendations.json'), 'pointer':f'/proposals/{i}'},
            'body_id':'gpb-0270' if i==0 else p['proposed_context'],
            'role_type_id':p['proposed_role_template'],
            'accepted_scope':'published_label_and_bounded_analytical_classification' if admitted else None,
            'justification':p['justification'], 'remaining_limits':p['remaining_limits'],
            'evidence':evidence, 'record_guards':copy.deepcopy(p['record_guards']),
            'variant_deferral_exception':{'template_id':'shadow_minister', 'only_this_description':True,
                'identity_outcome':None, 'alias_approved':False,
                'frozen_variant_observations_unchanged':True} if 6<=i<=8 else None})
        if not admitted:
            continue
        label_evidence=[]
        for sid in LABEL_SOURCES[i]:
            s=by_source[sid]
            locator=s['locator']
            if sid=='dr-s01': locator=PMC_LOCATORS[i]
            elif sid=='dr-s06':
                locator=f'State/Territory contact information table, Senator column, one-based data row {dict([(1,27),(2,76),(3,25)])[i]}: exact responsibility label only.'
            elif sid=='dr-s14':
                locator=f'Embedded Title / Minister table; rendered Title-column label {dict([(6,58),(7,59),(8,81)])[i]}: {p["title"]}. Compound and conflicting prose retained in the frozen review.'
            label_evidence.append({'source_id':'b19-'+sid, 'locator':locator, 'claim_scope':'existence_and_label_only'})
        positions.append({'id':pid, 'key':'au_'+re.sub(r'[^a-z0-9]+','_',p['title'].lower()).strip('_'),
            'title':p['title'], 'record_kind':'identifiable_position', 'position_form':'office',
            'body_id':decisions[-1]['body_id'], 'jurisdiction_id':'AU', 'government_level':'commonwealth',
            'role_type_ids':[p['proposed_role_template']],
            'function_facets':['political_executive' if i==0 else 'parliamentary'],
            'classification_status':'analyst_proposed', 'identity_status':'provisional',
            'canonical_entity_id':None, 'existence_basis':'public_source_description',
            'current_status':'not_assessed', 'vacancy_status':'not_assessed', 'observed_on':'2026-10-07',
            'valid_from':None, 'valid_to':None, 'capacity':None, 'pool_boundary':None,
            'evidence':label_evidence,
            'limitations':f'User-approved {p["id"]} source description and bounded analytical classification only. '
                +p['remaining_limits']+' office is a descriptive catalogue form, not certified statutory status or employment. '
                'No holder, appointment, authority, current establishment, tenure, capacity or permanent identity is established. '
                'Source publication and observation dates are not validity dates. Broad review_status remains unreviewed; '
                'claim-level acceptance and contextual evidence are in application-ledger.json.',
            'review_status':'unreviewed'})
    templates=[{k:v for k,v in p.items() if k in ['id','label','family_id','existence_rule']}|
        {'status':'analytical_template'} for p in proposals['proposed_templates']]
    body={'id':'gpb-0270', 'label':'Federal Executive Council', 'jurisdiction_id':'AU',
          'context_kind':'institutional_context', 'canonical_entity_id':None,
          'source_ids':['b19-dr-s01','b19-dr-s02'], 'identity_status':'provisional'}
    return {
        'additions':{'positions':positions,'role_types':templates,'bodies':[body],'sources':sources},
        'source-adapters':{'recorded_on':'2026-10-08', 'new_source_reads_claimed':0, 'adapters':adapters,
            'supplementary_not_projected':['dr-s03'],
            'limits':'Eleven adapters for previously read HTML observations, not eleven newly discovered publications. '
                     'All 26 research observations remain frozen. Selected PDF text, discovery metadata and failed routes are not promoted.'},
        'application-ledger':{'recorded_on':'2026-10-08',
            'recommendation_actor':{'kind':'assistant','role':'P','human_review_claimed':False},
            'approval_actor':'user', 'approval_ref':'approval.json', 'decisions':decisions,
            'template_admissions':[{'template_id':t['id'],'approved_under':t['depends_on'],
                'scope':'analytical_template_only'} for t in proposals['proposed_templates']],
            'context_admission':{'proposed_id':'proposed_federal_executive_council','body_id':'gpb-0270',
                'approved_under':['R1'],'limits':proposals['proposed_contexts'][0]['limits']},
            'continuing_holds':['R10','R11'], 'aliases_approved':[], 'identity_cases_decided':0,
            'authority_edges_added':0, 'new_source_reads_claimed':0,
            'historical_ledgers_unchanged':True,
            'supersession_scope':'Only the nine identified admission dispositions are superseded. '
                'Historical recommendations, observations, variant groups and all other P1–P9 decisions remain unchanged.'}}


def build(additions=None):
    data=copy.deepcopy(read(PARENT/'catalog.json'))
    overlay=read(HERE/'additions.json') if additions is None else additions
    data['created_on']='2026-10-08'
    for key in ['positions','role_types','bodies','sources']:
        data[key].extend(copy.deepcopy(overlay[key]))
    ledger=prepare()['application-ledger']
    for domain in ['political_executive','legislature']:
        rows=[p for p in overlay['positions'] if
              ('political_executive' if p['function_facets']==['political_executive'] else 'legislature')==domain]
        target=next(c for c in data['coverage'] if (c['jurisdiction_id'],c['domain'])==('AU',domain))
        target['record_ids'].extend(p['id'] for p in rows)
        pids={p['id'] for p in rows}
        # Include classification/context support without mislabelling it as exact-title evidence.
        refs=[e['catalogue_source_id'] for d in ledger['decisions'] if d['new_position_id'] in pids
              for e in d['evidence'] if e['catalogue_source_id'] is not None]
        target['source_ids']=list(dict.fromkeys(target['source_ids']+refs))
    return data


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--artifact',choices=['catalog','additions','source-adapters','application-ledger'],default='catalog')
    parser.add_argument('--slice')
    args=parser.parse_args()
    result=build() if args.artifact=='catalog' else prepare()[args.artifact]
    content=json.dumps(result,indent=2,ensure_ascii=False)+'\n'
    if args.slice:
        start,end=map(int,args.slice.split(':'));content=content[start:end]
    print(content,end='')
