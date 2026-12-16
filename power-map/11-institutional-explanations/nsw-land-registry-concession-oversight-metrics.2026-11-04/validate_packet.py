"""Scoped NSW registry concession/oversight/metrics checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'apco-plan-later-endorsement-version-source-check.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3590,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==4 and sids=={'regulator-model','charter','KPIs','ownership-unread'},'Four distinct public source identities')
 need(sum(x['substantive_content_read'] for x in ss)==3 and not next(x for x in ss if x['id']=='ownership-unread')['substantive_content_read'],'Three readable, ownership body unread')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No archival claim')
 failed=next(x['url'] for x in ss if x['id']=='ownership-unread');need(failed=='https://nswlrs.com.au/about-us/announcements/sale-of-interest-in-nsw-land-registry-services-taken-up-by-existing-investors','Exact ownership source, no alternate recovery')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==8 and aa['visual_review']==[],'Eight HTML/process locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['LR'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='60' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No individual exercise/implementation or policy upgrade')
 t=fs['source_fields'];need(t['agency_model_start']=='2016-07-01' and t['agency_concession_start']=='2017-07-01' and t['agency_concession_term_years']==35,'Attributed chronology')
 need(t['charter_operator_company']=='Australian Registry Investments Pty Ltd' and t['charter_operator_ACN']=='617926020' and t['charter_trust']=='Australian Registry Investments Trust' and t['assignee_or_novatee_qualification'] and not t['glossary_identical_to_deed'],'Qualified charter operator identity, not ownership')
 need(t['KPI_page_label']=='FY25/26' and t['quarter_labels']==['Jul - Sep 25','Oct - Dec 25','Jan - Mar 26','Apr - Jun 26'] and not t['quarter_to_flattened_block_mapping_verified'],'No guessed quarterly mapping')
 need(t['availability_target_percent']==99 and t['reported_availability_percent_blocks']==100 and t['approved_scheduled_and_third_party_dependency_outages_excluded'] and t['timeliness_dispositions']==['registered','requisitioned','referred','rejected'],'Units/exclusions/disposition boundaries')
 need(t['ownership_announcement_HTTP_status']==404 and not t['ownership_body_read'],'Actual404, no ownership body claim')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_restrictions_and_BEEC_uncertainty_preserved','operator_regulator_ELNO_subscriber_owner_separated','available_controls_and_actual_exercise_separated','KPI_exclusions_dispositions_and_flattened_quarter_limits_preserved','failed_ownership_announcement_stopped_once']
 negative=['original_concession_delegation_or_statutory_text_verified','ultimate_ownership_or_current_company_trust_register_verified','actual_enforcement_or_raw_KPI_independent_audit_verified','ownership_source_body_or_equivalent_copy_read','private_property_or_paid_portal_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');failure={'url':failed,'kind':'HTTP404_NotFound','HTTP_status':404,'body_read':False,'attempts':1}
 need(len(sl['queries'])==3 and sl['query_calls']==1 and sl['unique_primary_targets']==4 and sl['readable_primary_publications']==3 and sl['guarded_source_operations']==5 and sl['failed_source_requests']==[failure],'Bounded query/source coverage')
 need(sl['new_access_denials']==0 and sl['source_HTTP404_failures']==1,'One observed404, no observed access denial')
 for k in ['technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty retained')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+[failed] and len(nxt['do_not_blindly_retry'])==100 and nxt['new_stopped_sources']==[failed] and nxt['new_stop_details']==[failure],'All prior stops preserved and exact ownership404stopped once')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(bool(nxt['source_specific_blocker']) and nxt['certificate_download_outcome_uncertain'],'Exact source blocker, inherited transfer uncertainty retained')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==99 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[failure],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==5 and {x['url'] for x in ops}==urls,'Five source operations, four identities')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==[99,99,99,99,100][i] and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
 need(sum(x['url']==failed for x in ops)==1 and all(x['url']!=failed for x in ops[4:]),'Failed ownership source not retried')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restrictions preserved')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Inherited rendering limits unchanged')
 hv=read(R/'power-map/handover-overnight-v128.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3587 and hv['local_links_checked']==914 and hv['inherited_BEEC_download_outcome_uncertain'],'H128 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H128 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':4,'readable_primary_publications':3,'source_operations_preflight_checked':5,'manual_locators':8,'queries':3,'query_calls':1,'new_access_denials':0,'source_HTTP404_failures':1,'technical_failed_request_attempts':0,'ownership_body_read':False,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':100,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':914,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'source_bytes_or_visual_review':False,'private_property_paid_portal_or_external_action':False,'ultimate_ownership_original_grants_or_actual_enforcement_verified':False,'KPI_raw_denominators_quarter_mapping_or_independent_outcomes_verified':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Scoped inventory and current government HTML research, not whole workspace/live database or independent legal/ownership/service assurance.','Concession chronology,operator/trustee glossary and control tools remain attributed; no original deed/delegation,statutory edition,current ownership/control chain or actual enforcement verified.','KPIreported availability excludes specified outages;timeliness includes multiple dispositions. Flattened quarter mapping,raw denominators,approved outages,individual accuracy/security/end-to-end or causal outcomes unverified.','Single ownership announcement404stopped without www/host/path/encoding/copy/browser/cache/archive recovery;body unread,no owner claim. No paid/private record,source bytes/archive,visual audit,contact/payment/upload or external action.','All inherited restrictions/APCOgaps/BEECtransfer uncertainty retained. Assistant mode2 bounded research acceptance,not individual user/independent review,canonical application,policy adoption or hold release.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
