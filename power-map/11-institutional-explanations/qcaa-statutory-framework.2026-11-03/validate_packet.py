"""Validate scoped preservation, provenance boundaries and internal references, not absent source bytes."""
from pathlib import Path
from datetime import datetime
import json,hashlib,re,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'qcaa-assessment-certification.2026-11-03';T=Path('/tmp/maw-qcaa-law-20261103')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2183,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 spec=importlib.util.spec_from_file_location('safe_qcaa_law_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipts')
 src=read(D/'sources.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==2 and set(p.name for p in T.iterdir())=={'retrieval-log.json'},'No source bytes')
 for l in logs:
  need(l['status']=='failed; no retry' and 'Errno 8' in l['error'] and 'path' not in l and 'sha256' not in l,'DNS record')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Attempt time')
 ss=src['sources'];sids={s['id'] for s in ss};need(len(ss)==len(sids)==8,'Eight sources')
 for s in ss:need(s['evidence_status']=='reference_only_primary_web_reader' and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Evidence status')
 ed=src['edition_selection'];need(ed['target_date']=='2024-12-04' and ed['act_reprint_date']=='2024-02-01' and ed['regulation_reprint_date']=='2022-06-17' and ed['expiry_reprint_date']=='2024-08-31' and ed['expiry_extension_until']=='2025-08-31','Historical editions')
 aa=read(D/'anchors.json');need(len(aa['manual_rows'])==16 and aa['visual_review']==[],'Manual anchors');aids={a['id'] for a in aa['manual_rows']};pagekeys=set()
 for a in aa['manual_rows']:
  need(a['source_id'] in sids and a['locator'] and a['analyst_observation'] and not a['source_hash_bound'],'Anchor attribution');pagekeys.update((a['source_id'],p) for p in a['pdf_pages'])
  if a['pdf_pages']:need(max(a['pdf_pages'])<=next(s['PDF_pages_reported_by_reader'] for s in ss if s['id']==a['source_id']),'Page bounds')
 need(not any(k[0]=='expiry-2025-rejected' for k in pagekeys),'Later edition not relied upon')
 fs=read(D/'findings.json');ids=['QCS'+str(i) for i in range(1,8)];need(fs['research_only'] and fs['target_date']=='2024-12-04' and [f['id'] for f in fs['rows']]==ids,'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=aids,'Finding reference')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Qualified dispositions')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 pr=read(D/'process.json');need(pr['research_only'] and pr['target_date']=='2024-12-04' and pr['selected_historical_framework_verified_at_reference_only_level'] and pr['expiry_extension_verified'],'Framework scope')
 for k in ['actual_historical_guidelines_verified','actual_delegation_verified','actual_written_minister_approval_verified','actual_consent_and_recognition_notices_verified','historical_recognised_list_publication_verified','actual_individual_credit_or_award_verified','independent_outcome_verified','canonical_application']:need(pr[k] is False,'Unverified '+k)
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==0 and sl['failed_captures']==2 and len(sl['reader_technical_errors'])==2 and sl['PDF_screenshot_requests']==2 and sl['inspectable_screenshot_images']==0,'Source limits')
 need(all(sl[k]==0 for k in ['new_access_denials','previously_stopped_source_requests','denied_source_retries']),'No denied retry')
 need(not any(sl[k] for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 oldstops=set(read(P/'next-step.json')['do_not_blindly_retry']);targets={s['url'] for s in ss}|{x['url'] for x in sl['reader_technical_errors']};need(not oldstops.intersection(targets),'Prior DNS targets not retried')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and set(nxt['do_not_blindly_retry'])=={x['url'] for x in logs+sl['reader_technical_errors']},'Next boundary')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in ss},'Citation '+t)
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'prior_safe_receipts_reproduced':prior==read(P/'verification.json'),'reference_only_sources':8,'historical_PDF_editions_used':4,'manual_locators':16,'selected_PDF_text_pages':len(pagekeys),'captured_primary_sources':0,'fresh_extractions':0,'visual_PDF_pages':0,'failed_captures':2,'reader_technical_errors':2,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':7,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'limits':['Scoped inventory, not whole workspace/live database.','Official retrospective texts read through web tool; source text cannot be revalidated offline without saved bytes.','Historical framework does not establish actual guidelines, delegation, approval, consent, notices, listing or individual awards.','Date metadata and schedule-reference discrepancies preserved.','Assistant mode2 acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
