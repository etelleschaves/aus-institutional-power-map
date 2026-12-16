"""Scoped integrity and evidence-boundary checks, not a live-source or legal audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'nz-apples-policy-permit-trade.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2904,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_hort_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={x['id'] for x in ss};need(len(ss)==len(sids)==5 and sum(x['substantive_content_read'] for x in ss)==2,'Source coverage')
 for x in ss:need(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Reference evidence')
 need(next(x for x in ss if x['id']=='SFA-target')['PDF_pages_reported_by_reader']==25 and next(x for x in ss if x['id']=='declaration-target')['PDF_pages_reported_by_reader']==1,'Unreviewed PDF metadata')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==9 and aa['visual_review']==[],'Anchors')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['analyst_observation'] and not x['source_hash_bound'] and x['pdf_pages']==[],'Reference locator')
 fs=read(D/'findings.json');ids=['HI'+str(i) for i in range(1,8)];need(fs['research_only'] and fs['original_agenda_section']=='61' and [x['id'] for x in fs['rows']]==ids,'Findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualification/anchor')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][6]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'Analyst and exercise boundaries')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 need(dec['recorded_on']=='2026-11-04','Decision record date')
 pr=read(D/'process.json');positive=['research_only', 'scope_narrowed_to_readable_published_framework', 'industry_owned_not_statutory_government_body', 'general_matching_not_Hort_entitlement_or_cash', 'company_signature_claim_not_original_execution_verified', 'performance_requirements_not_completed_reviews_or_outcomes', 'political_restriction_scope_explicitly_uninspected', 'blank_browser_and_stub_screenshots_not_PDF_review', 'temporary_browser_tab_closed', 'inherited_URL_and_ABCB_domain_stops_preserved'];negative=['original_SFA_terms_or_signature_verified', 'original_declaration_or_matching_formula_verified', 'actual_transfers_compliance_or_outcomes_verified', 'source_visual_review_completed', 'canonical_application'];need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process boundary '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['opened_primary_sources']==5 and sl['substantive_primary_sources_read']==2 and sl['reader_technical_errors']==[] and len(sl['failed_source_requests'])==3 and sl['metadata_only_uninspectable_sources']==2,'Coverage')
 for k in ['new_access_denials','capture_attempts','successful_captures','failed_captures','visual_pages','source_bytes_saved','accidental_duplicate_technical_requests','denied_source_retries','previously_stopped_direct_requests','previously_stopped_domains_requested']:need(sl[k]==0,'Attempt count '+k)
 need(sl['technical_failed_request_attempts']==1 and sl['web_PDF_screenshot_requests']==2 and sl['browser_viewport_screenshot_requests']==1 and sl['screenshot_attempts']==3 and sl['browser_tabs_created']==sl['browser_tabs_closed']==sl['blank_browser_viewports_observed']==1,'Failed visual scope and cleanup')
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions','applicant_only_documents_accessed']:need(sl[k] is False,'Restriction '+k)
 ts=fs['temporal_scope'];need(ts['observed_on']=='2026-11-04' and ts['company_SFA_signature_date_claim']=='2024-12-03' and ts['company_SFA_application_date_claim']=='2025-01-01' and not ts['original_execution_legal_effect_or_current_validity_verified'] and not ts['full_historical_or_latest_rule_chain_verified'],'Temporal limits')
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');newurls=[x['url'] for x in sl['failed_source_requests']]
 need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(len(nxt['do_not_blindly_retry'])==55 and nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry']+newurls and nxt['new_stopped_sources']==sl['failed_source_requests'] and nxt['inherited_stops_preserved'],'Exact inherited/new primary URL stops')
 need(nxt['stopped_url_aliases']==oldnext.get('stopped_url_aliases',[])+sl['stopped_url_aliases'] and len(sl['stopped_url_aliases'])==1,'Equivalent declaration alias')
 need(nxt['do_not_access_domains']==oldnext['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Domain stop preserved')
 need(not set(oldnext['do_not_blindly_retry']).intersection({x['url'] for x in ss}) and not any('abcb.gov.au' in x['url'] for x in ss),'Inherited/domain targets untouched')
 for k in ['preserved_PLMSP_inspection_gap_ref','preserved_CPTPP_gaps_ref','preserved_ADB_gaps_ref','preserved_NAJP_gaps_ref','preserved_RQ_gaps_ref','preserved_Foreign_Arrangements_gaps_ref','preserved_ARC_gaps_ref','preserved_TEQSA_gaps_ref','preserved_BMM_gaps_ref','preserved_NZ_apples_gaps_ref']:verify(nxt[k])
 need('Hort funding study' in nxt['restricted_surface'] and 'Public HTML and unsuccessful' in nxt['applicant_only_access_boundary'],'Scope')
 hv=read(R/'power-map/handover-overnight-v79.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==2901 and hv['local_links_checked']==522,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {u for s in ss for u in [s['url'],s.get('resolved_url')] if u},'Citation '+t)
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'prior_safe_receipt_reproduced':prior==read(P/'verification.json'),'opened_primary_targets':5,'substantive_primary_sources_read':2,'manual_locators':9,'selected_PDF_text_pages':0,'queries':5,'captures_attempted':0,'captured_primary_sources':0,'failed_captures':0,'source_hashes':0,'fresh_extractions':0,'screenshot_attempts':3,'web_PDF_screenshot_requests':2,'blank_browser_viewport_screenshots':1,'visual_PDF_pages':0,'technical_failed_request_attempts':1,'metadata_only_uninspectable_sources':2,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':7,'handover_links_rechecked':522,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'limits':['Scoped inventory, not whole workspace/live database.','Narrowed DAFF/company published framework, not original SFA/declaration terms, execution, legal status, particular matching or cash.','Performance/political restrictions not actual review/compliance/outcomes. Three source targets uninspectable; zero PDF visual pages, web stubs and blank browser viewport only. Temporary tab closed.','Reference-only, no source bytes/hash/archive, extraction or saved screenshot. No new access denial or stopped-route request.','Mode2 assistant acceptance, not individual user/independent review;52inheritedURLstops and ABCB domain preserved plus three primary targets and equivalent declaration alias.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
