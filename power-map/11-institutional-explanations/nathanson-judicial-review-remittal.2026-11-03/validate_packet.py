from pathlib import Path
from datetime import datetime
import json,hashlib,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2];H=R/'power-map/handover-overnight-v33.2026-11-03';P=D.parent/'pbs-trikafta-historical-listing.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1835,'Protected inventory')
 for x in base:verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1832 and hv['local_links_checked']==245 and hv['both_Trikafta_receipts_reproduced'],'v33 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');verify(ss['retrieval_log']);logs=read(R/ss['retrieval_log']['path']);need(len(logs)==len(ss['sources'])==4,'Attempt count');sources={s['id']:s for s in ss['sources']};need(list(sources)==['case','judgment-page','judgment','summary'],'Source identities')
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['url']==l['url'],'Source attempt mapping');need(l['status']=='failed; no retry' and l['error']=='The read operation timed out' and 'path' not in l,'Timeout status');need(s['evidence_mode']=='reference_only_primary_web_reader_text' and all(s[k] is None for k in ['path','sha256','text_path']) and not s['governed_archive'] and not s['visual_review'],'No unsupported archival or visual claim')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Attempt times')
 aa=read(D/'anchors.json')['rows'];ids={a['id'] for a in aa};need(ids=={'NAT-A'+str(i) for i in range(1,11)},'Manual anchors')
 for a in aa:need(a['source_id'] in sources and a['locator'] and a['observation'] and a['mode']=='manual_reference_to_web_reader_text' and not a['source_byte_bound'] and not a['page_visual_checked'],'Reference-only anchor')
 m=read(D/'mechanism.json');dates=[e['date'] for e in m['events']];need(dates==['2018','2019-01-10','2019-02-28','2019-04-04','2019-10-18','2020-10-09','2022-08-17'],'Historical chronology');need(m['canonical_edges_proposed']==[] and len(m['actors'])==4 and len(m['gaps'])==6,'Mechanism bounds')
 for e in m['events']:need(e['anchor'] in ids and e['evidence'],'Qualified event')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['NAT-F'+str(i) for i in range(1,7)] and fs['research_only'] and not fs['historical_statute_original_delegations_or_post_remittal_outcome_verified'] and not fs['source_bytes_or_visual_review_verified'],'Finding limits')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=ids,'Finding locator')
 dec=read(D/'decisions.json');prev=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in prev.items() if k!='rows'},'Authority and holds');verify(dec['authority_ref']);need([x['finding_id'] for x in dec['rows']]==fids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Accepted scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['technical_capture_timeouts']==4 and sl['successful_captures']==sl['new_access_denials']==0,'Search status');need(len(sl['screenshot_attempts'])==3 and all('no reviewable image' in x['result'] for x in sl['screenshot_attempts']),'Screenshot limits');need(not any(sl[k] for k in ['stopped_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['user_decision_required_now'],'Next scope')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in [s['url'] for s in ss['sources']],'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision33_links_checked':245,'prior_Trikafta_validation':'Pinned v33 receipt confirms both packet receipts reproduced','reference_only_sources':4,'manual_anchors_checked_for_consistency':10,'source_byte_hashes_checked':0,'fresh_extractions_reproduced':0,'visual_pages_reviewed':0,'accepted_bounded_findings':6,'technical_capture_timeouts':4,'new_source_access_denials':0,'stopped_source_retries':0,'pending_or_uncertain_actions':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped preservation and internal consistency, not full workspace/live database or legal truth verification.','Four reference-only primary observations; all direct captures timed out and stopped.','No raw source bytes, reproducible source extraction, governed archive or completed visual review.','Original delegation/directions/historical statutory editions and post-remittal outcome unverified.','Selected reasoning, not exhaustive separate opinions or later doctrinal treatment.','Assistant mode2 research acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
