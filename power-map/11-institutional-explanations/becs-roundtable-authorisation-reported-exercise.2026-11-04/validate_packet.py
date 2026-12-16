"""Scoped integrity and authority/exercise boundary checks, not full legal or compliance assurance."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'nbn-accan-response-access-check.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3100,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_becs_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={x['id'] for x in ss};urls={x['url'] for x in ss};need(len(ss)==len(sids)==len(urls)==4 and sum(x['substantive_content_read'] for x in ss)==3,'Source scope')
 for x in ss:need(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Reference-only source')
 need({x['id']:x['PDF_pages'] for x in ss if x['PDF_pages'] is not None}=={'determination':20,'quarterly':14},'Original PDF metadata')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==9 and aa['visual_review']==[],'Nine selected locators')
 for x in aa['manual_rows']:
  need(x['source_id'] in sids and x['locator'] and x['observation'] and not x['source_hash_bound'],'Anchor')
  cap=20 if x['source_id']=='determination' else 14 if x['source_id']=='quarterly' else 0;need(all(0<=p<cap for p in x['pdf_pages']),'Selected page bound')
 fs=read(D/'findings.json');ids=['BE'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='68' and fs['cross_reference_agenda_sections']==['64','3','25'] and [x['id'] for x in fs['rows']]==ids,'Agenda/findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified evidence')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No exercise/compliance/application inference')
 t=fs['dates_and_counts'];need(t['authorisation']=='AA1000690' and t['determination_made']=='2025-08-01' and t['conditional_commencement_if_no_review']==t['reported_commencement']==t['report_period_start']=='2025-08-23' and t['stated_authorisation_months']==18 and t['stated_authorisation_expiry']=='2027-01-31','Conditional versus reported dates')
 need(t['report_period_end']=='2025-11-21' and t['reported_roundtable_dates']==['2025-09-05','2025-10-16','2025-11-21'] and t['summaries_enclosed']==2 and t['third_summary_deferred_to_next_report'] and t['reported_submissions']==68 and t['reported_consultation_findings_publication']=='2025-11-20','Reported activity/coverage')
 need(t['historical_proposed_BECS_target_month']=='2030-06' and not t['review_outcome_or_current_target_verified'],'Historical target not current status')
 need('excludes implementation' in fs['rows'][1]['finding'] and 'no actual delegate' in fs['rows'][2]['qualification'] and 'no independent review-history' in fs['rows'][3]['qualification'],'Key authority limits')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application/individual review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','permission_excludes_agreement_implementation','conditions_not_assumed_complied','conditional_and_reported_commencement_separate','public_summaries_not_verbatim_minutes','historical_target_not_current_verified_deadline','failed_source_stopped_without_snippet_reconstruction'];negative=['historical_law_full_current_status_verified','complete_conditioncompliance_or_breach_verified','implemented_migration_or_causal_outcomes_verified','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['query_calls']==3 and sl['unique_opened_primary_targets']==4 and sl['substantive_source_records_read']==3 and sl['HTML_sources_read']==1 and sl['PDF_sources_selected_text_read']==2 and sl['PDF_page_counts']==[20,14] and sl['guarded_source_operations']==6,'Coverage')
 fails=sl['failed_source_requests'];need(len(fails)==1 and fails[0]['attempts']==sl['technical_failed_request_attempts']==1 and fails[0]['url']==next(x['url'] for x in ss if x['id']=='rba2026-target') and fails[0]['outcome']=='technical_unavailable_stopped_without_retry','One stopped target')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next scope')
 need(nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry']+[fails[0]['url']] and len(nxt['do_not_blindly_retry'])==72 and nxt['new_stopped_sources']==fails and nxt['inherited_stops_preserved'],'Stop inheritance')
 need(nxt['stopped_url_aliases']==oldnext['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==oldnext['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==71 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in oldnext['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[fails[0]['url']],'Preflight input')
 ops=pf['source_operations'];need(len(ops)==6 and {x['url'] for x in ops}==urls and sum(x['url']==fails[0]['url'] for x in ops)==1,'All targets, no failed retry')
 stopped=set(oldnext['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']),'Guarded source')
 hv=read(R/'power-map/handover-overnight-v93.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3097 and hv['local_links_checked']==634,'H93 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H93 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':4,'source_operations_preflight_checked':6,'substantive_source_records_read':3,'manual_locators':9,'selected_PDF_source_page_pairs':len({(x['source_id'],p) for x in aa['manual_rows'] for p in x['pdf_pages']}),'queries':5,'new_access_denials':0,'technical_failed_request_attempts':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':72,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':8,'handover_links_rechecked':634,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','Selected original determination and attributed applicantreport/summaries plus2025RBAaccount, not historical-law/currentstatus/fullcompliance audit.','Conditional commencement, reported start/activity and actual implementation/outcomes distinct; no condition breach or causal benefit inferred.','Failed2026issuespage stopped once without snippet reconstruction; historicalJune2030target not current verified deadline.','Reference-only, no bytes/hash/archive/download/extraction/visual review. Mode2assistant acceptance, not user/independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
