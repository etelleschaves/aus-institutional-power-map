"""Scoped preservation and bounded CSLR historical metadata/access checks."""
from pathlib import Path
from datetime import date
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'afca-cslr-dixon-compensation-stages.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3380,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_nvr_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};failed=[ss[i]['url'] for i in [0,1,3]]
 need(len(ss)==len(urls)==len(sids)==4 and sum(x['substantive_content_read'] for x in ss)==1,'Four targets, one metadata record')
 need(ss[2]['substantive_content_read'] and ss[2]['status']=='readable_Levy_Act_metadata' and all(not ss[i]['substantive_content_read'] and ss[i]['status']=='technical_reader_unavailable' and ss[i]['attempts']==1 for i in [0,1,3]),'Metadata versus three unread bodies')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==4 and aa['visual_review']==[],'Four locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and x['pdf_pages']==[] and not x['source_hash_bound'],'Locator scope')
 fs=read(D/'findings.json');ids=['CL'+str(i) for i in range(1,6)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['11','25'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No upgrade to law or individual exercise')
 t=fs['legislative_metadata'];need(t==aa['metadata_transcription'],'Metadata transcription agreement')
 need(t['levy_act_title_id']=='C2023A00044' and t['levy_act_compilation_id']=='C2023C00413' and t['levy_act_compilation_number']==1 and t['levy_act_metadata_date']=='2023-10-20' and t['latest_label_seen'],'Levy edition metadata')
 need(t['first_period_instrument_id']=='F2024N00120' and t['first_period_registration_date']=='2024-01-31' and t['first_period_provision_label']=='s 7(2)' and t['first_period_type']=='Ni','First-period registration metadata')
 need(t['regulations_id']=='F2023L00989' and t['regulations_registration_date']=='2023-11-22' and t['regulations_provision_label']=='s 19' and t['regulations_type']=='Li','Regulations registration metadata')
 need(not t['operative_first_period_start_independently_verified'] and not t['historical_body_or_full_edition_chain_verified'],'No unobserved operative/body claims')
 priorfields=read(P/'findings.json')['source_fields'];need(priorfields['dixon']['claims_paid']==1461 and priorfields['dixon']['compensation_paid']==198982855 and priorfields['dixon']['stated_minus_component_sum']==-1 and priorfields['all_firms']['stated_minus_component_sum']==1,'Prior reported payments/conflicts frozen')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','metadata_and_historical_legal_body_separated','registration_commencement_and_operative_start_separated','technical_failure_and_denial_separated','failed_targets_stopped_without_recovery','prior_operator_evidence_and_individual_gaps_preserved'];negative=['historical_legal_body_or_application_verified','first_period_start_law_verified','original_awards_or_actual_delegation_verified','actual_eligibility_settlement_review_stay_or_outcomes_verified','private_claimant_student_or_bank_records_accessed','browser_or_underlying_API_used','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==12 and sl['query_calls']==6 and sl['unique_primary_targets']==4 and sl['readable_primary_metadata_records']==1 and sl['guarded_source_operations']==4 and len(sl['failed_source_requests'])==3 and [x['url'] for x in sl['failed_source_requests']]==failed and sl['technical_failed_request_attempts']==3,'Bounded search and three body failures')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+failed and len(nxt['do_not_blindly_retry'])==93 and nxt['new_stopped_sources']==failed,'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 b=nxt['source_specific_blocker'];need(b['targets']==failed and b['status']=='technical_reader_failures_stopped' and b['attempts_each']==1 and not b['retry_or_alternate_recovery'],'Exact stopped bodies')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==90 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==sl['failed_source_requests'],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==len({x['url'] for x in ops})==4 and {x['url'] for x in ops}==urls,'Source operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==[90,91,91,92][i],'Guarded request')
 hv=read(R/'power-map/handover-overnight-v113.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3377 and hv['local_links_checked']==794,'H113 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H113 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_targets':4,'readable_primary_metadata_records':1,'source_operations_preflight_checked':4,'manual_locators':4,'queries':12,'query_calls':6,'new_access_denials':0,'technical_failed_request_attempts':3,'failed_requests_repeated':0,'new_stopped_primary_targets':3,'retained_total_stopped_primary_targets':93,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':5,'handover_links_rechecked':794,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'private_claimant_student_or_bank_records_accessed':False,'historical_CSLR_legal_text_or_application_verified':False,'operative_first_period_start_law_verified':False,'prior_reported_payments_and_two_conflicts_preserved':True,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database or independent legal/payment assurance.','One current Register metadata record identifies Levy ActC01/C2023C00413 from20October2023 and first-period/regulations registration/provision labels, not historical body/application.','Three distinct body reader failures without HTTP/authentication status; each newly stopped once, no retry/alternate recovery including ATOcopy or AFCA403targets.','No operative first-period/payment start, historical powers/eligibility/cap/offer/acceptance/levy/recovery law verified. Earlier operator guidance/reported payments remain attributed, not original awards/private settlement/outcomes.','No private claimant/student/USI/bank records, browser/API/download, source bytes or visual review. Prior1461Dixonclaims/$198982855 and two dollar discrepancies preserved.','Mode2 assistant metadata/gap acceptance, not individual user/independent legal review or canonical application. All inherited holds/gates/source restrictions/gaps retained.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
