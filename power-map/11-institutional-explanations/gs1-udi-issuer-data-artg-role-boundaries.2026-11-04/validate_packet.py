"""Scoped GS1 UDI issuer,data and ARTG role boundaries checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'victorian-social-procurement-public-case.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3758,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==4 and sids=={'TGA-issuer','TGA-identifiers','TGA-database','GS1-NPC'},'Four cleanpublicprimaryguidancepages')
 need(all(x['substantive_content_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Publictext,noarchiveclaim')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==8 and aa['visual_review']==[],'Eight HTML locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['GU'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='13' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No individual exercise/implementation or policy upgrade')
 t=fs['source_fields'];need(t['issuer_page_updated']=='2026-02-24' and t['identifier_page_updated']=='2026-02-27' and t['database_page_updated']=='2026-02-19','Attributedguidancedates')
 need(t['recognised_issuer_names']==['GS1','HIBCC','ICCBBA'] and t['accepted_DI_types']==['GTIN','HIBC-UPN','ICCBBA-PPIC'],'Issuer/identifieralternatives')
 need(t['UDI_DI_unit']=='device model' and t['UDI_PI_unit']=='production details' and not t['UDI_PI_stored_in_AusUDID'] and t['multiple_model_DIs_can_link_one_ARTG'],'Identityunit/cardinalitylimits')
 need(t['sponsor_retains_compliance_and_ARTG_linking_responsibility_description'] and not t['preproduction_data_transfers_to_production'] and not t['preproduction_data_counts_as_UDI_compliant'] and t['published_but_not_public_state_before_ARTG_link_described'] and t['GS1_Australia_NPC_channel_advertised'],'Organisation/data-state/channeldistinctions')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_restrictions_and_BEEC_uncertainty_preserved','issuer_DI_PI_ARTG_organisation_roles_separated','many_models_one_ARTG_and_issuer_alternatives_preserved','preproduction_and_published_not_public_limits_preserved','operator_NPC_channel_not_regulatory_approval_inferred'];negative=['original_legal_issuer_recognition_phase_or_exemption_verified','GS1_global_local_identity_merged','individual_UDI_ARTG_authorisation_or_compliance_verified','actual_submission_payment_recall_or_clinical_outcomes_verified','private_patient_or_portal_record_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Processfields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['query_calls']==1 and sl['unique_primary_targets']==4 and sl['readable_primary_publications']==4 and sl['guarded_source_operations']==7 and sl['failed_source_requests']==[],'Boundedcoverage')
 for k in ['new_access_denials','technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Priortransferuncertaintyretained')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==104 and nxt['new_stopped_sources']==[] and nxt['new_stop_details']==[],'All prior stops unchanged, no new stop')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(nxt['source_specific_blocker'] is None and nxt['certificate_download_outcome_uncertain'],'No new source blocker, inherited transfer uncertainty retained')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==104 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==7 and {x['url'] for x in ops}==urls,'Four opens and three selected-text followups')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==104 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restrictions preserved')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Inherited rendering limits unchanged')
 hv=read(R/'power-map/handover-overnight-v140.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3755 and hv['local_links_checked']==1010 and hv['inherited_BEEC_download_outcome_uncertain'],'H140 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H140 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':4,'readable_primary_publications':4,'source_operations_preflight_checked':7,'manual_locators':8,'queries':2,'query_calls':1,'new_access_denials':0,'technical_failed_request_attempts':0,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':104,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':1010,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'original_issuer_legal_recognition_phase_or_exemptions_verified':False,'GS1_global_local_legal_identity_merged':False,'individual_UDI_ARTG_authorisation_or_compliance_verified':False,'actual_submission_payment_recall_or_clinical_outcomes_verified':False,'private_patient_or_portal_record_accessed':False,'identifier_allocated_or_policy_schema_adopted':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['FourpublicTGA/GS1guidancepages,not originallegalrecognition/Act/Regulations/phase/exemption/legalentity/contractinstruments or actualdevice/databasecase.','Issuer/device-model/productionidentifiers,ARTGlinks,sponsor/manufacturerandoperatorNPCroles distinct;manymodelsoneARTG,preproductionnotlive/compliant,published-not-publicstate retained.','No individualapproval/compliance,dataoperation,payment,recallorclinicalbenefit verified. Global/localGS1not merged,identifiersnot allocated,policy/schemanotadopted.','No newfailure/stop,retry/recovery,trackingroute/privateportal/API/databasequery/patientrecords,sourcebytes/archive/visualreview,contact/payment/upload/publication or externalaction. Allinheritedholds/restrictions/gaps andBEECtransferuncertaintyretained.','Scoped inventory/links,notwholeworkspace/livedatabaseorindependentlegal/clinicalassurance. Assistantmode2researchacceptance,notuser/independentreview,canonicalapplicationorholdrelease.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
