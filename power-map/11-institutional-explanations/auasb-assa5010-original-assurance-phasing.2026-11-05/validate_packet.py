from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'cdc-issuer-note-holding-entity-accounting-basis.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4262,'4262 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_cdc_note_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v176.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4259 and hv['local_links_checked']==1299,'Frozen H176')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H176 link '+x)
 ids=['AS'+str(i) for i in range(1,7)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Six bounded dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==2 and all(x['readable_primary_content'] and x['substantive_content_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Two readable reference-only issuer formats')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==7 and aa['visual_review']==[] and all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] for x in aa['manual_rows']),'Seven text locators/no visual')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrade');t=f['case_fields'];need(t['standard']=='ASSA5010' and t['edition']=='January2025original' and t['authority_statement_date']=='2025-01-28' and t['operative_FY_start_window']==['2025-01-01','2030-06-30'],'Original edition/date scope')
 need(t['first_year_windows']=={'Group1':['2025-01-01','2026-06-30'],'Group2':['2026-07-01','2027-06-30'],'Group3':['2027-07-01','2028-06-30']} and t['review_term']=='limited_assurance' and t['audit_term']=='reasonable_assurance' and t['year1']=='selected_disclosures_review' and t['years2_3']=='all_disclosures_review' and t['year4_on']=='all_disclosures_audit','Group windows/term and scope mapping')
 need(all(t[k] is True for k in ['comparative_qualifications_retained','additional_assurance_permitted','Group1_Jan_June_repeat_retained']) and all(t[k] is False for k in ['registration_verified','current_amended_requirements_verified','actual_entity_assurance_or_outcomes_verified']),'Conditions and verification limits')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and sl['query_calls']==2 and sl['unique_network_tool_calls']==3 and sl['source_operations_count']==sl['unique_original_targets']==sl['readable_primary_publications']==2,'Network/source accounting')
 need(sl['failed_source_requests']==[] and sl['new_access_denials']==sl['new_technical_failures']==sl['requests_after_confirmed_failure']==0 and sl['registration_search_outcome'] and not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'Empty search not source failure; action limits')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==135 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==2 and {x['url'] for x in ops}==urls,'Two source operations')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==135 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and x['resolved_url_postcheck_passed'] and not x['outcome_pending'] and x['outcome'],'Preflight/outcome')
 qp=pf['query_preflight'];need(qp['queries_do_not_target_stopped_sources'] and qp['domains_checked']==on['do_not_access_domains'] and pf['later_query_preflight']['stops_checked']==135,'Query preflight')
 need(sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No current visual requests')
 for k in ['do_not_blindly_retry','stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[] and len(n['do_not_blindly_retry'])==135 and len(n['unavailable_visual_requests'])==12,'No restriction changes')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref') or k=='Redcliffe_prior_gap_ref':verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'],'Bounded completion')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-05','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1299,'local_links_checked':8,'accepted_bounded_findings':6,'source_identities':2,'source_operations_preflight_checked':2,'new_access_denials':0,'new_technical_failures':0,'requests_after_confirmed_failure':0,'new_stopped_primary_targets':0,'total_stopped_primary_targets':135,'equivalent_aliases':5,'additional_source_restrictions':7,'total_unavailable_visual_records':12,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':7,'original_assurance_phasing_observed':True,'registration_current_compliance_or_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction,notwholeworkspace/liveDB or independent historical legal/assurance-quality review.','Original January2025issuerstandard,notDecembercompilation/currentlaw oractualentityaudit;Registerqueryemptydoesnotprovenonregistration. Twoformatsnotindependentcorroboration.','Group/reporting-yearwindows,selectedscope,comparativesandadditionalassurancequalificationsretained.Noappendixdiagramvisualclaim,bytearchive,privateaccessoroutreach.','Sixassistantmode2decisions,notindividualuser/independentreview;135stops,5aliases,7extras,12visual limitations,11holds and7NSWgates retained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
