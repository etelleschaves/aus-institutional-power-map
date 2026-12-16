"""Scoped integrity and evidence-boundary checks, not a live-source or legal audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'adb-australia-capital-representation.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2806,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_najp_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={x['id'] for x in ss};need(len(ss)==len(sids)==3 and all(x['substantive_content_read'] for x in ss),'Sources')
 for x in ss:need(x['evidence_status']=='reference_only_primary_web_reader' and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Reference evidence')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==13 and aa['visual_review']==[],'Anchors');pagekeys=set()
 for x in aa['manual_rows']:
  need(x['source_id'] in sids and x['locator'] and x['analyst_observation'] and not x['source_hash_bound'],'Reference locator')
  for pg in x['pdf_pages']:need(x['source_id']=='agreement' and 1<=pg<=54,'PDF page');pagekeys.add(pg)
 fs=read(D/'findings.json');ids=['NAJP'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='50' and [x['id'] for x in fs['rows']]==ids,'Findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualification/anchor')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][7]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'Analyst and exercise boundaries')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 need(dec['recorded_on']=='2026-11-04','Current decision record date')
 pr=read(D/'process.json');positive=['research_only', 'Commonwealth_State_provider_layers_separated', 'allocation_retained_despite_permitted_administration_delegation', 'planning_not_funding_decision', 'nonbinding_NAJP_not_provider_contract_invalidity', 'payment_conditions_and_transition_preserved', 'lobbying_permission_and_funding_priority_both_preserved', 'conditional_controller_not_actual_takeover', 'programme_category_not_duplicate_identity', 'inherited_stops_and_gaps_preserved'];negative=['original_signature_or_complete_legal_chain_verified', 'actual_payment_verified', 'actual_controller_recovery_or_outcome_verified', 'source_visual_review_completed', 'canonical_application'];need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process boundary '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['opened_primary_sources']==3 and sl['substantive_primary_sources_read']==3 and sl['failed_source_requests']==[] and sl['reader_technical_errors']==[],'Coverage')
 for k in ['new_access_denials','technical_failed_request_attempts','capture_attempts','successful_captures','failed_captures','screenshot_attempts','visual_pages','source_bytes_saved','accidental_duplicate_technical_requests','denied_source_retries','previously_stopped_direct_requests']:need(sl[k]==0,'No attempt '+k)
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions','applicant_only_documents_accessed']:need(sl[k] is False,'Restriction '+k)
 ts=fs['temporal_scope'];need(ts['observed_on']=='2026-11-04' and not ts['original_signature_issue_amendment_dates_verified'] and not ts['complete_current_IGA_bilateral_guidance_chain_verified'],'Temporal/full-chain limits')
 need('Clause 27' in fs['rows'][1]['finding'] and 'Clause 94' in fs['rows'][2]['finding'] and 'A18' in fs['rows'][4]['finding'] and 'A19' in fs['rows'][4]['finding'],'Decision, contract and lobbying distinctions')
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json')
 need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(len(nxt['do_not_blindly_retry'])==46 and nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry'] and nxt['new_stopped_sources']==[] and nxt['inherited_stops_preserved'],'All stops unchanged')
 need(not set(nxt['do_not_blindly_retry']).intersection({x['url'] for x in ss}),'Stopped targets untouched')
 for k in ['preserved_PLMSP_inspection_gap_ref','preserved_CPTPP_gaps_ref','preserved_ADB_gaps_ref']:verify(nxt[k])
 need('this NAJP study' in nxt['restricted_surface'] and 'three public government' in nxt['applicant_only_access_boundary'],'Scope')
 hv=read(R/'power-map/handover-overnight-v72.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==2803 and hv['local_links_checked']==468,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in ss},'Citation '+t)
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'prior_safe_receipt_reproduced':prior==read(P/'verification.json'),'opened_primary_targets':3,'substantive_primary_sources_read':3,'manual_locators':13,'selected_PDF_text_pages':len(pagekeys),'queries':2,'captures_attempted':0,'captured_primary_sources':0,'failed_captures':0,'source_hashes':0,'fresh_extractions':0,'screenshot_attempts':0,'visual_PDF_pages':0,'technical_failed_request_attempts':0,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':8,'handover_links_rechecked':468,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'limits':['Scoped inventory, not whole workspace/live database.','Selected multilateral framework and clauses, not complete IGA/bilateral/State law or actual executed provider contract.','No original signatures, allocation/delegation, report acceptance, cash transfer, conditional intervention or outcome established.','Reference-only; no source bytes/hash/archive, extraction or visual review. All prior gaps/stops preserved.','Mode 2 assistant acceptance, not individual user or independent review.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
