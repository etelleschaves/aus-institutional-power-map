from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'ntcrs-published-audit-search-assurance-boundaries.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4080,'4080 protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_ntcrs_audit_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v163.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==4077 and hv['local_links_checked']==1195 and hv['total_stopped_primary_targets']==121,'Frozen H163 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H163 link '+x)
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==3 and [x['id'] for x in ss]==['Rules-inventory','Rules-C02-metadata','Rules-C02-text'],'Three authoritative Rules resources')
 need(all(x['readable_primary_content'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss) and [x['substantive_content_read'] for x in ss]==[False,False,True],'Two metadata/one compiledtext,reference-only')
 pp=read(D/'sources.json')['publisher_provenance'];need([x['link_id'] for x in pp]==[7,59] and pp[0]['linked_source_id']==pp[1]['publisher_source_id'] and pp[1]['linked_source_id']=='Rules-C02-text','Linked historical version/body provenance')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==9 and aa['visual_review']==[],'Nine textlocators,not visual audit')
 for x in aa['manual_rows']:need(x['source_id'] in {z['id'] for z in ss} and x['locator'] and not x['source_hash_bound'],'Reference-only locator')
 f=read(D/'findings.json');ids=['CL'+str(i) for i in range(1,9)];need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Eight qualified findings')
 for k in ['agenda_ref','predecessor_findings_ref']:verify(f[k])
 need(all(v is False for v in f['stage_boundaries'].values()),'No actualeligibility/compliance/opinion/outcomes/canonicalupgrade')
 t=f['legal_fields'];need(t['compilation_id']=='F2022C00986' and t['compilation_number']==2 and t['version_interval']==['2022-09-15','2026-06-30'] and t['compilation_date']=='2022-09-15' and t['registration_date']=='2022-10-07' and t['report_period']==['2023-07-01','2024-06-30'] and not t['latest2026_version_backprojected'],'Correct applicable historical version/date separation')
 need(t['version_interval'][0]<=t['report_period'][0]<=t['report_period'][1]<=t['version_interval'][1],'Whole2023-24withinversioninterval')
 need(t['credit_rule']=='15(1)-(2)' and t['credit_cap_percent']==25 and t['credit_cap_denominator']=='subsequent financial year recycling target' and t['actual_prior_excess_required'] and not t['actual_ANZRP_credit_eligibility_verified'],'Conditionalprioractualexcess andlater-targetcap')
 need(t['shortfall_rule']=='15(3)' and t['shortfall_added_to_next_year'] and t['shortfall_deems_outcomes_not_achieved'] and t['material_rule']=='16' and t['material_target_percent']==90 and t['scheme_percentage2023_24']==74 and not t['actual_individual_target_recomputed'],'Conditionalshortfall/differenttargetdenominators')
 need(t['annual_report_due']=='30October in nextfinancialyear' and t['audit_report_accompanies_annual'] and not t['actual_report_delivery_or_audit_opinion_verified'] and not t['parent_Act_reasonable_steps_or_exception_verified'] and not t['actual_ANZRP_compliance_verified'],'Reporting not delivery;broaderAct/actualcompliance gaps')
 ex=f['illustration'];verify(ex['source_ref']);old=read(P/'findings.json')['report_fields'];need(ex['reported_target_tonnes']==old['reported_target_tonnes']==22815 and ex['reported_prior_credit_tonnes']==old['reported_prior_credit_tonnes']==3241 and ex['reported_current_recycled_tonnes']==old['reported_recycled_tonnes']==19574,'Frozen reported inputs,not freshverifiedrecords')
 need(abs(ex['derived_credit_share_percent']-ex['reported_prior_credit_tonnes']/ex['reported_target_tonnes']*100)<1e-12 and ex['derived_cap_tonnes']==t['credit_cap_percent']/100*ex['reported_target_tonnes']==5703.75 and ex['scope'],'Illustrative cap/ratio arithmetic,not eligibility finding')
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded assistant dispositions,11holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSWgates')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_portal_or_workpapers_accessed','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(sl['queries']==[] and sl['query_calls']==0 and sl['unique_network_tool_calls']==5 and sl['guarded_source_operations']==7 and sl['source_open_or_click_operations']==5 and sl['source_find_operations']==2 and sl['unique_original_targets']==sl['readable_primary_publications']==3 and sl['selected_substantive_text_publications']==1 and sl['metadata_only_publications']==2,'Sevenoperations/threeauthoritativeresources,no queries')
 need(sl['failed_source_requests']==sl['new_unavailable_visual_requests']==[] and all(sl[k]==0 for k in ['new_access_denials','new_technical_failures','failed_requests_repeated','inherited_stopped_targets_requested','visual_pages_requested','visual_pages_inspected','source_bytes_saved']),'No failure/retry/visual/archive')
 for k in ['excluded_RSL_artifact_accessed','private_portal_or_workpapers_accessed','external_action','pending_current_task_actions']:need(sl[k] is False,'No prohibited action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Inherited transfer uncertainty')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==121 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Inherited121stoppreflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=pf['source_operations'];need(len(ops)==7 and {x['url'] for x in ops}==urls,'Seven sourceoperations accountedfor')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==121 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard/outcome each originaloperation')
 need(all(x['preflight_type']=='publisher_identity_before_click_exact_resolved_URL_checked_after' and x['resolved_URL_postcheck_passed'] for x in ops[1:3]),'Two publisheridentity/resolvedURLpostchecks')
 for k in ['do_not_blindly_retry','stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction '+k)
 need(len(n['do_not_blindly_retry'])==121 and len(n['stopped_url_aliases'])==4 and len(n['unavailable_visual_requests'])==6 and n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'No added/removedstoporvisualrestriction')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Boundedcompletion,applicationgaps/holdsretained')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-filepacket')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozenoutputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-04','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1195,'local_links_checked':len(links),'source_identities':3,'readable_primary_publications':3,'selected_original_text_resources':1,'metadata_resources':2,'source_operations_preflight_checked':7,'publisher_identity_resolved_URL_postchecks':2,'queries':0,'query_calls':0,'unique_network_tool_calls':5,'new_access_denials':0,'new_technical_failures':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'total_stopped_primary_targets':121,'equivalent_aliases':4,'total_unavailable_visual_records':6,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':9,'accepted_bounded_findings':8,'applicable_2023_24_original_Rules_verified':True,'prior_excess_cap_percent':25,'material_recovery_target_percent':90,'scheme_recycling_percentage2023_24':74,'illustrative_arithmetic_checked':True,'actual_ANZRP_credit_or_compliance_verified':False,'parent_Act_reasonable_steps_or_exception_verified':False,'actual_signed_audit_opinion_or_delivery_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'pending_current_task_actions':False,'limits':['Scopedfiles/links/safepredecessorreproduction,notwholeworkspace/liveDBorindependentlegal/financial/outcomeassurance.','ApplicableC02Rulescover2023-24;selectedoriginaltext,2metadataresources,nofullparentAct/externalmodificationhistory,sourcearchive/visual/privateaccess.','25percentlater-targetcreditcap,90percentmaterialtargetand74percentschemecalculationdistinct;reportedarithmeticnotactualcrediteligibility/targetaudit/compliance.','Conditionalshortfallandreport/auditrequirementsnotactualoutcomes,penalty/cancellation,delivery or signedopinion.ParentActreasonable-steps/exception/applicationandauditgapsretained.','Eightassistantmode2findings,notindividualuser/independentreview;all121stops,11holds,7gatesandinheritedgapsunchanged.Nofailedrequest/recoveryornewstop.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
