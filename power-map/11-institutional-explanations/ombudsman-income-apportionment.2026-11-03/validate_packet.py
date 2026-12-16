from pathlib import Path
from datetime import datetime
import json,hashlib,re,sys,subprocess
D=Path(__file__).resolve().parent;R=D.parents[2];H=R/'power-map/handover-overnight-v34.2026-11-03';P=D.parent/'nathanson-statutory-framework.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1860,'Protected inventory')
 for x in base:verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1857 and hv['local_links_checked']==250 and hv['both_Nathanson_receipts_reproduced'],'v34 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 z=subprocess.run([sys.executable,str(P/'validate_packet.py')],capture_output=True,text=True);reproduced=z.returncode==0 and json.loads(z.stdout)==read(P/'verification.json');need(reproduced,'Nathanson receipt reproduction')
 ss=read(D/'sources.json');verify(ss['retrieval_log']);logs=read(R/ss['retrieval_log']['path']);need(len(logs)==len(ss['sources'])==3,'Attempt count');sources={s['id']:s for s in ss['sources']};need(list(sources)==['report','release','dss-statement'],'Source identities')
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['url']==l['url'],'Attempt mapping');expected='The read operation timed out' if s['id']=='dss-statement' else 'HTTP Error 403: Forbidden';need(l['status']=='failed; no retry' and l['error']==s['capture_status']==expected and 'path' not in l,'Capture status');need(s['evidence_mode']=='reference_only_primary_web_reader_text' and all(s[k] is None for k in ['path','sha256','text_path']) and not s['governed_archive'] and not s['visual_review'],'Unsupported provenance')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Attempt times')
 aa=read(D/'anchors.json')['rows'];ids={a['id'] for a in aa};need(ids=={'OB-A'+str(i) for i in range(1,13)},'Manual anchors')
 for a in aa:need(a['source_id'] in sources and a['locator'] and a['observation'] and a['mode']=='manual_reference_to_web_reader_text' and not a['source_byte_bound'] and not a['page_visual_checked'],'Reference anchor')
 m=read(D/'mechanism.json');need([e['date'] for e in m['events']]==['2023-02','2023-08-29','2023-10-10','2023-10-25','2023-12-04'],'Chronology');need(m['canonical_edges_proposed']==[] and len(m['actors'])==3 and len(m['gaps'])==6,'Mechanism bounds')
 for e in m['events']:need(e['anchor'] in ids,'Event anchor')
 recs=m['recommendations'];need([x['number'] for x in recs]==list('12345678') and all(x['acceptance_evidence'] and not x['implementation_verified'] for x in recs),'Recommendation/implementation distinction')
 c=m['count_limits'];need(c['sum_of_displayed_components']==c['review_requests']+c['explanation_requests']+c['potential_debts_approximate']==108533 and c['as_at']=='2023-08-29' and c['report_summary']=='approximately108000','Count scope')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['OB-F'+str(i) for i in range(1,7)] and fs['research_only'] and not fs['historical_statutory_framework_or_completed_remediation_verified'] and not fs['source_bytes_or_visual_review_verified'],'Finding limits')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=ids,'Finding locators')
 dec=read(D/'decisions.json');prev=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in prev.items() if k!='rows'},'Authority/holds');verify(dec['authority_ref']);need([x['finding_id'] for x in dec['rows']]==fids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['technical_capture_timeouts']==1 and sl['new_access_denials']==2 and sl['successful_captures']==0,'Search status');need(len(sl['screenshot_attempts'])==2 and all('no reviewable image' in x['result'] for x in sl['screenshot_attempts']),'Visual limits');need(sl['concurrency_disclosure'] and ss['capture_concurrency_limit'],'Concurrency limitation');need(not any(sl[k] for k in ['stopped_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['user_decision_required_now'],'Next scope')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in [s['url'] for s in ss['sources']],'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision34_links_checked':250,'Nathanson_statutory_receipt_reproduced':reproduced,'reference_only_sources':3,'manual_anchors_checked_for_consistency':12,'source_byte_hashes_checked':0,'fresh_extractions_reproduced':0,'visual_pages_reviewed':0,'accepted_bounded_findings':6,'technical_capture_timeouts':1,'new_source_access_denials':2,'stopped_source_retries':0,'pending_or_uncertain_actions':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped preservation and consistency, not full workspace/live database audit or legal truth verification.','Three reference-only primary observations; twoPDF403s and oneHTMLtimeout stopped.','No raw source bytes, reproducible extraction, governed archive or completed visual review.','Image-only agency appendix not inspected; acceptance attributed to report body and release.','Historical Act, original notices/delegations and completed remediation unverified.','Parallel capture failures disclosed after reader follow-ups; no subsequent requests after disclosure.','Assistant mode2 research acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
