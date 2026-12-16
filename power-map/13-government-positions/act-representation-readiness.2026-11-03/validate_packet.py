"""Read-only evidence and contract validation; no candidate records or imports."""
import hashlib, importlib.util, json, re
from pathlib import Path
from jsonschema import Draft202012Validator
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=HERE.parent

def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def probes():
    c=read(BASE/'population-batch-16.2026-10-07/schema.json')['properties']['positions']['items']['properties']
    e=read(ROOT/'power-map/01-ontology/schemas/entity.schema.v0.2.0.json')['properties']
    r=read(ROOT/'power-map/01-ontology/schemas/relationship.schema.v0.2.0.json')['properties']
    h=read(BASE/'review-application.2026-10-07/continuity-schema.v0.2.0.json')['properties']['concurrent_capacity_hypotheses']['items']['properties']['review']['properties']['state']
    cases=[('catalogue_null_capacity',c['capacity'],None,True),('catalogue_capacity_text',c['capacity'],'concurrent_capacity',False),('catalogue_office_form',c['position_form'],'office',True),('catalogue_capacity_form',c['position_form'],'statutory_capacity',False),('entity_null_start',e['valid_from'],None,True),('relationship_null_start',r['valid_from'],None,True),('unreviewed_hypothesis_state',h,'unreviewed',True),('accepted_hypothesis_state',h,'accepted',False),('nonexistent_capacity_predicate',r['predicate'],'CONCURRENT_CAPACITY',False),('existing_appoints_token',r['predicate'],'APPOINTS',True),('open_qualifiers',r['qualifiers'],{'capacity_note':'illustrative schema probe only'},True)]
    rows=[]
    for name,schema,value,expected in cases:
        actual=Draft202012Validator(schema).is_valid(value)
        rows.append({'probe':name,'expected_schema_valid':expected,'actual_schema_valid':actual,'passed':actual==expected})
    v=read(ROOT/'power-map/01-ontology/controlled-vocabulary.v0.2.0.json')
    office=[x['name'] for x in v['predicates'] if 'office' in x['subject_types'] and 'office' in x['object_types']]
    return {'scope':'In-memory field-contract checks; no complete canonical candidates, legal truth or admissibility claim. Valid APPOINTS token and open qualifiers do not establish semantic fitness.','probes':rows,'entity_types':len(v['entity_types']),'predicates':len(v['predicates']),'office_to_office_predicates':office,'ok':all(x['passed'] for x in rows) and office==['APPOINTS','REVIEWS_DECISION_OF','SUCCEEDS']}

def validate():
    errors=[]
    def check(ok,msg):
        if not ok:errors.append(msg)
    def pin(x):
        p=ROOT/x['path'];check(p.is_file() and sha(p)==x['sha256'],'Pin drift: '+x['path'])
    baseline=read(HERE/'preservation-baseline.json')['files']
    for x in baseline:pin(x)
    spec=importlib.util.spec_from_file_location('previous_acceptance',BASE/'act-appointment-rules-acceptance.2026-11-03/validate_acceptance.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.validate();errors.extend(prior['errors'])
    source=read(HERE/'sources.json');source_ids={x['id'] for x in source['local_sources']}
    for x in source['local_sources']:pin(x)
    release=read(ROOT/'power-map/01-ontology/releases/ontology-release.v0.3.0.json')
    for x in release['components']:pin({'path':'power-map/'+x['path'],'sha256':x['sha256']})
    f=read(HERE/'findings.json');matrix=read(HERE/'representation-matrix.json');gaps={x['id'] for x in read(HERE/'gaps.json')['gaps']}
    for x in f['accepted_inputs']:pin(x)
    check(f['retained_global_holds']==prior['retained_spine_holds'],'Hold drift')
    check(not any(f[k] for k in ['catalogue_changes','canonical_changes','schema_changes','holds_released','exercise_search_restarted','application_manifest_created']),'Scope breach')
    cat=read(BASE/'population-batch-23.2026-10-12/catalog.json');accepted=read(BASE/'act-court-registry-acceptance.2026-11-03/acceptance-ledger.json')
    check([x['description_ids'] for x in matrix['pairs']]==[['gpo-0348','gpo-0382'],['gpo-0349','gpo-0383']],'Pair scope drift')
    for pair in matrix['pairs']:
        row=next(x for x in accepted['rows'] if x['decision_id']==pair['accepted_decision_id'])
        check(pair['accepted_scope']==row['accepted_scope'] and pair['accepted_statutory_basis']==row['accepted_proposal_snapshot']['statutory_basis'],'Accepted scope/basis drift')
        for x in pair['description_snapshots']:
            original=cat['positions'][int(x['catalogue_pointer'].rsplit('/',1)[1])]
            check(x['snapshot']==original and x['id']==original['id'],'Catalogue snapshot mismatch')
        check(set(pair['source_ids'])<=source_ids,'Unknown matrix source')
    observation_ids={x['id'] for x in f['observations']}
    for x in f['observations']:check(set(x['source_ids'])<=source_ids,'Unknown observation source')
    check([p['id'] for p in f['proposals']]==['ACT-G1-P1','ACT-G1-P2','ACT-G1-P3'],'Proposal IDs mismatch')
    for p in f['proposals']:
        check(p['record_kind']=='analyst_research_recommendation' and p['canonical_assertion_type'] is None,'Inference metadata conflation')
        check(not p['accepted'] and not p['applied'],'Study preparation flags changed; use separate acceptance ledger')
        check(set(p['observation_ids'])<=observation_ids and set(p['gap_ids'])<=gaps and bool(p['alternatives']),'Missing support/gaps/alternatives')
    v=read(ROOT/'power-map/01-ontology/controlled-vocabulary.v0.2.0.json');vocab={x['name']:x for x in v['predicates']}
    for x in matrix['predicate_assessment']:check(x['frozen_definition']==vocab[x['predicate']],'Predicate definition drift')
    probe=probes();check(probe['ok'],'Schema capability probe failed')
    if (HERE/'schema-probes.json').exists():check(read(HERE/'schema-probes.json')==probe,'Saved probes drift')
    for path in HERE.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',path.read_text()):
            check(target in ['verification.json','schema-probes.json'] or (path.parent/target).exists(),'Broken local link: '+target)
    return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':prior['warnings'],'protected_files_checked':len(baseline),'local_sources_checked':len(source_ids),'release_component_pins_checked':len(release['components']),'accepted_scopes_preserved':['ACT1','ACT2','ACT3','ACT-G2-P1','ACT-G2-P2','ACT-G2-P3'],'pairs':2,'catalogue_snapshots':4,'proposals':3,'schema_probes':len(probe['probes']),'office_to_office_predicates':probe['office_to_office_predicates'],'retained_spine_holds':f['retained_global_holds'],'canonical_or_catalogue_application':False,'scope':'Local file integrity, reference/contract checks and bounded research review; no live database audit, fresh legal review, or independent review.'}

if __name__=='__main__':
    result=validate();print(json.dumps(result,indent=2));raise SystemExit(0 if result['ok'] else 1)
