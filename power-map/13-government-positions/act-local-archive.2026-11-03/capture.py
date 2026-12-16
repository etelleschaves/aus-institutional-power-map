"""Explicit local capture of seven hash-allowlisted review copies; no network or DB."""
import argparse,hashlib,json,sys
from datetime import datetime,timezone
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'power-map/system/src'))
from power_map.snapshot import capture_bytes

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def pin(p):return {'path':str(p.relative_to(ROOT)),'sha256':sha(p)}
def capture():
    receipt=HERE/'capture-receipt.json'
    if receipt.exists():raise RuntimeError('Capture receipt exists; validate before any repeat operation')
    plan=read(HERE/'capture-plan.json');policy=read(HERE/'policy-decision.json')
    for x in read(HERE/'preservation-baseline.json')['files']:
        if sha(ROOT/x['path'])!=x['sha256']:raise RuntimeError('Protected input drift: '+x['path'])
    for key in ['inventory_ref','policy_decision_ref','snapshot_convention_ref','origin_assessment']:
        x=plan[key]
        if sha(ROOT/x['path'])!=x['sha256']:raise RuntimeError('Plan input drift: '+x['path'])
    records=[];evidence=[]
    for row in plan['input_rows']:
        local=row['local_copy'];payload=Path(local['path']).read_bytes()
        digest=hashlib.sha256(payload).hexdigest()
        if digest!=local['sha256'] or digest!=policy['source_hash_allowlist'][row['source_id']] or len(payload)!=local['bytes']:raise RuntimeError('Source byte drift: '+row['source_id'])
        captured_at=datetime.now(timezone.utc).isoformat(timespec='microseconds').replace('+00:00','Z')
        metadata={'capture_kind':'existing_local_review_copy','original_remote_retrieved_at':None,'original_remote_retrieval_time_status':'unknown','local_capture_received_at':captured_at,'retrieved_at_semantics':plan['timestamp_semantics'],'origin_temporary_path':local['path'],'origin_url':row['url'],'original_observed_on':row['recorded_observed_on'],'research_source_id':row['source_id'],'title':row['title'],'edition_effective_from':row['edition_effective_from'],'edition_effective_to':row['edition_effective_to'],'prior_pdf_sha256':local['sha256'],'prior_visual_pages_one_based':local['prior_visual_pages_one_based'],'review_scope_note':'Prior selected-page review only; archival is not a new legal or rights review.','policy_decision_ref':pin(HERE/'policy-decision.json'),'inventory_ref':pin(HERE/'source-inventory.json'),'predecessor_matrix_ref':plan['origin_assessment'],'adapter_code_ref':pin(Path(__file__)),'ontology_version':plan['ontology_version'],'copyright_attribution':'© Australian Capital Territory','licence_url':policy['licence_url'],'changes_to_source':'none; unaltered bytes','endorsement':'No ACT Government endorsement implied','publication_or_upload_authorized':False}
        manifest=capture_bytes(payload,data_root=HERE/'archive',catalog_source_id=plan['source_catalog_id'],canonical_url=row['url'],retrieved_at=captured_at,content_type='application/pdf',adapter_name=plan['adapter_name'],adapter_version=plan['adapter_version'],metadata=metadata)
        raw=HERE/'archive'/manifest['storage_path'];mp=HERE/'archive/manifests'/f"{manifest['snapshot_id']}.json"
        if sha(raw)!=digest:raise RuntimeError('Captured bytes mismatch')
        records.append({'research_source_id':row['source_id'],'snapshot_id':manifest['snapshot_id'],'raw_ref':pin(raw),'manifest_ref':pin(mp),'retrieved_at':manifest['retrieved_at'],'original_remote_retrieved_at':None,'byte_length':len(payload)})
        evidence.append({'schema_version':'0.1.0','record_type':'evidence','source_id':manifest['evidence_source_id'],'source_catalog_id':plan['source_catalog_id'],'source_type':'legislation','authority_tier':1,'publisher':'Australian Capital Territory / Parliamentary Counsel’s Office','title':row['title'],'canonical_url':row['url'],'published_at':None,'retrieved_at':manifest['retrieved_at'],'snapshot_status':'archived','content_hash':'sha256:'+digest,'archived_location':str(raw.relative_to(ROOT)),'jurisdictions':['ACT'],'anchors':[{'anchor_id':'anc-act-'+row['source_id'].lower().replace('act-',''),'anchor_type':'section','locator':row['inspected_locators'],'paraphrase':'Previously reviewed source passages; consult the pinned research record for claim scope and unresolved questions.','supports_record_ids':[]}],'licence_or_use_notes':'© Australian Capital Territory. CC BY 4.0 per Register-to-JACS policy route, subject to documented exceptions. Unaltered local copy; no endorsement. See policy-decision.json.','review_status':'proposed','created_at':manifest['retrieved_at'],'updated_at':manifest['retrieved_at'],'notes':'Local research evidence sidecar, not canonical ingest. retrieved_at means adapter receipt of an existing local review copy; original remote retrieval time is unknown. No current-law, complete-lifecycle or exercise claim.'})
    (HERE/'evidence-records.json').write_text(json.dumps({'scope':'Local archive metadata only; no canonical import','records':evidence},indent=2,ensure_ascii=False)+'\n')
    result={'recorded_on':'2026-11-03','status':'local_capture_completed','capture_plan_ref':pin(HERE/'capture-plan.json'),'adapter_ref':pin(Path(__file__)),'evidence_records_ref':pin(HERE/'evidence-records.json'),'records':records,'bytes_archived':sum(r['byte_length'] for r in records),'files_uploaded':0,'canonical_writes':0,'catalogue_writes':0,'holds_released':[],'original_temp_files_retained':True}
    receipt.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'captured':len(records),'bytes':result['bytes_archived'],'receipt':str(receipt)}))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--capture',action='store_true');args=parser.parse_args()
    if not args.capture:parser.error('Explicit --capture required; use validate_archive.py for read-only checks')
    capture()
