"""Read-only delegated acceptance and preservation validation."""
import hashlib,importlib.util,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
STUDY=HERE.parent/'act-representation-readiness.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate():
    errors=[]
    def check(ok,msg):
        if not ok:errors.append(msg)
    def pin(x):
        p=ROOT/x['path'];check(p.is_file() and sha(p)==x['sha256'],'Pin drift: '+x['path'])
    protected=read(HERE/'preservation-baseline.json')['files']
    for p in protected:pin(p)
    for p in read(STUDY/'verification.json')['packet_files']:pin(p)
    spec=importlib.util.spec_from_file_location('g1_study',STUDY/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.validate();errors.extend(prior['errors'])
    a=read(HERE/'approval.json');ledger=read(HERE/'acceptance-ledger.json');f=read(STUDY/'findings.json');gaps=read(STUDY/'gaps.json')['gaps']
    for key in ['authority_ref','approved_study','approved_decision_sheet']:pin(a[key])
    pin(ledger['authority_ref']);authority=read(ROOT/a['authority_ref']['path'])
    actor='assistant_acting_under_delegated_authority'
    check(a['approval_actor']==ledger['approval_actor']==actor,'Incorrect decision attribution')
    check(a['delegating_actor']=='user' and authority['status']=='active_until_user_changes_or_revokes','Delegation source mismatch')
    check(not a['user_reviewed_individual_findings'] and not a['independent_review'],'Fabricated user/independent review')
    check(a['approved_decision_ids']==[p['id'] for p in f['proposals']]==['ACT-G1-P1','ACT-G1-P2','ACT-G1-P3'],'Decision IDs mismatch')
    check(len(ledger['rows'])==3,'Decision count mismatch')
    for i,(r,p) in enumerate(zip(ledger['rows'],f['proposals'])):
        pin(r['study_ref'])
        check(r['study_ref']['pointer']==f'/proposals/{i}' and r['decision_id']==p['id'],'Proposal pointer mismatch')
        check(r['accepted_scope']==p['statement'] and r['accepted_proposal_snapshot']==p,'Accepted scope/snapshot drift')
        check(r['supporting_observations_snapshot']==[o for o in f['observations'] if o['id'] in p['observation_ids']],'Observation snapshot mismatch')
        check(r['retained_gap_snapshot']==[g for g in gaps if g['id'] in p['gap_ids']],'Gap snapshot mismatch')
        check(r['approval_actor']==actor and not r['user_reviewed_this_finding'] and not r['independent_review'],'Row attribution error')
        check(r['status']=='accepted_bounded_research' and bool(r['decision_rationale']),'Missing disposition/rationale')
        check(not r['catalogue_applied'] and not r['canonical_applied'] and not r['schema_change_approved'],'Unauthorized application/schema claim')
    check(ledger['all_remaining_gaps_snapshot']==gaps,'Residual gaps changed')
    check(a['retained_global_holds']==ledger['retained_global_holds']==f['retained_global_holds'],'Hold drift')
    check(a['boundaries']=={'catalogue_changed':False,'canonical_changed':False,'schema_changed':False,'holds_released':[],'exercise_search_restarted':False},'Scope drift')
    for path in HERE.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',path.read_text()):check(target=='verification.json' or (path.parent/target).exists(),'Broken link: '+target)
    return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':prior['warnings'],'protected_files_checked':len(protected),'accepted_ids':a['approved_decision_ids'],'decision_actor':actor,'individual_user_review_claimed':False,'independent_review_claimed':False,'exact_scopes_and_snapshots_preserved':not errors,'retained_spine_holds':a['retained_global_holds'],'study_validation':prior,'catalogue_canonical_or_schema_changes':False,'exercise_search_restarted':False,'scope':'Delegated research disposition, exact scope and file-integrity validation; not live database audit or legal truth.'}
if __name__=='__main__':
    r=validate();print(json.dumps(r,indent=2));raise SystemExit(0 if r['ok'] else 1)
