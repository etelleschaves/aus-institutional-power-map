from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'tsa-original-guidelines-contribution-approval-boundaries.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4024,'4024 protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_tsa_guidelines_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v159.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==4021 and hv['local_links_checked']==1163,'H159 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H159 link '+x)
 s=read(D/'sources.json');ss=s['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==3 and [x['id'] for x in ss]==['TSA-hub','ACCC-determination-copy','ACCC-register-denied'],'Three targets identified')
 need([x['readable_primary_content'] for x in ss]==[True,True,False] and all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Two reference-only originals,one unread target')
 pp=s['publisher_provenance'];need(pp['link_id']==19 and pp['publisher_identity_preflight_before_click'] and pp['exact_resolved_URL_postcheck_passed'] and pp['copy_access_preceded_separate_register_denial'] and pp['copy_not_a_denial_recovery_route'] and not pp['government_hosted_byte_identity_or_current_status_corroborated'],'Honest operator-copy provenance')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==13 and aa['visual_review']==[],'13 text/access locators,not visual review')
 for x in aa['manual_rows']:need(x['source_id'] in {z['id'] for z in ss} and x['locator'] and not x['source_hash_bound'],'Reference-only locator')
 f=read(D/'findings.json');ids=['AD'+str(i) for i in range(1,9)];need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Eight qualified findings')
 for k in ['agenda_ref','predecessor_findings_ref']:verify(f[k])
 need(all(v is False for v in f['stage_boundaries'].values()),'No current-status,individualconduct/payment,outcome or canonical upgrade')
 t=f['determination_fields'];need(t['authorisation']=='AA1000655' and t['predecessor']=='AA1000409' and t['application_date']=='2023-12-04' and t['decision_date']=='2024-09-02' and t['conditional_no_review_start']=='2024-09-24' and t['stated_expiry']=='2027-09-02','Identity and distinct conditional dates')
 need(not t['unconditional_start_or_current_status_verified'] and t['guideline_version_basis']=='as at application date' and not t['December2024_version_equivalence_verified'] and t['overall_CCA_provisions']==['Division1PartIV','s45','s47'] and not t['per_row_law_mapping_visually_verified'],'Scope/version lock,not blanket or visually verified rowmapping')
 need(t['annual_rolling_reporting_years']==5 and t['metric_count']==7 and t['categories']==['passenger and truck tyres','off-the-road tyres','total'] and t['volume_rounding']=='tonnes to nearest1000' and t['alternatives_require_prior_written_ACCC_agreement'] and not t['actual_agreement_function_authorisation_or_compliance_verified'],'Reporting condition not compliance')
 mm=f['reporting_metrics'];need([x['id'] for x in mm]==list('abcdefg') and [x['unit'] for x in mm]==['volume','volume','percentage','volume','percentage','volume','percentage'] and mm[2]['denominator']==mm[4]['denominator']=='national EOLT generated' and mm[6]['denominator']=='EOLT collected by accredited participants','Separate metric universes preserved')
 need(t['minimum_AUD_per_EPU_as_Table2_text']==0.25 and t['basis_as_Table2_text']=='imported into Australia' and not t['H159_sold_basis_membership_alternative_reconciled'] and t['historical_initial_year_as_stated']==2013 and not t['exact_original_2013_date_verified'] and t['government_period_as_2024_account']==['2021-03','2026-03'] and not t['original_government_grant_renewal_current_status_verified'],'Fee/version/history qualifications')
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Eight honest assistant dispositions,11holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSWgates')
 pr=read(D/'process.json')
 for k,v in pr.items():
  if k!='reconnection_reconciliation':need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_portal_or_workpapers_accessed','external_action','canonical_application'] else True),'Process '+k)
 rec=pr['reconnection_reconciliation'];need(rec=={'inspected_before_new_writes':True,'target_directory_existed':False,'builder_script_existed':False,'handover160_outputs_existed':False,'preflight_ledger_persisted':True,'pending_source_operations':0,'interrupted_write_replayed_only_after_absence_verified':True},'Actual reconnection reconciliation')
 sl=read(D/'search-log.json');need(sl['queries']==[] and sl['query_calls']==0 and sl['unique_network_tool_calls']==5 and sl['guarded_source_operations']==9 and sl['source_open_or_click_operations']==6 and sl['source_find_operations']==3 and sl['unique_original_targets']==3 and sl['readable_primary_publications']==sl['selected_substantive_text_publications']==2 and sl['unread_failed_targets']==1,'Source operation accounting')
 need(sl['new_access_denials']==1 and all(sl[k]==0 for k in ['new_technical_failures','failed_requests_repeated','inherited_stopped_targets_requested','visual_pages_requested','visual_pages_inspected','source_bytes_saved']) and sl['new_unavailable_visual_requests']==[],'One denial,no retry/recovery/visual')
 for k in ['excluded_RSL_artifact_accessed','private_portal_or_workpapers_accessed','external_action','pending_current_task_actions']:need(sl[k] is False,'No prohibited action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==118 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Inherited stop preflight inventory')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=pf['source_operations'];need(len(ops)==9 and {x['url'] for x in ops}==urls,'Nine operations accounted for')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==118 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard/outcome each operation')
 need(ops[1]['resolved_URL_postcheck_passed'] and ops[1]['at_utc']<ops[5]['at_utc'] and all(x['current_task_failed_targets_checked']==1 and x['url']==ss[1]['url'] for x in ops[6:]),'Copy before denial,subsequent successful source not denied target')
 fail=sl['failed_source_requests'];need(len(fail)==1 and fail[0]['url']==ss[2]['url'] and fail[0]['failure_type']=='tool_reported_403_forbidden' and not fail[0]['origin_HTTP_response_authenticated'] and not fail[0]['body_read'] and fail[0]['retry_count']==0,'Tool403 without origin/body/retry claims')
 need(n['do_not_blindly_retry']==on['do_not_blindly_retry']+[ss[2]['url']] and len(n['do_not_blindly_retry'])==119 and n['new_stopped_sources']==[ss[2]['url']] and n['new_stop_details']==fail,'Exact new register stop saved')
 for k in ['stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction '+k)
 need(len(n['stopped_url_aliases'])==4 and len(n['unavailable_visual_requests'])==6 and n['new_stopped_aliases']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'No restriction loss')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Bounded completion,held chains retained')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-04','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1163,'local_links_checked':len(links),'source_identities':3,'readable_primary_publications':2,'unread_failed_targets':1,'source_operations_preflight_checked':9,'queries':0,'query_calls':0,'unique_network_tool_calls':5,'new_access_denials':1,'new_technical_failures':0,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'total_stopped_primary_targets':119,'equivalent_aliases':4,'total_unavailable_visual_records':6,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':13,'accepted_bounded_findings':8,'operator_hosted_original_ACCC_decision_read':True,'government_hosted_byte_match_verified':False,'application_version_lock_preserved':True,'unconditional_commencement_current_status_verified':False,'actual_conduct_contributions_compliance_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'reconnection_partial_write_absence_checked':True,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction,not whole workspace/live database or independent legal/financial/outcome assurance.','Original regulator-authored decision read through operator copy before separate register403;no government byte match/current register status,source archive or visual/table audit.','Specified conduct/application-version lock,reporting conditions and conditional commencement do not prove actual conduct,individual contributions,compliance,current validity or realised outcomes.','Historical2013year/governmentMarch2021-March2026narrative not original grants/renewal,exactdates,identifier resolution or current expiry/invalidity.','Eight assistantmode2dispositions;all holds/gates/inherited restrictions preserved,one new exact registerstop. Reconnect inspection found no partial packet/builder/handover160;persisted ledger recovered without new requests.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
