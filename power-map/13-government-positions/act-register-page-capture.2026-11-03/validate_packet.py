"""Read-only snapshot, semantic evidence and protected-state validation."""
import hashlib,importlib.util,json,re
from datetime import datetime
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];BASE=HERE.parent

def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(name,p):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def validate():
 errors=[]
 def check(ok,msg):
  if not ok:errors.append(msg)
 def pin(x):
  p=ROOT/x['path'];check(p.is_file() and sha(p)==x['sha256'],'Pin drift: '+x['path'])
 baseline=read(HERE/'preservation-baseline.json')['files']
 for p in baseline:pin(p)
 prev=BASE/'act-local-archive.2026-11-03'
 for p in read(prev/'verification.json')['packet_files']:pin(p)
 prior=load('prior_pdf_archive',prev/'validate_archive.py').validate();errors.extend(prior['errors'])
 capture=load('page_capture',HERE/'capture_pages.py');receipt=read(HERE/'capture-receipt.json');log=read(HERE/'retrieval-log.json');dec=read(HERE/'decisions.json');inv=read(HERE/'source-inventory.json')['sources'][0];checks=read(HERE/'semantic-checks.json')['targets']
 for x in [receipt['retrieval_log_ref'],receipt['archiver_ref'],log['retriever_ref'],dec['authority_ref'],dec['prior_policy_decision_ref'],inv['decision_ref']]:pin(x)
 expected=['ACT-S1','ACT-S5','ACT-S9','ACT-S11','ACT-G2-INDEX','POLICY-REGISTER'];check([r['id'] for r in receipt['records']]==expected==[r['id'] for r in log['completed_responses']],'Target list drift')
 total=0
 for row,origin in zip(receipt['records'],log['completed_responses']):
  pin(row['raw_ref']);pin(row['manifest_ref']);raw=ROOT/row['raw_ref']['path'];mp=ROOT/row['manifest_ref']['path'];m=read(mp);meta=m['metadata'];digest=origin['sha256'];t=datetime.fromisoformat(origin['retrieved_at'].replace('Z','+00:00'));started=datetime.fromisoformat(origin['request_started_at'].replace('Z','+00:00'));archived=datetime.fromisoformat(meta['archived_at'].replace('Z','+00:00'))
  check(started<=t<=archived and started.tzinfo is not None,'Invalid timestamp order')
  check(m['retrieved_at']==row['retrieved_at']==meta['response_received_at']==origin['retrieved_at'],'Retrieval provenance mismatch')
  check(meta['acquisition_kind']=='fresh_public_http_response' and meta['earlier_unarchived_page_retrieved_at'] is None,'Historical retrieval time invented')
  check(m['sha256']==digest==inv['allowed_response_hashes'][row['id']]==sha(raw),'Byte hash mismatch')
  check(m['snapshot_id']=='snap-'+digest[:32] and m['byte_length']==row['bytes']==origin['bytes'],'Snapshot identity/length mismatch')
  path=f"raw/{inv['source_id']}/{t.year:04d}/{t.month:02d}/{digest[:2]}/{digest}.html"
  check(m['storage_path']==path and (HERE/'archive'/path).resolve()==raw.resolve(),'Content-address path mismatch')
  check(m['canonical_url']==origin['requested_url'] and meta['effective_url']==origin['effective_url'] and meta['http_status']==200 and m['content_type']=='text/html','HTTP/source mismatch')
  result=capture.inspect(raw.read_bytes(),checks[row['id']]);check(result['ok'] and result==row['semantic_check']==meta['semantic_check'],'Semantic check mismatch')
  for key in ['retriever_ref','archiver_ref','retrieval_log_ref','decision_ref','inventory_ref']:pin(meta[key])
  check(meta['copyright_attribution']=='© Australian Capital Territory' and meta['changes_to_payload']=='none' and not meta['embedded_assets_fetched'] and not meta['scripts_executed'],'Capture boundary mismatch')
  check(mp.read_text()==json.dumps(m,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n','Manifest canonical JSON mismatch');total+=row['bytes']
 check(len(list((HERE/'archive/raw').rglob('*.html')))==6 and len(list((HERE/'archive/manifests').glob('*.json')))==6,'Unexpected archive contents')
 failure=log['failure'];check(failure==receipt['failed_target'] and failure['http_status']==403 and not failure['response_bytes_saved'] and not failure['retry_performed'],'Failed-route outcome drift')
 check(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Decision attribution mismatch')
 check(dec['retained_holds']==prior['retained_spine_holds'] and dec['holds_released']==[],'Hold drift')
 check(receipt['uploads']==receipt['canonical_writes']==receipt['catalogue_writes']==0 and receipt['holds_released']==[],'Execution scope drift')
 check(total==receipt['bytes_archived']==1093344,'Byte count drift')
 for p in HERE.glob('*.md'):
  for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):check(target=='verification.json' or (p.parent/target).exists(),'Broken local link: '+target)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':[],'protected_files_checked':len(baseline),'metadata_pages_archived':5,'register_policy_pages_archived':1,'raw_and_manifest_pairs':6,'source_bytes_archived':total,'semantic_checks_passed':not errors,'time_semantics':'Actual fresh HTTP response completion, with separate request-start and archive times; earlier retrievals unknown.','blocked_source':failure,'retained_spine_holds':dec['retained_holds'],'uploads':0,'canonical_catalogue_or_hold_changes':False,'scope':'Local preservation, targeted semantic evidence and provenance; no legal-status adjudication, new exercise finding or backup assurance.'}
if __name__=='__main__':
 r=validate();print(json.dumps(r,indent=2));raise SystemExit(0 if r['ok'] else 1)
