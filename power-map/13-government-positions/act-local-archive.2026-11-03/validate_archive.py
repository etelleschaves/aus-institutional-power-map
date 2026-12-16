"""Read-only validation of seven local snapshots and their provenance."""
import hashlib,importlib.util,json,re
from datetime import datetime
from pathlib import Path
from jsonschema import Draft202012Validator,FormatChecker
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];BASE=HERE.parent

def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate():
    errors=[]
    def check(ok,msg):
        if not ok:errors.append(msg)
    def pin(x):
        p=ROOT/x['path'];check(p.is_file() and sha(p)==x['sha256'],'Pin drift: '+x['path'])
    baseline=read(HERE/'preservation-baseline.json')['files']
    for p in baseline:pin(p)
    previous=BASE/'act-archive-readiness.2026-11-03'
    for p in read(previous/'verification.json')['packet_files']:pin(p)
    spec=importlib.util.spec_from_file_location('prior_archive_assessment',previous/'validate_packet.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);prior=module.validate();errors.extend(prior['errors'])
    receipt=read(HERE/'capture-receipt.json');plan=read(HERE/'capture-plan.json');policy=read(HERE/'policy-decision.json');inventory=read(HERE/'source-inventory.json')
    for key in ['capture_plan_ref','adapter_ref','evidence_records_ref']:pin(receipt[key])
    for key in ['origin_assessment','inventory_ref','policy_decision_ref','snapshot_convention_ref']:pin(plan[key])
    pin(policy['authority_ref']);pin(policy['basis']);pin(inventory['sources'][0]['rights_decision_ref'])
    check(policy['approval_actor']=='assistant_acting_under_delegated_authority' and not policy['individual_user_review'] and not policy['independent_review'],'Attribution mismatch')
    check(policy['retained_holds']==prior['retained_spine_holds'] and not policy['holds_released'],'Hold drift')
    check(not inventory['global_inventory_modified'] and not inventory['catalogue_or_database_import'],'Inventory boundary drift')
    inputs={r['source_id']:r for r in plan['input_rows']};evidence=read(HERE/'evidence-records.json')['records'];schema=read(ROOT/'power-map/01-ontology/schemas/evidence.schema.v0.1.0.json');validator=Draft202012Validator(schema,format_checker=FormatChecker());evidence_by_id={r['source_id']:r for r in evidence}
    check(len(receipt['records'])==len(evidence)==len(inputs)==7,'Capture count drift')
    total=0
    for row in receipt['records']:
        pin(row['raw_ref']);pin(row['manifest_ref']);source=inputs[row['research_source_id']];local=source['local_copy'];manifest_path=ROOT/row['manifest_ref']['path'];m=read(manifest_path);digest=local['sha256'];t=datetime.fromisoformat(m['retrieved_at'].replace('Z','+00:00'));meta=m['metadata']
        expected=f"raw/{plan['source_catalog_id']}/{t.year:04d}/{t.month:02d}/{digest[:2]}/{digest}.pdf"
        check(t.tzinfo is not None and m['retrieved_at']==row['retrieved_at']==meta['local_capture_received_at'],'Capture time semantics mismatch')
        check(m['storage_path']==expected and (HERE/'archive'/expected).resolve()==(ROOT/row['raw_ref']['path']).resolve(),'Content-address path mismatch')
        check(m['snapshot_id']=='snap-'+digest[:32] and m['sha256']==digest==policy['source_hash_allowlist'][row['research_source_id']],'Snapshot identity mismatch')
        check(m['byte_length']==local['bytes']==row['byte_length'] and m['canonical_url']==source['url'],'Origin/length mismatch')
        check(sha(Path(local['path']))==digest,'Original temporary bytes changed')
        check(m['adapter_name']==plan['adapter_name'] and m['adapter_version']==plan['adapter_version'],'Adapter mismatch')
        check(meta['capture_kind']=='existing_local_review_copy' and meta['original_remote_retrieved_at'] is None and row['original_remote_retrieved_at'] is None,'Invented remote retrieval provenance')
        check(meta['original_observed_on']==source['recorded_observed_on'] and meta['prior_visual_pages_one_based']==local['prior_visual_pages_one_based'],'Prior observation/visual scope changed')
        check(meta['copyright_attribution']=='© Australian Capital Territory' and meta['licence_url']==policy['licence_url'] and meta['changes_to_source']=='none; unaltered bytes','Attribution/change notice mismatch')
        for key in ['policy_decision_ref','inventory_ref','predecessor_matrix_ref','adapter_code_ref']:pin(meta[key])
        check(manifest_path.read_text()==json.dumps(m,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n','Manifest not canonical JSON')
        ev=evidence_by_id[m['evidence_source_id']];errors.extend('Evidence schema: '+e.message for e in validator.iter_errors(ev))
        check(ev['snapshot_status']=='archived' and ev['content_hash']=='sha256:'+digest and ev['retrieved_at']==m['retrieved_at'] and ev['published_at'] is None,'Evidence/archive mismatch')
        check(ev['source_catalog_id']==plan['source_catalog_id'] and ev['canonical_url']==source['url'] and ev['archived_location']==row['raw_ref']['path'],'Evidence origin/path mismatch')
        check(ev['anchors'][0]['locator']==source['inspected_locators'] and ev['anchors'][0]['supports_record_ids']==[],'Unexpected canonical claim link')
        total+=row['byte_length']
    check(len(list((HERE/'archive/raw').rglob('*.pdf')))==7 and len(list((HERE/'archive/manifests').glob('*.json')))==7,'Unexpected archive files')
    check(total==receipt['bytes_archived']==10796613,'Byte count mismatch')
    check(receipt['files_uploaded']==receipt['canonical_writes']==receipt['catalogue_writes']==0 and receipt['holds_released']==[],'Execution boundary violation')
    for path in HERE.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',path.read_text()):
            if not target.startswith('https://'):check(target=='verification.json' or (path.parent/target).exists(),'Broken local link: '+target)
    return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':prior['warnings'],'protected_files_checked':len(baseline),'local_pdf_snapshots':7,'immutable_manifests_checked':7,'evidence_schema_records_checked':7,'source_bytes_archived':total,'original_temporary_hashes_checked':7,'original_remote_retrieval_times':'unknown; not fabricated','capture_time_meaning':'UTC adapter receipt of existing local copy','retained_spine_holds':policy['retained_holds'],'files_uploaded':0,'catalogue_canonical_or_schema_changes':False,'gap_ACT_G4':'seven PDFs durably preserved; six prior HTML/index references and policy HTML remain reference-only','scope':'Archive integrity, provenance and project-boundary checks; no independent legal review, canonical application or backup/restore assurance.'}
if __name__=='__main__':
    r=validate();print(json.dumps(r,indent=2));raise SystemExit(0 if r['ok'] else 1)
