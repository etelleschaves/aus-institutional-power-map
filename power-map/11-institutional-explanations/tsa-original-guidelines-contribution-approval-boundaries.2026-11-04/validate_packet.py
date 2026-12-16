from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'greenpower-final-notice-search-and-tyre-stewardship.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4010,'4010 scoped protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_TSA_declarations_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v158.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==4007 and hv['local_links_checked']==1155,'H158 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H158 link '+x)
 s=read(D/'sources.json');ss=s['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==3 and [x['id'] for x in ss]==['TSA-hub','TSA-accreditation','TSA-guidelines'],'Three original operator source identities')
 need(all(x['readable_primary_content'] and x['substantive_content_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] and not x['original_government_accreditation_instrument'] for x in ss),'Reference-only selected operator texts')
 need(ss[2]['date_as_stated']=='2024-12-01' and s['publisher_provenance']['link_id']==18 and s['publisher_provenance']['publisher_identity_preflight_before_click'] and s['publisher_provenance']['exact_resolved_URL_postcheck_passed'],'Original publisher link provenance/date')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==13 and aa['visual_review']==[],'13 selected text locators,no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in {z['id'] for z in ss} and x['locator'] and not x['source_hash_bound'],'Reference-only locator')
 f=read(D/'findings.json');ids=['TG'+str(i) for i in range(1,9)];need(f['research_only'] and f['original_agenda_sections']==['64'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Eight qualified findings')
 for k in ['agenda_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No government grant,contract,actual exercise,payment,outcome or canonical upgrade')
 t=f['document_fields'];need(t=={'version':'Amendment2.0','document_date':'2024-12-01','approval_date_as_stated':'2024-12-01','approving_actor_as_stated':'TSA','PartC_minimum_contribution_AUD_per_EPU':0.25,'PartC_equivalent_membership_fee_alternative':True,'PartC_basis_as_stated':'EPU sold into Australia by described first-supplier participant','binding_individual_rate_verified':False,'earlier_webpage_rate_raw':'$0.25c per equivalent passenger unit (EPU)','earlier_webpage_notation_or_OTR_cap_reconciled':False,'new_EPU_assumption_kg':9.5,'end_of_life_EPU_assumption_kg':8,'Appendix1_tables_reviewed':False,'guidelines_first_authorised_as_stated':'2013-05-03','hub_initial_authorisation_year_as_stated':2014,'guidelines_operation_date_as_stated':'2014-01-20','operator_reauthorisation_dates_as_stated':['2024-09-02','2027-09-02'],'original_ACCC_dates_verified':False},'Dated contribution/unit fields and unresolved chronology')
 oldf=read(P/'findings.json')['tyre_scheme_fields'];need(t['earlier_webpage_rate_raw']==oldf['levy_rate_raw'] and oldf['normalised_binding_levy_rate_AUD'] is None,'Frozen earlier ambiguous account retained')
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold boundary '+k)
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'All11holds,honest attribution')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded assistant decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSW gates')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_portal_or_workpapers_accessed','external_action','canonical_application'] else True),'Process boundary '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['query_calls']==2 and sl['unique_network_tool_calls']==7 and sl['guarded_source_operations']==12 and sl['source_open_or_click_operations']==9 and sl['source_find_operations']==3,'Finite source operations/search counts')
 need(sl['unique_original_targets']==sl['readable_primary_publications']==sl['selected_substantive_text_publications']==3 and sl['metadata_only_publications']==0,'Three substantive selected originals')
 need(sl['successful_source_reads_repeated_for_inspection']==sl['uninspected_precompaction_outputs']==2,'Honest output/inspection scope')
 need(sl['failed_source_requests']==sl['new_unavailable_visual_requests']==[] and all(sl[k]==0 for k in ['new_access_denials','new_technical_failures','failed_requests_repeated','inherited_stopped_targets_requested','visual_pages_requested','visual_pages_inspected','source_bytes_saved']),'No new source failure/retry/visual request')
 for k in ['excluded_RSL_artifact_accessed','private_portal_or_workpapers_accessed','external_action','pending_current_task_actions']:need(sl[k] is False,'No prohibited action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==118 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Inherited preflight inventory')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=pf['source_operations'];need(len(ops)==12 and {x['url'] for x in ops}==urls,'12 operations accounted for')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==118 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard and outcome for each original operation')
 need(ops[4]['preflight_type']=='publisher_identity_before_click_exact_resolved_URL_checked_after' and ops[4]['resolved_URL_postcheck_passed'],'One identity preflight plus exact resolved postcheck')
 for k in ['do_not_blindly_retry','stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction '+k)
 need(len(n['do_not_blindly_retry'])==118 and len(n['stopped_url_aliases'])==4 and len(n['unavailable_visual_requests'])==6 and n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'No removed restriction or new stop')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Bounded completion,held chains preserved')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1155,'local_links_checked':len(links),'source_identities':3,'readable_primary_publications':3,'selected_substantive_text_publications':3,'metadata_only_publications':0,'source_operations_preflight_checked':12,'publisher_identity_preflights_with_resolved_postcheck':1,'exact_URL_preflights':11,'queries':5,'query_calls':2,'unique_network_tool_calls':7,'new_access_denials':0,'new_technical_failures':0,'failed_requests_repeated':0,'successful_reads_repeated_for_inspection':2,'uninspected_precompaction_outputs':2,'new_stopped_primary_targets':0,'total_stopped_primary_targets':118,'equivalent_aliases':4,'new_unavailable_visual_records':0,'total_unavailable_visual_records':6,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':13,'accepted_bounded_findings':8,'original_TSA_operator_guidelines_read':True,'dated_PartC_minimum_AUD_per_EPU':0.25,'equivalent_membership_fee_alternative_preserved':True,'individual_binding_rate_verified':False,'original_government_accreditation_or_ACCC_instrument_verified':False,'actual_payments_participant_compliance_or_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction,not whole workspace/live database or independent legal,financial or outcome assurance.','Three operator-origin originals,selected reference-only text; no archive,hash-bound source capture,visual/table audit or confidential records. Two precompaction outputs not inspected; two separate guarded successful reads inspected afterward. No failed request repeated.','Dated PartC minimum25c/EPU or equivalentmembershipfee is not individual/current binding terms or actual contribution. Earlier webpage notation/OTRterms remain unresolved; no Appendix1 calculations.','Government arrangement accreditation,TSA approval/participant mechanisms and attributed ACCCauthorisation are distinct. Government/ACCC original instruments and chronology,individual exercise,service,contracts,payments and outcomes remain unverified.','Eight assistantmode2dispositions,not individual user/independent review. All inherited holds,gates,stops,visual limits,gaps and BEEC uncertainty retained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
