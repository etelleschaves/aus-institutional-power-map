"""Offline record consistency and scoped preservation; no source-byte proof for ATSB."""
from pathlib import Path
from datetime import datetime,date
import json,hashlib,re,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];M=R/'power-map';P=D.parent/'cgc-gst-statutory-framework.2026-11-03';H=M/'handover-overnight-v41.2026-11-03';T=Path('/tmp/maw-atsb-20261103')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,msg):
  if not b:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2068,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==2065,'Handover receipt')
 for x in hv['output_files']:verify(x)
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(M/'Project_handover_overnight_v41.2026-11-03.md').read_text()):
  if '://' not in t:
   p=(M/t).resolve();need(p.is_file(),'Handover link');links.append(str(p.relative_to(R)))
 need(links==hv['local_link_targets'] and len(links)==291,'Handover links')
 spec=importlib.util.spec_from_file_location('prev_atsb',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior==read(P/'verification.json') and prior['ok'],'CGC/TPB/Census receipts')
 src=read(D/'sources.json');assert src['retrieval_log']['path']==str(T/'retrieval-log.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==len(src['sources'])==3,'Source count')
 for s,l in zip(src['sources'],logs):
  need(s['capture_attempt']==l and s['url']==l['url'] and not s['governed_archive'] and 'reference-only' in s['evidence_status'],'Provenance')
  need(s['url'].startswith('https://www.atsb.gov.au/'),'Primary sources')
  need(l['status']=='failed; no retry' and 'timed out' in l['error'] and 'path' not in l and 'source' not in s,'No capture claim')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Attempt timestamps')
 aa=read(D/'anchors.json');need(len(aa['reference_only_locators'])==7 and not aa['raw_bytes_available'] and aa['visual_review']==[],'Reference-only boundary');aids={x['id'] for x in aa['reference_only_locators']}
 need(len(aids)==7 and all(x['source_id'] in ['report','issue','about'] for x in aa['reference_only_locators']),'Anchor refs')
 fs=read(D/'findings.json');ids=[f['id'] for f in fs['rows']];need(fs['research_only'] and ids==['ATSB'+str(i) for i in range(1,5)],'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=aids,'Evidence references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 proc=read(D/'process.json');need(proc['issue']=='RO-2020-002-SI-12' and proc['proactive_action']=='RO-2020-002-PSA-122' and proc['recommendation']=='RO-2020-002-SR-22','Separate action identifiers')
 need(proc['raw_proactive_december_response_date']=='07/12/0023' and proc['raw_recommendation_december_response_date']=='07/12/2023','Raw year discrepancy')
 need(proc['proactive_final_response_received']=='2025-07-21' and proc['recommendation_final_response_received']=='2025-07-22' and proc['reported_implementation']=='2025-06-18' and proc['finalisation']=='2025-07-22','Date distinctions')
 need(date.fromisoformat(proc['reported_implementation'])<date.fromisoformat(proc['finalisation']),'Date order')
 need(not any(proc[k] for k in ['original_correspondence_verified','historical_statutory_framework_verified','independent_implementation_verified','outcomes_verified','causal_impact_verified','canonical_application']),'Non-inference')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==0 and sl['failed_captures']==3 and sl['new_access_denials']==sl['stopped_source_requests']==0,'Search limits');need(not any(sl[k] for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 gates=read(M/'13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next scope');pl=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in src['sources']},'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Packet link');pl.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':2068,'handover41_links_checked':len(links),'CGC_TPB_Census_receipts_reproduced':prior==read(P/'verification.json'),'new_official_captures':0,'fresh_extractions_reproduced':0,'reference_only_locators':7,'PDF_visual_pages':0,'accepted_bounded_findings':4,'failed_captures':3,'new_access_denials':0,'stopped_source_requests':0,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(pl),'limits':['Scoped inventory, not whole workspace/live database.','ATSB source findings rely on web-reader text, not reproducible local source bytes; three timeouts stopped.','No historical statute, original correspondence, independent rollout verification or measured outcomes.','Source year typo and separate receipt dates retained; no liability inference.','Assistant delegated research acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
