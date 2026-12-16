"""Scoped APCO later endorsement/version checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'apco-covenant-government-oversight-plan-status.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3576,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==6 and sids=={'targets','statement-unread','plan-page','government-reform','communique-index','EMM9'},'Six public source identities')
 need(sum(x['substantive_content_read'] for x in ss)==5 and not next(x for x in ss if x['id']=='statement-unread')['substantive_content_read'],'Five readable, failed Statement body unread')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No archival claim')
 failed=next(x['url'] for x in ss if x['id']=='statement-unread');need(failed=='https://s3.ap-southeast-2.amazonaws.com/documents.packagingcovenant.org.au/other-public-documents/APCO%2BFY2627%2BStatement%2Bof%2BIntent.pdf','Exact single failed Statement source')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==6 and aa['visual_review']==[],'Six text/process locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['AE'+str(i) for i in range(1,7)];need(fs['research_only'] and fs['original_agenda_section']=='64' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No individual exercise/implementation or policy upgrade')
 t=fs['source_fields'];need(t['prior_plan_version']==1 and t['prior_plan_publication_date']=='2024-08-15' and t['operator_launch_date']=='2024-08-19','Different publication/launch events')
 need(t['government_page_body_update']=='2026-11-04' and t['government_search_result_date']=='2026-10-23' and t['communique_index_update']=='2026-10-02' and t['latest_listed_EMM_date']=='2026-09-18' and t['index_correction_notice_date']=='2026-09-23' and t['EMM_PDF_pages']==2,'Exact body/index/meeting scope')
 need(t['Statement_HTTP_status']==403 and not t['Statement_body_read'],'Actual denial, no body claim')
 for k in ['explicit_plan_endorsement_or_successor_established','complete_decision_history_review','new_plan_body_read','negative_endorsement_successor_or_implementation_finding']:need(t[k] is False,'Unresolved boundary '+k)
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_restrictions_and_BEEC_uncertainty_preserved','publication_endorsement_implementation_outcomes_separated','endorsement_objects_and_versions_separated','incomplete_search_not_negative_finding','failed_Statement_stopped_once']
 negative=['original_plan_endorsement_or_successor_verified','complete_ministerial_history_reviewed','negative_endorsement_or_implementation_proved','Statement_body_or_equivalent_copy_read','private_member_portal_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');failure={'url':failed,'kind':'HTTP403_Forbidden','HTTP_status':403,'body_read':False,'attempts':1}
 need(len(sl['queries'])==4 and sl['query_calls']==2 and sl['unique_primary_targets']==6 and sl['readable_primary_publications']==5 and sl['guarded_source_operations']==7 and sl['failed_source_requests']==[failure],'Bounded query/source coverage')
 need(sl['new_access_denials']==1,'One observed403')
 for k in ['technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty retained')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+[failed] and len(nxt['do_not_blindly_retry'])==99 and nxt['new_stopped_sources']==[failed] and nxt['new_stop_details']==[failure],'All prior stops preserved and exact Statement stopped once')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(bool(nxt['source_specific_blocker']) and nxt['certificate_download_outcome_uncertain'],'Exact source blocker, inherited transfer uncertainty retained')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==98 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[failure],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==7 and {x['url'] for x in ops}==urls,'Seven source operations, six identities')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==[98,98,99,99,99,99,99][i] and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
 need(sum(x['url']==failed for x in ops)==1 and all(x['url']!=failed for x in ops[2:]),'Failed Statement not retried')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restrictions preserved')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Inherited rendering limits unchanged')
 hv=read(R/'power-map/handover-overnight-v127.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3573 and hv['local_links_checked']==906 and hv['inherited_BEEC_download_outcome_uncertain'],'H127 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H127 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':6,'readable_primary_publications':5,'source_operations_preflight_checked':7,'manual_locators':6,'queries':4,'query_calls':2,'new_access_denials':1,'technical_failed_request_attempts':0,'Statement_HTTP_status':403,'Statement_body_read':False,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':99,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':6,'handover_links_rechecked':906,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'source_bytes_or_visual_review':False,'private_member_portal_or_external_action':False,'later_plan_endorsement_or_successor_established':False,'negative_endorsement_successor_or_implementation_finding':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Scoped inventory and bounded official public-text check, not whole workspace/live database or independent legal/implementation assurance.','Five readable sources, one failed FY2627Statement, latest listed EMM body only; intervening meetings/out-of-session approvals/allversions not covered. No negative non-endorsement/no-successor/no-implementation finding.','Target endorsement, launch/publication, government reference, roadmap agreement, work instructions and solar principles have different objects. No original APCOplan approval/successor, contracts/payment or actual/causal outcomes established.','Single Statement403stopped without retry/copy/alternate recovery; no body claim. No private portal, source bytes/hash/archive, visual review, contact/report submission/payment/upload or external action.','Prior APCOlegal/version gaps and BEECtransfer uncertainty preserved. Assistant mode2 bounded research acceptance, not individual user/independent review, canonical application, policy adoption or hold release.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
