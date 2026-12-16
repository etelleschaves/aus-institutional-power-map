from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys,math
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'patents-act49-authority-regulations72-version-gap.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return dict(path=str(p.relative_to(R)),sha256=sha(p))
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4444,'4444 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_patents_law_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v189.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4441 and hv['local_links_checked']==1403,'Frozen H189')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H189 link '+x)
 ids=['RT'+str(i) for i in range(1,8)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(dec['recorded_on']=='2026-11-05' and len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Seven assistant dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==6 and [x['readable_primary_content'] for x in ss]==[True,True,False,True,True,True] and [x['substantive_content_read'] for x in ss]==[True,True,False,False,False,True] and all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Five readable views/one index stop/no archive')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==10 and aa['visual_review']==[] and all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] and x['access_only']==(x['source_id']=='unavailable-library-index') for x in aa['manual_rows']),'Ten text/access locators')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Seven qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrades');t=f['case_fields']
 need(t['instrument_title']=='Remuneration Tribunal (Members of Parliament) Determination 2024' and t['instrument_ID']=='F2024L00799' and t['ES_reported_general_decision_date']=='2024-06-11' and t['ES_reported_adjustment_percent']==3.5 and t['ES_reported_other_inquiry_date']=='2024-06-21','Instrument identity/attributed decision stages')
 need(t['registered_date']=='2024-06-28' and t['Register_metadata_effective_window']==['2024-06-28','2024-08-24'] and t['operative_commencement_clause']=='1.2' and t['operative_commencement']=='2024-07-01' and not t['metadata_effective_vs_commencement_reconciled'],'Registration/metadata/commencement separated')
 need(t['base_salary_annual_AUD']==233660 and t['Speaker_additional_percent_example']==75 and t['Speaker_additional_AUD_example']==175250 and t['officeholder_rounding_up_AUD']==10 and math.ceil(t['base_salary_annual_AUD']*.75/10)*10==t['Speaker_additional_AUD_example'],'Base/officeholder example arithmetic')
 need(not t['Ministerial_salary_determined_by_this_Tribunal'] and t['superannuation_definition_exclusion_percent']==20 and t['superannuation_definition_exclusion_not_actual_contribution'] and t['electorate_allowance_annual_AUD']==39700 and t['conditional_House_area_additions_AUD']==[7500,17400],'Component/Ministerial/allowance boundaries')
 need(t['House_tabling_date_as_recorded']=='2024-07-01' and t['Senate_tabling_date_as_recorded']=='2024-07-02' and t['Register_disallowance_exemption_ref']=='PBR Act 2017 s47(7)' and t['displayed_registered_body_heading_year']==2019 and t['registered_body_title_year']==2024 and not t['heading_anomaly_cause_verified'],'Metadata disposition/source-heading limits')
 need(all(not t[k] for k in ['original_review_statement_or_minutes_independently_read','parent_statutory_framework_independently_verified','complete_prior_determination_or_current_law_verified','individual_payroll_claims_or_actual_payment_verified','political_or_causal_outcomes_verified']),'No process/current-law/payroll/outcome upgrade')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','private_portal_opened','reporting_form_opened_or_submitted','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['query_calls']==2 and sl['unique_network_tool_calls']==6 and sl['source_operations_count']==6 and sl['unique_original_targets']==6 and sl['readable_primary_publications']==3 and sl['readable_source_views']==5 and sl['substantive_primary_documents']==2,'Network accounting/publication grouping')
 fail=sl['failed_source_requests'];need(len(fail)==1 and fail[0]['url']==ss[2]['url'] and fail[0]['failure_type']=='tool_inaccessible_no_status' and not fail[0]['origin_HTTP_response_authenticated'] and not fail[0]['body_read'] and fail[0]['retry_count']==0 and sl['new_access_denials']==0 and sl['new_technical_failures']==1 and sl['requests_after_confirmed_failure']==0 and sl['cached_failure_reconciliation'],'One reconciled index failure/no recovery')
 need(not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'No pending/private/external')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==140 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==6 and len({x['url'] for x in ops})==6 and [x['url'] for x in ops]==[x['url'] for x in ss],'Six source operations/targets')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==140 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'] and x['resolved_url_postcheck_passed'],'Preflight/resolved outcome')
 need(ops[5]['link_id']==20 and ops[5]['known_link_identity'] and ops[5]['resolved_url_postcheck_required'] and all(ops[i]['current_failures_checked']==1 for i in [4,5]) and sum(x['url']==fail[0]['url'] for x in ops)==1 and sl['additional_query_preflight']['passed'],'Original Register Text link/no failed-index repeat')
 qp=pf['query_preflight'];need(qp['queries_do_not_target_stopped_sources'] and qp['domains_checked']==on['do_not_access_domains'],'Query preflight')
 need(sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No visual request/retry')
 for k in ['stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(n['new_stopped_sources']==[fail[0]['url']] and n['new_stop_details']==fail and n['do_not_blindly_retry']==on['do_not_blindly_retry']+n['new_stopped_sources'] and len(n['do_not_blindly_retry'])==141,'140 plus one historical index stop')
 need(n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[] and len(n['unavailable_visual_requests'])==13,'No alias/extra/domain/visual changes')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref') or k=='Redcliffe_prior_gap_ref':verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['selected_historical_Act_framework_verified'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'],'Bounded completion with parent-law/actual payment gaps')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return dict(ok=not errors,errors=errors,recorded_on='2026-11-05',protected_files_checked=len(base),safe_predecessor_receipt_reproduced=prior==read(P/'verification.json'),handover_links_rechecked=1403,local_links_checked=8,accepted_bounded_findings=7,source_identities=6,source_operations_preflight_checked=6,new_access_denials=0,new_technical_failures=1,requests_after_confirmed_failure=0,new_stopped_primary_targets=1,total_stopped_primary_targets=141,equivalent_aliases=5,additional_source_restrictions=7,total_unavailable_visual_records=13,visual_pages_requested=0,visual_pages_inspected=0,manual_locators=10,selected_registered_determination_rate_commencement_verified=True,parent_statutory_framework_or_actual_payment_verified=False,retained_holds=dec['retained_holds'],unsatisfied_NSW_gates=7,canonical_catalogue_schema_queue_hold_changes=False,excluded_RSL_artifact_accessed=False,pending_current_task_actions=False,limits=['Scoped files/links and safe predecessor reproduction,not whole workspace/liveDB or independent legal review.','Selected issuerES/determination and Registeroriginalbody/metadata;originalreviewminutes,parentlaw,prior/currenteditions and personalpayroll unverified.','Registration/metadataEffective/operativecommencement/tableddates distinct;2019displayheading/2024body/numbering anomalies retained. No completebyte/visualaudit,Ministerialtotalpay,claim/payment or causal outcome.','Seven assistant mode2 dispositions,not individual user/independent review;141stops,5aliases,7extras,13visual limitations,11holds and7NSWgates retained.'],packet_files=out)
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
