"""Read-only scoped validation of the reference-only delegation search."""
from pathlib import Path
import hashlib,json,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):need((R/x['path']).is_file() and sha(R/x['path'])==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1329,'Inventory')
 for x in base:verify(x)
 O=D.parent/'aofm-green-bond-statutory-framework.2026-11-03';G=R/'power-map/00-governance/auto-approval-mode2.2026-11-03'
 for p,script in [(O,'validate_packet.py'),(G,'validate_record.py')]:
  r=subprocess.run([sys.executable,str(p/script)],capture_output=True,text=True);need(r.returncode==0 and json.loads(r.stdout)==read(p/'verification.json'),'Reproduced receipt '+str(p))
 ss=read(D/'sources.json');verify(ss['prior_law_receipt']);verify(ss['prior_law_anchors']);need(ss['reference_only'] and ss['new_raw_source_hashes']==ss['new_visual_pages']==0 and len(ss['sources'])==2,'Reference-only limits')
 ids={s['id'] for s in ss['sources']};need(ids=={'governance','audit'},'Source identities')
 for s in ss['sources']:need(s['raw_capture'] is None and not s['visual_review'] and bool(s['locator']) and bool(s['temporal_scope']),'Source scope')
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['GD-F'+str(i) for i in range(1,5)] and all(v is False for k,v in fs.items() if k!='rows'),'Finding limits')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and bool(f['qualification']),'Finding refs')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['authority_ref']==pin(G/'authority.json') and dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Mode2 attribution')
 need([x['finding_id'] for x in dec['rows']]==[f['id'] for f in fs['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Holds and scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 sl=read(D/'search-log.json');lr=sl['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Failure log hash');logs=read(Path(lr['path']));need(logs==sl['download_attempts'] and len(logs)==2 and all(x.get('error')=='The read operation timed out' and 'path' not in x and 'status' not in x for x in logs),'Failure outcomes')
 need(len(sl['queries'])==4 and sl['successful_downloads']==0 and sl['failed_downloads']==2 and sl['new_access_denials']==[],'Coverage');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['user_decision_required_now'],'Next disposition')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in ss['sources']},'Citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==8,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'new_reference_only_sources':2,'new_source_hashes_or_visual_pages':0,'manual_source_locators':2,'failure_logs_checked':2,'prior_law_inputs_rechecked':6,'prior_law_and_mode2_receipts_reproduced':True,'accepted_bounded_findings':4,'local_links_checked':len(links),'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'original_GG_instrument_or_commencement_verified':False,'limits':['Incomplete search; no absence or invalidity conclusion.','New sources are web-reader text references; byte requests timed out.','Scoped integrity and prior input checks, not live DB or independent legal review.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
