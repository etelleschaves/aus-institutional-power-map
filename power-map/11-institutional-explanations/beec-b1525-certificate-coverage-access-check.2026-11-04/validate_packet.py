"""Scoped exact public BEEC certificate access and preservation checks; no network calls."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'nabers-beec-rating-registration-disclosure.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3548,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_waratah_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==2 and sids=={'public-register','certificate-resource'},'Two source identities')
 need(ss[0]['substantive_content_read'] and not ss[1]['substantive_content_read'],'Metadata readable, certificate unread')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No claimed archival')
 c='https://cbdportal.cbd.gov.au/api/publicdata/downloadcertificate/cbdd6629-8660-f111-a826-0022489707ef/2df37036-a060-f111-a826-00224897010a'
 need(ss[0]['url']=='https://cbdportal.cbd.gov.au/RatedBuildingSearch/' and ss[1]['url']==c,'Public UI and observed generated resource')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==4 and aa['visual_review']==[],'Four UI/process locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['BC'+str(i) for i in range(1,5)];need(fs['research_only'] and fs['original_agenda_section']=='13' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No outcome or policy upgrade')
 t=fs['source_fields'];sample={'certificate_no':'B1525-2026/17','address':'1 Bligh Street Sydney NSW 2000','current_from':'2026-06-25','current_to':'2027-06-14','assessor_display':'Madhav Dhakal CBDA0514','stars':5}
 need(t['sample']==sample and t['address_query']=='1 Bligh' and t['completed_public_searches']==1 and t['visible_BEEC_rows']==17 and t['public_certificate_button_actions']==1,'Exact observed metadata/action')
 need(t['generated_resource_observed']==c and t['HTTP_status_observed'] is None,'Observed resource, no status invented')
 for k in ['certificate_body_read','component_or_space_coverage_read','component_expiry_reason_verified','download_success_established','download_nonoccurrence_established','private_login_or_special_access_used']:need(t[k] is False,'Unknown/unread '+k)
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_restrictions_preserved','single_public_certificate_button_action','task_browser_tab_closed']
 negative=['certificate_body_read','direct_underlying_API_requested','failed_or_uninspectable_action_repeated','private_login_or_special_access_used','source_bytes_saved','visual_review_completed','ownership_assessment_or_advertising_compliance_verified','download_success_or_nonoccurrence_proved','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(sl['queries']==[] and sl['query_calls']==0 and sl['public_address_queries']==1 and sl['unique_primary_resources']==2 and sl['readable_resources']==1 and sl['certificate_button_actions']==1 and sl['guarded_source_operations']==2,'Bounded query/action coverage')
 need(sl['technical_uninspectable_certificate_actions']==1 and sl['certificate_download_outcome_uncertain'] and not sl['HTTP_failed_response_proven'],'Uninspectable, no invented denial/non-download')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 b=sl['browser'];need(b['created_tab']=='28' and b['closed'] and b['empty_task_tab_inventory_verified'] and b['completed_public_searches']==1 and b['certificate_button_actions']==1 and b['Loading_appeared_then_cleared'] and b['documented_DOM_and_pageAssets_inventory_used'] and b['user_Downloads_metadata_checked'],'One action, documented state/output checks and cleanup')
 for k in ['new_certificate_tab_observed','pageAssets_bundle_or_direct_API_call','new_file_in_user_Downloads_observed','other_download_location_completeness_established','private_portal_or_login_accessed','history_export_or_other_certificate_opened']:need(b[k] is False,'Public-only/unproven boundary '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+[c] and len(nxt['do_not_blindly_retry'])==98 and nxt['new_stopped_sources']==[c],'Exact uninspectable resource stopped')
 need(nxt['new_stop_details']==[{'url':c,'kind':'uninspectable_public_certificate_action','HTTP_status':None,'reason':'Single exact public certificate button action exposed this resource but no inspectable body/verified output. Transfer outcome uncertain; no observed denial. Do not replay or recover through alternate routes.'}],'No denial or false success recorded')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(bool(nxt['source_specific_blocker']) and nxt['certificate_download_outcome_uncertain'],'Exact blocker and transfer uncertainty preserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==97 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==2 and ops[1]['observed_generated_resource_url']==c,'Two guarded UI operations; generated URL not directly requested')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==97 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded UI operation')
 need(c not in stopped,'Generated exact resource not an inherited stop')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restrictions preserved')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Inherited rendering limits unchanged')
 hv=read(R/'power-map/handover-overnight-v125.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3545 and hv['local_links_checked']==890,'H125 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H125 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_primary_resources':2,'readable_public_register_resources':1,'certificate_body_read':False,'source_operations_preflight_checked':2,'manual_locators':4,'public_address_queries':1,'certificate_button_actions':1,'technical_uninspectable_certificate_actions':1,'new_access_denials':0,'HTTP_status_observed':None,'download_success_or_nonoccurrence_proved':False,'certificate_download_outcome_uncertain':True,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':98,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':4,'handover_links_rechecked':890,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'source_bytes_or_visual_review':False,'private_login_special_access_or_direct_API_used':False,'coverage_component_expiry_assessment_ownership_compliance_verified':False,'task_browser_tab_closed':True,'pending_actions':False,'limits':['Scoped inventory and current public metadata/process observation, not whole workspace/live database or independent legal/measurement assurance.','Certificate body/bytes not inspected. Register dates do not establish component/space coverage, assessment periods or expiry reason, ownership or advertising/transaction compliance.','One public certificate action exposed generated resource; Loading cleared, no body/new tab/new user-Downloads file observed. Download success elsewhere and non-download both unproved. No HTTP status/access denial observed.','No direct API request/replay, alternate host/path/browser/cache/archive/copy, private login, history/export, source bytes/archive, visual request or external action. Exact resource now stopped; inherited restrictions preserved.','Assistant mode2 bounded research acceptance, no individual user/independent review, canonical application, policy adoption or hold release.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
