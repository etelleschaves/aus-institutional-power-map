from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'wine-australia-historical-act-regulations-version-gap.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return dict(path=str(p.relative_to(R)),sha256=sha(p))
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4388,'4388 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_wine_law_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v185.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4385 and hv['local_links_checked']==1371,'Frozen H185')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H185 link '+x)
 ids=['NP'+str(i) for i in range(1,7)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(dec['recorded_on']=='2026-11-05' and len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Six assistant delegated dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==6 and all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss) and [x['readable_primary_content'] for x in ss]==[True]*5+[False] and [x['substantive_content_read'] for x in ss]==[True,False,False,True,True,False],'Five readable publications/six targets/no archive')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==8 and aa['visual_review']==[] and all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] and x['access_only']==(x['source_id']=='denied-2June') for x in aa['manual_rows']),'Eight textual/access locators')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrades');t=f['case_fields']
 need(t['case_citation']=='[2020] HCA 19' and t['case_number']=='S262/2019' and t['judgment_date']=='2020-05-29' and t['record']=='AA1984/609' and t['court_orders_verified'] and t['court_order']=='declaration and mandamus to reconsider access','Court identity/orders distinct from unconditional publication')
 need(t['joint_reasons_scope']==['Kiefel CJ','Bell J','Gageler J','Keane J'] and t['prior_request_date_as_recited']=='2016-03-31' and t['prior_refusal_date_as_recited']=='2016-05-10','Selected joint reasoning/evidentiary chronology')
 need(t['announcement_date']=='2020-07-09' and t['reported_access_decision_actor']=='Director-General David Fricker' and t['reported_decision']=='release all items in full without exemption' and t['scheduled_publication_date']=='2020-07-14' and t['scheduled_clock_time']=='11:00' and not t['scheduled_timezone_verified'],'Attributed decision/scheduled date not actual timestamp')
 need(t['current_collection_reported_release_year']==2020 and t['issuer_reported_letters']==212 and t['issuer_reported_files']==6 and t['issuer_reported_pages']=='more than 1000','Attributed counts/current publication claim')
 need(all(not t[k] for k in ['signed_access_instrument_verified','actual_notification_dispatch_receipt_verified','exact_publication_timestamp_verified','complete_underlying_files_or_contents_reviewed','historical_Archives_Act_edition_independently_verified','broader_political_research_or_causal_outcomes_verified']),'Unverified decisions,service,contents,law and outcomes remain open')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','underlying_letters_or_RecordSearch_opened','reporting_form_opened_or_submitted','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and sl['query_calls']==1 and sl['unique_network_tool_calls']==4 and sl['source_operations_count']==7 and sl['unique_original_targets']==6 and sl['readable_primary_publications']==5 and sl['substantive_primary_documents']==3,'Network accounting')
 fail=sl['failed_source_requests'];need(len(fail)==1 and fail[0]['url']==ss[5]['url'] and fail[0]['failure_type']=='HTTP403_Forbidden' and fail[0]['origin_HTTP_response_authenticated'] and not fail[0]['body_read'] and fail[0]['retry_count']==0 and sl['new_access_denials']==1 and sl['new_technical_failures']==0 and sl['requests_after_confirmed_failure']==0,'One statement403/no recovery')
 need(not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'No pending/private/external')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==138 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'],'Inherited source preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==7 and len({x['url'] for x in ops})==6 and {x['url'] for x in ops}==urls,'Seven operations/six targets')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==138 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'] and x['resolved_url_postcheck_passed'],'Preflight/resolved outcome')
 need([ops[i]['link_id'] for i in [3,4,5]]==[2,31,32] and all(ops[i]['known_link_identity'] for i in [3,4,5]),'Public judgment/announcement link identities')
 need(ops[6]['url']==ss[4]['url'] and ops[6]['current_failures_checked']==1 and sum(x['url']==fail[0]['url'] for x in ops)==1,'Readable9July continuation not denied2June recovery')
 qp=pf['query_preflight'];need(qp['queries_do_not_target_stopped_sources'] and qp['domains_checked']==on['do_not_access_domains'],'Query preflight')
 need(sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No visual requests')
 for k in ['stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(n['new_stopped_sources']==[fail[0]['url']] and n['new_stop_details']==fail and n['do_not_blindly_retry']==on['do_not_blindly_retry']+n['new_stopped_sources'] and len(n['do_not_blindly_retry'])==139,'138 plus one statement stop')
 need(n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[] and len(n['unavailable_visual_requests'])==12,'No alias/extra/domain/visual changes')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref') or k=='Redcliffe_prior_gap_ref':verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'],'Completion with gaps')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return dict(ok=not errors,errors=errors,recorded_on='2026-11-05',protected_files_checked=len(base),safe_predecessor_receipt_reproduced=prior==read(P/'verification.json'),handover_links_rechecked=1371,local_links_checked=8,accepted_bounded_findings=6,source_identities=6,source_operations_preflight_checked=7,new_access_denials=1,new_technical_failures=0,requests_after_confirmed_failure=0,new_stopped_primary_targets=1,total_stopped_primary_targets=139,equivalent_aliases=5,additional_source_restrictions=7,total_unavailable_visual_records=12,visual_pages_requested=0,visual_pages_inspected=0,manual_locators=8,selected_court_orders_verified=True,signed_access_decision_or_exact_publication_event_verified=False,retained_holds=dec['retained_holds'],unsatisfied_NSW_gates=7,canonical_catalogue_schema_queue_hold_changes=False,excluded_RSL_artifact_accessed=False,pending_current_task_actions=False,limits=['Scoped files/links and safe predecessor reproduction, not whole workspace/liveDB or independent legal review.','Selected court orders and joint introduction, not full111pagejudgment/dissents or independently verified historical Archives Act. Mandamus not unconditional release.','NAA reported decision/schedule and retrospective release reporting; no signed access instrument,notification,exact publicationtime,individual file integrity or political/causal outcome verified.','Six assistant mode2 dispositions, not individual user/independent review;139stops,5aliases,7extras,12visual limitations,11holds and7NSWgates retained.'],packet_files=out)
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
