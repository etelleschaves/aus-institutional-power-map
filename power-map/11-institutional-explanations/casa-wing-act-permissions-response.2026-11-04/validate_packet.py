"""Scoped preservation and Wing phased permissions and response evidence checks."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'nrfc-historical-act-mandate-access-limits.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3296,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_naif_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(ss)==len(urls)==len(sids)==4 and sum(x['substantive_content_read'] for x in ss)==3 and not next(x for x in ss if x['id']=='ex40_unread')['substantive_content_read'],'Three readable official PDFs and one unread standalone exemption')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==8 and aa['visual_review']==[],'Eight PDF text locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and x['pdf_pages'] and all(isinstance(n,int) and n>0 for n in x['pdf_pages']) and not x['source_hash_bound'],'Locator limits')
 fs=read(D/'findings.json');ids=['WG'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['4','11','25'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No original instrument, cash or performance inference')
 t=fs['source_fields'];need(t['CASA_submission_publication_authorised']=='2019-02-27' and t['committee_report_month']=='2019-07' and t['Government_response_month']=='2019-11','Primary temporal scopes')
 need(t['earlier_certificate_holder_as_CASA_reports']=='Unmanned Systems Australia' and t['appended_instrument_number']=='CASA EX82/18' and t['later_instrument_number_as_reported']=='CASA EX40/19','Distinct actor and instrument roles')
 need(t['planning_approval_date_as_Government_reports']=='2019-03-08' and t['later_exemption_date_as_Government_reports']=='2019-04-05' and t['later_expiry_as_Government_reports']=='2020-01-31' and t['later_homes_scope_as_Government_reports']==100 and t['later_suburbs_as_Government_reports']==['Crace','Palmerston','Franklin'],'Attributed planning and aviation scopes')
 need(t['Government_response_dispositions']=={'1':'agrees_to_implement','2':'agrees_to_implement','3':'supports','4':'response_in_preparation'} and t['appended_2018_copy_partly_text_inspected'] and not any(t[k] for k in ['appended_2018_copy_visually_or_signature_verified','standalone_2019_exemption_read','original_planning_permit_read','full_historical_statutory_framework_verified']),'Response not implementation; copy/OCR and original-instrument limits')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','project_operator_and_certificate_holder_separated','phases_and_instrument_conditions_separated','planning_safety_noise_privacy_remits_separated','oversight_and_outcomes_separated','recommendations_response_and_implementation_separated','failed_2019_exemption_stopped'];negative=['full_historical_framework_or_current_permission_verified','actual_compliance_no_harm_or_implementation_verified','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');failed='https://www.casa.gov.au/sites/default/files/casa-instrument-40-2019-remotely-piloted-aircraft-operation-approved-areas-of-canberra.pdf';failures=sl['failed_source_requests'];need(len(sl['queries'])==8 and sl['query_calls']==4 and sl['unique_opened_primary_targets']==4 and sl['guarded_source_operations']==8 and sl['substantive_source_records_read']==3 and sl['standalone_2019_instruments_read']==0 and sl['appended_2018_copy_partly_text_inspected'],'Search and partial-copy scope')
 need(len(failures)==1 and failures[0]['url']==failed and failures[0]['failure_type']=='reader_unavailable' and failures[0]['attempts']==1 and not failures[0]['denial'] and not failures[0]['retried'],'One stopped unavailable standalone exemption')
 need(sl['technical_failed_request_attempts']==1,'One technical failed attempt')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+[failed] and len(nxt['do_not_blindly_retry'])==84 and nxt['new_stopped_sources']==failures,'Stop inheritance')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases and domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked_initially']==83 and pf['stops_after_failure']==84 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==failures,'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==8 and {x['url'] for x in ops}==urls,'Source operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==(83 if i<7 else 84) and not(i>6 and x['url']==failed),'Guarded request')
 hv=read(R/'power-map/handover-overnight-v107.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3293 and hv['local_links_checked']==746,'H107 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H107 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':4,'source_operations_preflight_checked':8,'substantive_official_records_read':3,'standalone_2019_instruments_read':0,'appended_2018_copy_partly_text_inspected':True,'manual_locators':8,'queries':8,'new_access_denials':0,'technical_failed_request_attempts':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':84,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':9,'handover_links_rechecked':746,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','Three official inquiry PDFs readable; standalone2019 exemption unavailable once and stopped without alternate recovery.','2018 embedded copy only partly text-read with poor OCR; no visual/signature/identifier verification or transfer of its terms to2019.','Project/operator/certificate roles and phases remain distinct; planning is not aviation permission, oversight is not blanket compliance or no-harm proof.','Committee recommendation and Government agreement/support/preparation do not prove completed follow-through. Historical statutory editions, actual delegation, original permit and current status remain unverified.','No source bytes/archive, visual review, private files or external action. Mode2 assistant acceptance, not individual user/independent review or canonical application.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
