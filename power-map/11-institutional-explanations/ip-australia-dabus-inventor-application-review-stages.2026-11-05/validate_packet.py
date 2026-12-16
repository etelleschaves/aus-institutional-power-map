from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'archives-act-2020-access-exemptions-reconsideration.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return dict(path=str(p.relative_to(R)),sha256=sha(p))
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4416,'4416 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_archives_law_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v187.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4413 and hv['local_links_checked']==1387,'Frozen H187')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H187 link '+x)
 ids=['DB'+str(i) for i in range(1,8)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(dec['recorded_on']=='2026-11-05' and len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Seven assistant dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==3 and all(x['readable_primary_content'] and x['substantive_content_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Three readable primary publications/no archive')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};visual=read(D/'search-log.json')['new_unavailable_visual_requests'];need(len(aids)==10 and aa['visual_review']==[] and aa['unavailable_visual_requests']==visual and all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] and x['access_only']==(x['id']=='D10') for x in aa['manual_rows']),'Ten text/access locators/uninspected screenshot')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Seven qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrades');t=f['case_fields']
 need(t['patent_application']=='2019363177' and t['PCT_filing_date_as_recited']=='2019-09-17' and t['national_phase_date_as_recited']=='2020-09-09' and t['administrative_decision_citation_as_recited']=='[2021] APO 5' and t['administrative_actor_as_recited']=='Dr S D Barker, Deputy Commissioner of Patents' and t['lapse_as_recited'],'Court-recited application/lapse, not grant')
 need(t['primary_judgment_citation_as_recited']=='[2021] FCA 879' and t['primary_orders_date']=='2021-07-30' and t['Full_Court_citation']=='[2022] FCAFC 62' and t['Full_Court_case_number']=='VID 496 of 2021' and t['Full_Court_date']=='2022-04-13' and t['Full_Court_judges']==['Allsop CJ','Nicholas J','Yates J','Moshinsky J','Burley J'] and t['Full_Court_orders_verified'] and t['Full_Court_costs_order']=='no order as to costs','Direct FullCourt orders/time/bench')
 need(t['first_appeal_ground_sufficient'] and not t['second_appeal_ground_decided'] and t['human_inventor_question_undecided'] and not t['technical_autonomous_invention_independently_proven'],'First-ground/agreed-facts/possible human inventor limits')
 need(t['agreed_Act_compilation']==49 and t['agreed_Regulations_compilation']==72 and t['agreed_compilation_date']=='2021-08-26' and not t['historical_statutory_editions_independently_verified'],'Agreed versions not independently verified statute')
 need(t['HCA_special_leave_case']=='M26/2022' and t['HCA_special_leave_date']=='2022-11-11' and t['HCA_special_leave_outcome']=='application refused with costs' and t['HCA_transcript_reference']=='[2022] HCATrans 199' and t['HCA_Bulletin']=='[2022] HCAB 9' and t['HCA_Bulletin_date']=='2022-11-18' and t['manual_publication_date']=='2025-01-08','Specialleave disposition and later guidance dates')
 need(all(not t[k] for k in ['HCA_merits_judgment_or_full_transcript_inspected','signed_original_admin_decision_delegation_service_verified','current_register_status_or_later_grant_verified','actual_cost_payment_commercial_or_causal_outcomes_verified']),'No administrative/merits/register/payment/outcome upgrade')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','private_portal_opened','reporting_form_opened_or_submitted','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['query_calls']==2 and sl['unique_network_tool_calls']==7 and sl['source_operations_count']==9 and sl['unique_original_targets']==3 and sl['readable_primary_publications']==3 and sl['substantive_primary_documents']==3,'Network accounting')
 need(sl['failed_source_requests']==[] and sl['new_access_denials']==sl['new_technical_failures']==sl['requests_after_confirmed_failure']==0 and not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'No failure/retry/pending/private/external')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==139 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==9 and len({x['url'] for x in ops})==3 and {x['url'] for x in ops}==urls,'Nine text operations/three targets')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==139 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'] and x['resolved_url_postcheck_passed'],'Preflight/resolved outcome')
 need(ops[0]['url']==ops[1]['url']==ss[0]['url'] and ops[2]['url']==ops[3]['url']==ops[7]['url']==ss[1]['url'] and all(ops[i]['url']==ss[2]['url'] for i in [4,5,6,8]) and ops[3]['action']=='find' and ops[3]['pattern']=='Thaler' and [ops[i]['lineno'] for i in [1,5,6,7,8]]==[895,300,745,1275,800] and sl['additional_query_preflight']['passed'],'Scoped manual/judgment/Bulletin contexts and exact official URL discovery')
 qp=pf['query_preflight'];need(qp['queries_do_not_target_stopped_sources'] and qp['domains_checked']==on['do_not_access_domains'],'Query preflight')
 vo=sl['visual_operations'];need(len(vo)==len(visual)==1 and sl['visual_pages_requested']==1 and sl['visual_pages_inspected']==0 and vo[0]['url']==ss[1]['url'] and vo[0]['pageno']==visual[0]['zero_based_page']==35 and vo[0]['preflight_passed'] and vo[0]['resolved_url_postcheck_passed'] and not vo[0]['outcome_pending'] and vo[0]['failure_type']=='image_not_surfaced_in_tool_result' and not vo[0]['page_visually_inspected'] and vo[0]['retry_count']==0 and not vo[0]['origin_HTTP_response_authenticated'] and not visual[0]['visually_inspected'],'One uninspectable screenshot/no visual retry or origin denial inferred')
 need(not any(x['url']==vo[0]['url'] and x.get('zero_based_page')==35 for x in on['unavailable_visual_requests']),'Visual target not inherited stopped request')
 for k in ['do_not_blindly_retry','stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited '+k)
 need(len(n['do_not_blindly_retry'])==139 and n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==[] and n['new_unavailable_visual_requests']==visual and n['unavailable_visual_requests']==on['unavailable_visual_requests']+visual and len(n['unavailable_visual_requests'])==13,'Primary stops unchanged; twelve plus one visual limitation')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref') or k=='Redcliffe_prior_gap_ref':verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['selected_historical_Act_framework_verified'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'],'Bounded completion with procedural/actual gaps')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return dict(ok=not errors,errors=errors,recorded_on='2026-11-05',protected_files_checked=len(base),safe_predecessor_receipt_reproduced=prior==read(P/'verification.json'),handover_links_rechecked=1387,local_links_checked=8,accepted_bounded_findings=7,source_identities=3,source_operations_preflight_checked=9,new_access_denials=0,new_technical_failures=0,requests_after_confirmed_failure=0,new_stopped_primary_targets=0,total_stopped_primary_targets=139,equivalent_aliases=5,additional_source_restrictions=7,total_unavailable_visual_records=13,visual_pages_requested=1,visual_pages_inspected=0,manual_locators=10,selected_Full_Court_orders_and_HCA_Bulletin_disposition_verified=True,original_admin_instrument_or_current_patent_status_verified=False,retained_holds=dec['retained_holds'],unsatisfied_NSW_gates=7,canonical_catalogue_schema_queue_hold_changes=False,excluded_RSL_artifact_accessed=False,pending_current_task_actions=False,limits=['Scoped files/links and safe predecessor reproduction, not whole workspace/liveDB or independent legal review.','Selected official FullCourt judgment/Bulletin plus later regulator manual; historical statutory editions,original admin instrument,service,current register and costs payment not independently verified.','Agreed facts not technical proof; humaninventor question left undecided; specialleave refusal not meritsendorsement or patent grant; no commercial/causal outcome finding.','One screenshot returned no inspectable image,no retry; text table not visually verified. Seven assistant mode2 dispositions,not individual user/independent review;139stops,5aliases,7extras,13visual limitations,11holds and7NSWgates retained.'],packet_files=out)

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
