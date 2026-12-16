"""Offline preservation, workbook-source and bounded decision checks."""
from pathlib import Path
from datetime import datetime
import json,hashlib,re,sys,openpyxl
D=Path(__file__).resolve().parent;R=D.parents[3]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,message):
  if not ok:errors.append(message)
 def verify(x):
  p=R/x['path'];need(p.is_file(),'Missing '+x['path'])
  if p.is_file():need(sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1098,'Protected inventory')
 for x in base:verify(x)
 sources=read(D/'sources.json');ss=sources['sources'];aa=read(D/'anchors.json')['rows'];need(len(ss)==3 and len(aa)==2,'Evidence inventory')
 for s,a in zip(ss[:2],aa):
  p=Path(s['path']);need(p.is_file() and sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Workbook hash '+s['id']);need(p.read_bytes().startswith(b'PK'),'Workbook signature')
  need(datetime.fromisoformat(s['response_completed_at']).tzinfo is not None,'Capture timezone');need(not s['governed_archive'],'Archive boundary')
  w=openpyxl.load_workbook(p,read_only=True,data_only=True);rows=list(w['MySuper Products'].values);w.close();headers=list(rows[0]);need(headers==a['headers'],'Columns');need(len(rows)==a['worksheet_rows_including_header'] and len(rows)-1==a['data_rows'],'Row count')
  need(hashlib.sha256(json.dumps([list(x) for x in rows],ensure_ascii=False).encode()).hexdigest()==a['sheet_values_sha256'],'Sheet digest')
  matches=[{'worksheet_row':j,'values':dict(zip(headers,row))} for j,row in enumerate(rows[1:],2) if str(row[7])=='84421446069940'];need(matches==a['exact_pui_matches'],'Exact match screen')
  need(a['transfer_or_authorisation_history_columns']==[],'No event fields')
 need(len(aa[0]['exact_pui_matches'])==1 and aa[0]['exact_pui_matches'][0]['worksheet_row']==18,'Legacy anchor')
 need(aa[0]['exact_pui_matches'][0]['values']['Current MySuper Product Name']=='AvSuper Growth (MySuper)','Legacy identity')
 need(ss[0]['declared_extract_date'] is None and ss[1]['declared_extract_date']=='2026-11-02','Edition qualification');need(aa[1]['data_rows']==50 and aa[1]['exact_pui_matches']==[],'Current bounded absence')
 need(ss[2]['local_source_bytes'] is None and ss[2]['sha256'] is None,'Reference-only index')
 ref=sources['retrieval_log'];need(sha(Path(ref['path']))==ref['sha256'],'Retrieval log hash');logs=read(Path(ref['path']));need(len(logs)==4,'Attempt inventory');need(all('nodename nor servname' in x['error'] for x in logs[:2]),'Initial sandbox DNS failures');need(all(x['status']==200 and x['zip_signature'] for x in logs[2:]),'Successful normal downloads')
 for s,l in zip(ss[:2],logs[2:]):need(s['url']==l['url'] and s['sha256']==l['sha256'] and s['response_completed_at']==l['completed_at'],'Source provenance')
 f=read(D/'findings.json');dec=read(D/'decisions.json');log=read(D/'search-log.json');need(len(log['queries'])==9 and log['retrieval_attempts']==4,'Search inventory')
 need(log['new_access_denials']==[] and len(log['blocked_targets_not_requested'])==2 and len(log['prior_failed_targets_not_requested'])==2,'Access limits');need(not any(log[x] for x in ['bypass_attempted','pending_or_uncertain_actions','outreach_upload_publication']),'Action boundary')
 need([x['id'] for x in f['rows']]==['AVP-F1','AVP-F2','AVP-F3'],'Findings inventory')
 for x in f['rows']:need(set(x['source_ids'])<=set(s['id'] for s in ss) and bool(x['qualification']),'Evidence/qualification')
 need(f['target_pui']=='84421446069940' and f['existing_entity_id']=='ent-9526c7778e605bc8958ec2014812df2a','Existing identity');need(all(f[x] is None for x in ['product_specific_transfer_date','product_authorisation_cancellation_date','receiving_product_pui']),'Unknowns retained');need(f['accepted_product_lineage_events']==[] and not f['fund_transfer_implies_product_continuity'],'No inferred lineage')
 need([(x['amount'],x['unit']) for x in f['conflicting_amounts_preserved']]==[(2343,'AUD million'),(2.43,'AUD billion FUM')] and f['amount_reconciliation']=='unresolved','Amounts preserved')
 reg=read(R/'power-map/05-phase2/reform/apra-2021-historical-product-lineage-research.2026-09-21.json');need(reg['counts']=={'candidates':39,'evidence_backed':0,'pending':39} and all(x['research_status']=='pending' and x['lineage_events']==[] for x in reg['items']),'Original register unchanged')
 need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');verify(dec['authority_ref']);need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision coverage')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[],'Holds/IDs');need(not any(dec[x] for x in ['product_lineage_event_accepted','original_register_modified','canonical_catalogue_schema_or_queue_changed','nsw_policy_adopted']),'Application boundary')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in ss},'Unregistered citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'downloaded_workbook_hashes_checked':2,'reproduced_worksheet_screens':2,'current_product_rows_screened':50,'legacy_exact_pui_row':18,'query_requests_documented':9,'retrieval_attempts_checked':4,'reference_only_index_pages':1,'accepted_bounded_observations':3,'product_lineage_events_accepted':0,'original_register_pending_count_unchanged':39,'retained_holds':holds,'nsw_unsatisfied_gates':7,'local_links_checked':len(links),'canonical_catalogue_schema_queue_hold_or_original_register_changes':False,'limits':['Scoped preservation, not whole-workspace/live-database audit.','No complete historical register search, visual workbook review or independent transaction verification.','Current listing absence does not establish cancellation/destination; legacy edition date unverified.','Temporary workbooks are not governed archives.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
