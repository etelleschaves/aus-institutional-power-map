"""Offline validation of partial research and scoped preservation, not missing sources."""
from pathlib import Path
from datetime import datetime
import json,hashlib,re,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'woolpoll-levy-setting.2026-11-03';T=Path('/tmp/maw-wool-statute-20261103')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2158,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 spec=importlib.util.spec_from_file_location('safe_framework_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipts')
 src=read(D/'sources.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==3 and set(p.name for p in T.iterdir())=={'retrieval-log.json'},'Failed captures only')
 for l in logs:
  need(l['status']=='failed; no retry' and 'Errno 8' in l['error'] and 'path' not in l and 'sha256' not in l,'DNS status')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Attempt times')
 ss=src['sources'];sids={s['id'] for s in ss};need(len(ss)==len(sids)==8,'Source count')
 for s in ss:need(s['evidence_status']=='reference_only_primary_web_reader' and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Evidence level')
 need(next(s for s in ss if s['id']=='excise')['PDF_pages_reported_by_reader']==23 and next(s for s in ss if s['id']=='collection')['PDF_pages_reported_by_reader']==84,'PDF identifiers')
 ed={e['source_id']:e for e in src['editions']};need(ed['excise']['section2_whole_Act_commencement']=='2025-01-01' and ed['collection']['compilation_date']=='2025-02-21','Edition dates');need(ed['rules-versions']['displayed_period']==['2025-07-01','2025-08-31'] and ed['rules-latest']['displayed_start']=='2025-09-01' and ed['excise-rules-latest']['displayed_start']=='2026-10-01' and ed['legacy-poll']['compilation_date']=='2006-08-14','Rejected substitution dates')
 aa=read(D/'anchors.json');need(len(aa['manual_rows'])==12 and aa['visual_review']==[],'Manual anchors');aids={a['id'] for a in aa['manual_rows']};pagekeys=set()
 for a in aa['manual_rows']:
  need(a['source_id'] in sids and a['locator'] and a['analyst_observation'] and not a['source_hash_bound'],'Anchor attribution')
  if a['source_id'] in ['excise','collection']:pagekeys.update((a['source_id'],p) for p in a['pdf_pages'])
 need(len(pagekeys)==21,'Selected official PDF page count')
 fs=read(D/'findings.json');ids=['WLS'+str(i) for i in range(1,6)];need(fs['research_only'] and fs['verification_status']=='partial_general_framework_verified_wool_specific_historical_chain_unresolved' and [f['id'] for f in fs['rows']]==ids,'Partial findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=aids,'Finding references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','unresolved_research_questions']}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']) and len(dec['unresolved_research_questions'])==4,'Qualified dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 pr=read(D/'process.json');need(pr['research_only'] and pr['task_outcome']=='partial_verification_with_explicit_historical_source_blocker' and pr['general_excise_framework_text_verified'] and pr['collection_C1_text_verified'] and pr['blanket_nonbinding_inference_rejected'],'Partial status')
 for k in ['collection_compilation_through_July_verified','WoolPoll2024_applicable_statutory_edition_verified','WoolPoll2024_weighting_independently_verified','AWI_polling_body_nomination_verified','actual_recommendation_verified','actual_rate_adoption_verified','wool_July2025_rate_and_application_verified','wool_collection_rules_substance_verified','customs_and_disbursement_framework_verified','actual_collection_receipts_verified','actual_AWI_receipt_or_matching_verified','canonical_application']:need(pr[k] is False,'Unresolved '+k)
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==0 and sl['failed_captures']==3 and len(sl['reader_technical_errors'])==25,'Coverage');need(all(sl[k]==0 for k in ['new_access_denials','previously_stopped_source_requests','denied_source_retries']),'No denial retry');need(not any(sl[k] for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 previous_stops=set(read(P/'next-step.json')['do_not_blindly_retry']);need(not previous_stops.intersection([l['url'] for l in logs]+[e['url'] for e in sl['reader_technical_errors']]),'Prior failed targets not retried')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and not nxt['requested_historical_verification_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and nxt['blocker'],'Honest stop')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in ss},'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'task_outcome':'partial_historical_verification','protected_files_checked':2158,'prior_safe_receipts_reproduced':prior==read(P/'verification.json'),'reference_only_sources':8,'official_substantive_Act_editions':2,'manual_locators':12,'selected_official_PDF_text_pages':21,'legacy_cover_pages':1,'captured_primary_sources':0,'fresh_extractions':0,'visual_PDF_pages':0,'failed_captures':3,'reader_technical_errors':25,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':5,'unresolved_research_questions':4,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'limits':['Scoped inventory, not whole workspace/live database.','Reference-only observations; missing source bytes cannot be revalidated offline.','2024poll editions and July2025wool-specific rules/rate/application remain unresolved; old/current substitutes rejected.','General Act mechanisms only; no actual recommendation, nomination, legal adoption, receipts or AWI payments established.','Assistant mode2 acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
