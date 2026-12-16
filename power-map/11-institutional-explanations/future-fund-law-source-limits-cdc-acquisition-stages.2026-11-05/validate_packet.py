from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'redcliffe-current-activity-summary-delivery-date-gap.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4234,'4234 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_redcliffe_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v174.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4231 and hv['local_links_checked']==1283,'Frozen H174')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H174 link '+x)
 ids=['FC'+str(i) for i in range(1,7)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Six bounded dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==9 and [x['readable_primary_content'] for x in ss]==[True,False,False,False,False,True,True,True,True] and sum(x['substantive_content_read'] for x in ss)==4,'Nine identities/five readable/four substantive formats');need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference only')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==11 and aa['visual_review']==[],'Eleven locators/no visual')
 for x in aa['manual_rows']:need(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] and x['access_only']==(x['source_id'] in ['mandate-text','Act-metadata','Act-text','Fund-announcement']),'Source/access provenance')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrade');t=f['case_fields'];need(t['mandate_register_id']=='F2024L01477' and t['mandate_metadata_effective']=='2024-11-21' and not t['mandate_body_verified'] and not t['historical_Act_framework_verified'],'Law metadata/body distinction')
 need([t[k] for k in ['agreement_disclosure_date','April_update_date','valuation_date','forecast_close','issuer_reported_completion_date']]==['2025-02-18','2025-04-03','2025-03-31','2HCY2025','2025-05-21'],'Distinct stage dates')
 need(t['stake_sold_percentage_points']==12.04 and t['Infratil_acquisition_points']==1.58 and t['FutureFund_acquisition_points']==10.46 and abs(t['Infratil_acquisition_points']+t['FutureFund_acquisition_points']-t['stake_sold_percentage_points'])<1e-8 and t['expected_holdings_percent']=={'Infratil':49.75,'FutureFund':34.55,'CSC':12.04} and t['Infratil_price_approx_AUD_million']==216,'Attribution/units; internal sum only')
 need(all(t[k] is False for k in ['FutureFund_payment_verified','FIRB_decision_verified','current_ownership_or_rights_verified','mandate_causation_or_operational_outcomes_verified']),'No settlement/control/causation upgrade')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==6 and sl['query_calls']==3 and sl['unique_network_tool_calls']==8 and sl['source_operations_count']==9 and sl['unique_original_targets']==9 and sl['readable_primary_publications']==5 and sl['substantive_distinct_issuer_stages']==3,'Network/publication accounting')
 fail=sl['failed_source_requests'];need(len(fail)==4 and {x['url'] for x in fail}=={ss[i]['url'] for i in [1,2,3,4]} and [x['failure_type'] for x in fail]==['tool_inaccessible_no_status']*3+['tool_reported_403'] and all(not x['origin_HTTP_response_authenticated'] and not x['body_read'] and x['retry_count']==0 for x in fail),'Three inaccessible/one tool403')
 need(sl['new_access_denials']==1 and sl['new_technical_failures']==3 and sl['origin_HTTP_denials_authenticated']==0 and sl['requests_after_confirmed_failure']==0 and not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'Access and action bounds')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==131 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==len({x['url'] for x in ops})==9 and {x['url'] for x in ops}==urls,'Nine targets each once')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==131 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Preflight/outcome')
 need(all(ops[i]['resolved_url_postcheck_passed'] for i in [0,5,6,7,8]) and ops[8]['link_id']==19 and ops[8]['source_ref']=='turn1646view1','Readable/resolved link provenance')
 qp=pf['query_preflight'];need(qp['queries_do_not_target_stopped_sources'] and qp['domains_checked']==on['do_not_access_domains'] and len(pf['later_query_preflights'])==2 and pf['later_query_preflights'][0]['separate_enabling_Act_not_mandate_recovery'] and pf['later_query_preflights'][1]['current_failures_checked']==4,'Separate question preflight')
 need(sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No current visual requests')
 for k in ['stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(n['new_stopped_sources']==[x['url'] for x in fail] and n['new_stop_details']==fail and n['do_not_blindly_retry']==on['do_not_blindly_retry']+n['new_stopped_sources'] and len(n['do_not_blindly_retry'])==135,'131plus4stops')
 need(n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[] and len(n['unavailable_visual_requests'])==10,'No alias/extra/domain/visual changes')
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
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-05','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1283,'local_links_checked':8,'accepted_bounded_findings':6,'source_identities':9,'source_operations_preflight_checked':9,'substantive_distinct_issuer_stages':3,'new_access_denials':1,'origin_HTTP_denials_authenticated':0,'new_technical_failures':3,'requests_after_confirmed_failure':0,'new_stopped_primary_targets':4,'total_stopped_primary_targets':135,'equivalent_aliases':5,'additional_source_restrictions':7,'total_unavailable_visual_records':10,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':11,'issuer_reported_completion_date':'2025-05-21','law_settlement_control_causation_or_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction, not whole workspace/live database or independent legal/investment/settlement assurance.','Three inaccessible law targets/oneFund403held. Distinct issuer transaction documents not recovered Fund copies; unread operative law not replaced by previews or metadata.','Agreement,expected ownership,valuation/forecast,conditions and issuer completion separate. Two completion formats one publication. No original FIRB,contract,bank/share-register audit,currentcontrol,mandatecausation or outcomes.','Six assistant mode2 decisions, not individual user/independent review;135stops,5aliases,7extras,10visual limitations,11holds and7NSWgates retained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
