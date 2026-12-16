from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'future-fund-law-source-limits-cdc-acquisition-stages.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4248,'4248 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_cdc_stages_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v175.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4245 and hv['local_links_checked']==1291,'Frozen H175')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H175 link '+x)
 ids=['CN'+str(i) for i in range(1,7)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Six bounded text observations')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];need(len(ss)==1 and ss[0]['readable_primary_content'] and ss[0]['substantive_content_read'] and not ss[0]['source_bytes_saved'] and ss[0]['source_sha256'] is None and not ss[0]['governed_archive'],'One reference-only issuer report');u=ss[0]['url']
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==6 and aa['visual_review']==[] and all(x['source_id']=='annual2026' and x['locator'] and x['kind'] and x['text_only'] and not x['source_hash_bound'] for x in aa['manual_rows']),'Six text locators/no visual')
 f=read(D/'findings.json');need(f['research_only'] and f['assertion_scope'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrade');t=f['case_fields'];need(t['reported_parent']=='CDC Group Holdings Pty Ltd' and t['financial_notes_year_end']=='2026-03-31' and t['prior_Infratil_holding_date']=='2025-03-31','Attributed identity/reporting dates')
 need(t['reported_holdings_percent']=={'Infratil':49.72,'FutureFund':34.53,'CSC':12.04,'management':3.71} and abs(sum(t['reported_holdings_percent'].values())-100)<1e-8 and t['prior_Infratil_percent']==48.17 and t['prior_expected_Infratil_percent']==49.75 and t['prior_expected_FutureFund_percent']==34.55,'Date-qualified holdings/internal sum only')
 need(t['equity_vs_economic_basis_distinguished'] and t['Group_carrying_value_NZD_million_2026']==3972.6 and t['Group_carrying_value_NZD_million_2025']==2402.6 and t['Group_capital_contributions_NZD_million_2026']==557 and t['Group_shareholder_loans_movement_NZD_million_2026']==5.4 and t['CDC_summary_currency']=='AUD' and t['Group_presentation_currency']=='NZD','Basis/currencies,not payment')
 need(t['selected_audit_year_end']=='2025-03-31' and t['selected_audit_date']=='2025-05-27' and all(t[k] is False for k in ['document_coherence_or_2026_audit_assurance_verified','CDC_share_class_terms_verified','FutureFund_settlement_control_or_outcomes_verified','visual_confirmation']),'Audit mismatch/class/settlement limits')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(sl['queries']==[] and sl['query_calls']==0 and sl['unique_network_tool_calls']==4 and sl['source_operations_count']==7 and sl['guarded_source_groups']==5 and sl['unique_original_targets']==sl['readable_primary_publications']==1,'Network/single-publication accounting')
 need(sl['failed_source_requests']==[] and sl['new_access_denials']==sl['new_technical_failures']==sl['requests_after_confirmed_failure']==0 and sl['new_visual_failures']==2 and not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'Primary/visual/action distinction')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==135 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==5 and sum(x.get('source_operations',1) for x in ops)==7 and all(x['url']==u for x in ops),'Five guards/seven text operations')
 vo=sl['visual_operations'];vf=sl['new_unavailable_visual_requests'];need(len(vo)==len(vf)==2 and [x['zero_based_page'] for x in vo]==[51,93] and all(x['url']==u and not x['visual_image_available'] and not x['visually_inspected'] for x in vo) and all(x['url']==u and not x['visually_inspected'] and x['reason'] for x in vf),'Two visual timeouts/no images')
 for x in ops+vo:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==135 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Preflight/outcome')
 need(ops[0]['resolved_url_postcheck_passed'] and sl['visual_pages_requested']==2 and sl['visual_pages_inspected']==0 and aa['unavailable_visual_requests']==vf,'Visual/accounting provenance')
 for k in ['do_not_blindly_retry','stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited '+k)
 need(n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==[] and n['new_unavailable_visual_requests']==vf and n['unavailable_visual_requests']==on['unavailable_visual_requests']+vf and len(n['unavailable_visual_requests'])==12,'Monotonic restrictions/twelve visual limits')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref') or k=='Redcliffe_prior_gap_ref':verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'],'Bounded completion')
 links=[]
 for t1 in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t1:need(t1==u,'Source citation '+t1)
  else:
   p=(D/t1).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+t1);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-05','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1291,'local_links_checked':8,'accepted_bounded_findings':6,'source_identities':1,'source_operations_preflight_checked':7,'guarded_source_groups':5,'new_access_denials':0,'new_technical_failures':0,'new_visual_failures':2,'requests_after_confirmed_failure':0,'new_stopped_primary_targets':0,'total_stopped_primary_targets':135,'equivalent_aliases':5,'additional_source_restrictions':7,'total_unavailable_visual_records':12,'visual_pages_requested':2,'visual_pages_inspected':0,'manual_locators':6,'reported_holding_parent':'CDC Group Holdings Pty Ltd','audit_text_mismatch_unresolved':True,'share_class_rights_settlement_control_or_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction,notwholeworkspace/liveDB or independent accounting/legal/settlement assurance.','One issuer report,selected repeated reads not independent corroboration.2026notes/2025audittext mismatch unresolved;no2026auditassurance or visually confirmed financial tables.','Attributed parent/holdings and generic equity/economic basis not registry identity,class rights,control,Fund payment or outcomes. GroupNZD/CDCsummaryAUD kept distinct.','Two selected screenshot timeouts retained,not primary text failures;135stops,5aliases,7extras,12visual limitations,11holds and7NSWgates retained.Sixassistantmode2decisions,notindividualuser/independentreview.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
