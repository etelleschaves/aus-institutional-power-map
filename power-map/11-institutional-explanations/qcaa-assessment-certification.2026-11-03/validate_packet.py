"""Check scoped preservation and research bookkeeping; missing source bytes are not verified."""
from pathlib import Path
from datetime import datetime
import json,hashlib,re,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'woolpoll-statutory-framework.2026-11-03';HD=R/'power-map/handover-overnight-v45.2026-11-03';H=R/'power-map/Project_handover_overnight_v45.2026-11-03.md';T=Path('/tmp/maw-qcaa-20261103')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2172,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 spec=importlib.util.spec_from_file_location('safe_qcaa_predecessor',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipts')
 hv=read(HD/'verification.json');need(hv['ok'] and hv['protected_files_checked']==2169 and hv['dated_case_packets_indexed']==122,'Handover45')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 actual=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',H.read_text()):
  if '://' not in t:actual.append(str((H.parent/t).resolve().relative_to(R)))
 need(actual==hv['local_link_targets'] and len(actual)==312,'Handover link list')
 src=read(D/'sources.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==4 and set(p.name for p in T.iterdir())=={'retrieval-log.json'},'No captured source bytes')
 for l in logs:
  need(l['status']=='failed; no retry' and 'Errno 8' in l['error'] and 'path' not in l and 'sha256' not in l,'DNS failure record')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Attempt timestamps')
 ss=src['sources'];sids={s['id'] for s in ss};need(len(ss)==len(sids)==4,'Sources')
 need({s['url'] for s in ss}=={l['url'] for l in logs},'Capture/source match')
 for s in ss:need(s['evidence_status']=='reference_only_primary_web_reader' and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Evidence level')
 need({s['id']:s['PDF_pages_reported_by_reader'] for s in ss}=={'annual':75,'board':2,'endorsement':None,'confirmation':None},'Document identities')
 aa=read(D/'anchors.json');need(len(aa['manual_rows'])==9 and aa['visual_review']==[] and aa['agenda_basis']['section']=='67','Anchor scope');aids={a['id'] for a in aa['manual_rows']};pagekeys=set()
 for a in aa['manual_rows']:
  need(a['source_id'] in sids and a['locator'] and a['analyst_observation'] and not a['source_hash_bound'],'Anchor attribution');pagekeys.update((a['source_id'],p) for p in a['pdf_pages'])
 need(len(pagekeys)==9,'Nine selected PDF text pages')
 fs=read(D/'findings.json');ids=['QCA'+str(i) for i in range(1,7)];need(fs['research_only'] and [f['id'] for f in fs['rows']]==ids,'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=aids,'Finding references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k not in ['rows','unresolved_research_questions']},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Decisions')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 pr=read(D/'process.json');need(pr['research_only'] and pr['agenda_section']=='67','Process scope')
 for k in ['historical_statute_verified','operative_historical_handbook_verified','individual_delegations_verified','full_board_minutes_or_application_verified','individual_assessment_or_student_award_verified','independent_learning_or_equity_outcomes_verified','canonical_application']:need(pr[k] is False,'Unverified '+k)
 ev=pr['recognition_events'];need(len(ev)==4 and [x['potential_QCE_credit'] for x in ev]==[1,1,2,None] and ev[-1]['reported_decision']=='not recognise','Recognition not actual award')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==0 and sl['failed_captures']==4 and sl['PDF_screenshot_requests']==3 and sl['inspectable_screenshot_images']==0,'Source limitations')
 need(all(sl[k]==0 for k in ['new_access_denials','previously_stopped_source_requests','denied_source_retries']),'No stopped-source retries')
 need(not any(sl[k] for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and set(nxt['do_not_blindly_retry'])=={x['url'] for x in logs},'Next boundary')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in ss},'Citation '+t)
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'prior_safe_receipts_reproduced':prior==read(P/'verification.json'),'handover45_links_checked':len(actual),'reference_only_sources':4,'manual_locators':9,'selected_PDF_text_pages':9,'captured_primary_sources':0,'fresh_extractions':0,'visual_PDF_pages':0,'failed_captures':4,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':6,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'limits':['Scoped inventory, not whole workspace/live database.','Reference-only source observations cannot be revalidated offline without missing bytes.','Published summary and issuer operational figures; not individual awards, historical-law verification or independent outcomes.','Current2025/2026 guidance not treated as historical2024 text.','Assistant mode2 acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
