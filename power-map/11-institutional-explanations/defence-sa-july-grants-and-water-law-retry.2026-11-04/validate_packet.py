from pathlib import Path
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'igwc-historical-trade-price-law-access-limits.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(v,m):
  if not v:errors.append(m)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift: '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3940,'3940 scoped protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_igwc_access_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe H153 packet receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v153.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3937 and hv['local_links_checked']==1114,'Frozen H153 receipt')
 for x in hv['output_files']:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H153 link '+x)
 ss=read(D/'sources.json')['sources'];need(len(ss)==len({x['id'] for x in ss})==len({x['url'] for x in ss})==7,'Seven source identities')
 old=read(P/'sources.json')['sources'];failed=ss[:5];new=ss[5:]
 for x,y in zip(failed,old):
  need(x['url']==y['url'] and x['prior_status']==y['read_scope'] and y['failed_request']['observed_origin_HTTP_status'] is None,'Prior technical failure match')
  need(x['attempts_this_task']==1 and x['total_recorded_attempts_across_H153_and_this_task']==2 and x['observed_origin_HTTP_status'] is None and not x['substantive_content_read'] and not x['readable_primary_content'],'Single exact authorised retry failed; no origin denial or legal body')
 need(sum(x['read_scope']=='tool_timeout' for x in failed)==3 and sum(x['read_scope']=='tool_not_accessible' for x in failed)==2,'Exact repeat failure categories')
 need([x['id'] for x in new]==['DS-July2025','DIDG-current'] and all(x['readable_primary_content'] and x['substantive_content_read'] for x in new),'Two original public HTML observations')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==13 and aa['visual_review']==[],'Five failure and eight selected HTML locators')
 for a in aa['manual_rows']:need(a['source_id'] in {x['id'] for x in ss} and a['locator'] and not a['source_hash_bound'],'Reference anchor integrity')
 f=read(D/'findings.json');ids=['WR1']+['DG'+str(i) for i in range(1,6)];need(f['research_only'] and [x['id'] for x in f['rows']]==ids,'Six scoped dispositions')
 verify(f['agenda_ref']);need(all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'All findings qualified and anchored')
 need(all(v is False for v in f['stage_boundaries'].values()),'No historical law, agreement, payment, implementation or canonical upgrade')
 recipients=f['announced_recipients'];vals=[999457,837456,75332,35501];need([x['amount_AUD'] for x in recipients]==vals and all(not x['legal_identity_verified'] for x in recipients),'Published amounts, no canonical identity')
 need([x['name_as_published'] for x in recipients]==['Fleet Space Technologies','Aerobond Defence','Silentium Defence','School of Information Operations (SOIO)'],'Published names')
 der=f['derivation'];need(der['inputs']==vals and sum(vals)==der['sum_AUD']==1947746 and sum(vals[:2])==der['capital_subtotal_AUD']==1836913 and sum(vals[2:])==der['security_subtotal_AUD']==110833,'Amount derivation and subtotals')
 need(new[0]['publication_date_stated']=='2025-07-28' and new[1]['publication_date_stated'] is None and '2026' in new[1]['version'],'Notice date versus current version qualified')
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Preserved decision boundary '+k)
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Holds and attribution')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Explicit bounded assistant dispositions')
 need(dec['retry_authority']['user_instruction']=='try again' and dec['retry_authority']['subsequent_user_instruction']=="If it doesn't work just move to the next research topic",'Narrow retry and continuation instruction preserved')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSW gates')
 pr=read(D/'process.json');need(all(pr[k] for k in ['research_only','water_retries_explicitly_authorised','prior_failures_technical_not_confirmed_denials','five_exact_retries_only','after_repeat_failures_water_chain_stopped','independent_next_agenda_topic_started_per_user','current_guidance_not_back_projected','declaration_award_agreement_payment_delivery_distinguished']),'Process stage and authority controls')
 for k in ['canonical_application','external_action','source_bytes_saved','visual_review_completed','private_portal_accessed','git_status_available']:need(pr[k] is False,'No action/claim '+k)
 sl=read(D/'search-log.json');wr=sl['water_retry'];nt=sl['new_topic'];pf=wr['authority_and_preflight'];on=read(P/'next-step.json');n=read(D/'next-step.json')
 need(wr['requests']==wr['authorised_exact_retries']==5 and wr['calls']==1 and wr['unauthorised_retries']==wr['alternate_recovery_routes']==wr['new_unique_stops']==wr['substantive_legal_findings_accepted']==0 and wr['prior_stops_retained']==116,'Five explicitly authorised retries, no duplicate new stops or recovery')
 need(wr['failures']==failed and pf['allowlist']==[x['url'] for x in old] and pf['prior_sources_sha256']==sha(P/'sources.json') and pf['prior_stops_not_deleted'],'Retry provenance pin and narrow allowlist')
 need(len(pf['ops'])==5 and [x['url'] for x in pf['ops']]==pf['allowlist'] and all(x['preflight_passed'] and x['attempts_authorised_this_task']==1 and x['prior_status'] in ['tool_timeout_400','tool_not_accessible'] for x in pf['ops']),'Only technical targets excepted')
 need(pf['inherited_stops']==116 and pf['aliases_checked']==4 and pf['extra_restrictions_checked']==2 and pf['domains_checked']==['abcb.gov.au'],'Retry preflight scope')
 need(len(nt['queries'])==6 and nt['query_calls']==3 and len(nt['source_operations'])==nt['unique_original_pages_opened']==nt['selected_text_pages']==2 and nt['new_failed_requests']==0,'Bounded independent discovery and two original opens')
 forbidden=set(on['do_not_blindly_retry'])|{x['equivalent_resolved_url'] for x in on['stopped_url_aliases']}|{x['url'] for x in on['additional_current_task_restrictions']}|{on['related_unrequested_policy_copy_route']['url']}
 for x in nt['source_operations']:
  host=x['url'].split('/')[2];need(x['url'] not in forbidden and not any(host==d or host.endswith('.'+d) for d in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==116 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'],'Independent source preflight')
 need([x['url'] for x in nt['source_operations']]==[x['url'] for x in new] and sl['total_source_operations']==7 and sl['all_source_operations_preflighted'],'All seven source operations accounted for')
 need(sl['source_bytes_saved']==sl['visual_pages_requested']==0 and not sl['excluded_RSL_artifact_accessed'] and not sl['pending_current_task_actions'] and sl['inherited_BEEC_download_outcome_uncertain'],'No prohibited action or resolved inherited uncertainty')
 for k in ['do_not_blindly_retry','stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction preserved '+k)
 need(len(n['do_not_blindly_retry'])==116 and len(n['stopped_url_aliases'])==4 and len(n['unavailable_visual_requests'])==3 and n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'No duplicate stops or new denial/render')
 need('Defence SA/business.gov.au' in n['restricted_surface'] and 'ASICreport' not in n['restricted_surface'] and n['continuation_metadata_correction'],'Current continuation scope label')
 need(n['holds_unchanged'] and not n['application_authorized'] and n['water_legal_verification_roadblock_remains'] and not n['historical_verification_complete'] and not n['crucial_user_decision_required_now'] and not n['major_roadblock'],'Water-specific blocker, independent task completed')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 links=[];urls={x['url'] for x in ss}
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source link '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links')
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet output pins')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1114,'local_links_checked':len(links),'source_identities':7,'readable_primary_publications':2,'selected_substantive_text_publications':2,'source_operations_preflight_checked':7,'authorised_exact_technical_retries':5,'unauthorised_retries':0,'repeated_technical_failures':5,'timeouts_this_task':3,'tool_inaccessible_this_task':2,'authenticated_origin_HTTP_statuses':0,'water_substantive_legal_findings_accepted':0,'new_independent_queries':6,'new_independent_query_calls':3,'new_unique_stopped_targets':0,'total_stopped_primary_targets':116,'equivalent_aliases':4,'unavailable_visual_records':3,'manual_locators':13,'accepted_bounded_findings':6,'accepted_defence_findings':5,'amount_sum_AUD':1947746,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'water_specific_roadblock_remains':True,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Scoped hashes/links and safe predecessor reproduction, not whole workspace/live database or independent legal assurance.','Five exact user-authorised retries failed again; no origin status/denial or historical legal text/commencement verified. Stops retained without duplicates or alternate recovery.','Two reference-only institutional HTML observations, no immutable capture or visual review. Current 2026 guidance not July 2025 rules. Announced amounts/purposes do not establish actual legal recipient, original award/delegation, agreement, payment, delivery or effects. No absence inference from bounded search.','Assistant mode 2 dispositions, not individual user or independent review. All inherited holds, seven NSW gates, source restrictions and unresolved evidence gaps retained.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
