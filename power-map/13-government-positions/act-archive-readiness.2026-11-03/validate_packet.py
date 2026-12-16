"""Validate archival-readiness assessment without capturing or moving bytes."""
import hashlib,importlib.util,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=HERE.parent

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
    spec=importlib.util.spec_from_file_location('g1_accept',BASE/'act-representation-readiness-acceptance.2026-11-03/validate_acceptance.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.validate();errors.extend(prior['errors'])
    for p in read(BASE/'act-representation-readiness-acceptance.2026-11-03/verification.json')['packet_files']:pin(p)
    sources=read(HERE/'sources.json')
    for p in sources['local_sources']:pin(p)
    matrix=read(HERE/'readiness-matrix.json');rows=matrix['rows'];byid={x['source_id']:x for x in rows}
    original=read(BASE/'act-court-registry.2026-11-03/sources.json')['sources']
    g2=read(BASE/'act-appointment-rules.2026-11-03/sources.json')['sources'];law=next(s for s in g2 if s['id']=='ACT-G2-S1')
    expected={s['id']:s['url'] for s in original};expected[law['id']]=law['url'];expected['ACT-G2-INDEX']=law['index_url']
    check({sid:r['url'] for sid,r in byid.items()}==expected and len(rows)==13,'Archive-target reference scope changed')
    visual=read(BASE/'act-court-registry.2026-11-03/review-followup/visual-review.json')['sources'];pdfs={s['source_id']:s for s in visual};pdfs[law['id']]=law
    total_bytes=0;pages=0
    for row in rows:
        check(row['archive_status']=='reference_only' and row['readiness']=='not_ready_for_governed_archive','Unsupported archive/readiness claim')
        check(row['original_retrieved_at'] is None and row['source_catalog_id'] is None and row['manifest_path'] is None and row['archived_location'] is None and not row['governed_snapshot_created'],'Invented archival metadata')
        copy=row['local_copy']
        if copy:
            s=pdfs[row['source_id']];p=Path(copy['path']);check(p.is_file(),'Missing temporary PDF: '+str(p))
            if p.is_file():
                check(sha(p)==copy['sha256']==s['sha256'] and p.stat().st_size==copy['bytes']==s['bytes'],'PDF byte drift: '+row['source_id'])
                check(p.open('rb').read(5)==b'%PDF-','PDF signature mismatch')
            check(copy['prior_visual_pages_one_based']==s['pdf_pages_one_based'],'Visual scope drift')
            total_bytes+=copy['bytes'];pages+=len(copy['prior_visual_pages_one_based'])
    check(sum(bool(r['local_copy']) for r in rows)==7 and pages==42,'PDF/visual counts mismatch')
    check(matrix['counts']=={'total_references':13,'temporary_pdfs':7,'html_references_without_local_semantic_bytes':6,'prior_selected_visual_pages':42,'archive_ready':0,'governed_snapshots_created':0},'Summary count mismatch')
    inventory=read(ROOT/'power-map/02-sources/source-inventory.v0.1.0.json')['sources']
    check(len(inventory)==34 and not any('legislation.act.gov.au' in str(s) or 'courts.act.gov.au' in str(s) for s in inventory),'Inventory applicability changed')
    f=read(HERE/'findings.json');d=read(HERE/'decisions.json');pin(d['authority_ref']);pin(d['study_ref'])
    check(d['approval_actor']=='assistant_acting_under_delegated_authority' and not d['individual_user_review'] and not d['independent_review'],'Decision attribution mismatch')
    check([r['decision_id'] for r in d['rows']]==[p['id'] for p in f['proposals']]==['ACT-AR1','ACT-AR2','ACT-AR3'],'Decision IDs mismatch')
    for row,p in zip(d['rows'],f['proposals']):
        check(row['accepted_scope']==p['statement'] and row['accepted_proposal_snapshot']==p,'Decision scope/snapshot mismatch')
        check(row['status']=='accepted_bounded_research' and not row['archive_authorized'] and not row['canonical_applied'],'Assessment/application conflation')
    check(f['holds_retained']==d['holds_retained']==prior['retained_spine_holds'],'Hold drift')
    check(not any(f[k] for k in ['archival_performed','files_uploaded','canonical_or_catalogue_changes','exercise_search_restarted']),'Boundary drift')
    check(read(HERE/'next-step.json')['status']=='identified_not_started','Follow-on incorrectly claimed complete')
    check(not (HERE/'raw').exists() and not (HERE/'manifests').exists(),'Unexpected archival directories')
    check(all(p.suffix in ['.json','.md','.py'] for p in HERE.iterdir()),'Unexpected source content in assessment folder')
    for path in HERE.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',path.read_text()):
            if not target.startswith('https://'):check(target=='verification.json' or (path.parent/target).exists(),'Broken local link: '+target)
    return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':prior['warnings'],'protected_files_checked':len(protected),'references_assessed':13,'temporary_pdf_hashes_checked':7,'verified_pdf_bytes':total_bytes,'html_references_without_local_semantic_snapshots':6,'prior_visual_pages_preserved':pages,'research_decisions':['ACT-AR1','ACT-AR2','ACT-AR3'],'decision_actor':d['approval_actor'],'governed_archives_created':0,'source_files_uploaded':0,'catalogue_canonical_or_hold_changes':False,'retained_spine_holds':d['holds_retained'],'scope':'Assessment integrity and reference/byte checks; not archival execution, full rights clearance, independent review or live database audit.'}
if __name__=='__main__':
    r=validate();print(json.dumps(r,indent=2));raise SystemExit(0 if r['ok'] else 1)
