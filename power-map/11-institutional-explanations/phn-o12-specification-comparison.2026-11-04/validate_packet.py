"""Scoped integrity and evidence-boundary checks, not a live-source or legal audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'phn-commissioning-contract-indicators.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2974,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_phn_comparison_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={x['id'] for x in ss};need(len(ss)==len(sids)==3 and sum(x['substantive_content_read'] for x in ss)==2,'Source coverage')
 for x in ss:need(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Reference evidence')
 need(next(x for x in ss if x['id']=='spec2018')['PDF_pages_reported_by_reader']==71 and next(x for x in ss if x['id']=='spec2025')['PDF_pages_reported_by_reader']==56,'PDF metadata')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==8 and aa['visual_review']==[],'Anchors');pagekeys=set()
 for x in aa['manual_rows']:
  need(x['source_id'] in sids and x['locator'] and x['analyst_observation'] and not x['source_hash_bound'],'Locator')
  for pg in x['pdf_pages']:need(x['source_id'] in ['spec2018','spec2025'] and 1<=pg<=next(s['PDF_pages_reported_by_reader'] for s in ss if s['id']==x['source_id']),'PDF page');pagekeys.add((x['source_id'],pg))
 need(len(pagekeys)==8,'Selected pages')
 fs=read(D/'findings.json');ids=['OC'+str(i) for i in range(1,7)];need(fs['research_only'] and fs['original_agenda_section']=='62' and fs['cross_reference_agenda_sections']==['3'] and [x['id'] for x in fs['rows']]==ids,'Findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualification/anchor')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][5]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'Stage boundaries')
 need(len(fs['comparison'])==8 and len({x['field'] for x in fs['comparison']})==8,'Comparison fields')
 for x in fs['comparison']:need(x['2018'] and x['2025'] and x['disposition'] and set(x['anchor_ids'])<=aids,'Comparison evidence')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 need(dec['recorded_on']=='2026-11-04','Decision record date')
 pr=read(D/'process.json');positive=['research_only', 'original_editions_separately_verified', 'text_addition_not_assumed_population_expansion', 'continuities_and_changes_recorded', 'count_ratio_coexistence_not_new_edit', 'reporting_application_not_executed_variation', 'each_requested_target_preflight_checked', 'inherited_URL_alias_domain_stops_preserved'];negative=['complete_document_diff_performed', 'actual_cohorts_or_scores_verified', 'contract_payment_or_outcome_verified', 'source_visual_review_completed', 'canonical_application'];need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['opened_primary_sources']==3 and sl['substantive_primary_sources_read']==2 and sl['metadata_only_targets']==1 and sl['reader_technical_errors']==sl['failed_source_requests']==[],'Coverage')
 for k in ['technical_failed_request_attempts','accidental_duplicate_technical_requests','capture_attempts','successful_captures','failed_captures','visual_pages','source_bytes_saved','denied_source_retries','previously_stopped_direct_requests','previously_stopped_domains_requested','screenshot_attempts','new_access_denials','HTTP403_denied_requests']:need(sl[k]==0,'Attempts '+k)
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions','applicant_only_documents_accessed']:need(sl[k] is False,'Restriction '+k)
 br=sl['browser'];need(br['temporary_tabs_created']==br['temporary_tabs_closed']==1 and br['download_clicks']==br['browser_PDF_views']==br['screenshots']==br['source_bytes_saved']==0,'Read-only browser cleanup')
 ts=fs['temporal_scope'];need(ts['older_effective']=='2018-09-01' and ts['newer_effective']=='2024-09-01' and ts['newer_stated_report_application']=='2021-22' and not ts['original_publication_timestamps_verified'] and not ts['executed_contract_variation_or_actual_population_change_verified'],'Temporal limits')
 cc=fs['comparison_checks'];yes=['core_formula_same_in_selected_entries','count_criterion_present_in_both','annual_reporting_in_both','initial_output_only_qualification_in_both','explicit_active_lifecycle_definition_added','outcome_theme_changed'];need(len(cc)==10 and all(v is (k in yes) for k,v in cc.items()),'Comparison boundaries')
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(len(nxt['do_not_blindly_retry'])==60 and nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry'] and nxt['new_stopped_sources']==[] and nxt['inherited_stops_preserved'],'Exact stops')
 need(nxt['stopped_url_aliases']==oldnext['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==1,'Alias')
 need(nxt['do_not_access_domains']==oldnext['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Domain')
 prior_stops=set(oldnext['do_not_blindly_retry'])|{x['equivalent_resolved_url'] for x in oldnext['stopped_url_aliases']}
 need(not prior_stops.intersection({x['url'] for x in ss}) and not any('abcb.gov.au' in x['url'] for x in ss),'Inherited stops untouched')
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==60 and pf['domain_stops_checked']==['abcb.gov.au'] and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in oldnext['stopped_url_aliases']] and pf['new_failures']==[],'Preflight input')
 ops=pf['source_operations'];need(len(ops)==5 and {x['url'] for x in ops}=={x['url'] for x in ss},'Preflight coverage')
 for x in ops:need(x['preflight_passed'] and x['url'] not in prior_stops and not any(x['url'].split('/')[2]==d or x['url'].split('/')[2].endswith('.'+d) for d in pf['domain_stops_checked']),'Guarded target')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need('PHN comparison' in nxt['restricted_surface'] and 'Public HTML/PDF' in nxt['applicant_only_access_boundary'],'Scope')
 hv=read(R/'power-map/handover-overnight-v84.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==2971 and hv['local_links_checked']==562,'Handover receipt')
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
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'prior_safe_receipt_reproduced':prior==read(P/'verification.json'),'opened_primary_targets':3,'substantive_primary_sources_read':2,'metadata_only_targets':1,'manual_locators':8,'comparison_fields':8,'selected_PDF_text_source_page_pairs':len(pagekeys),'queries':4,'source_operations_preflight_checked':len(ops),'captured_primary_sources':0,'source_hashes':0,'visual_PDF_pages':0,'new_access_denials':0,'technical_failed_request_attempts':0,'accidental_duplicate_technical_requests':0,'new_stopped_primary_targets':0,'denied_source_retries':0,'accepted_bounded_findings':6,'handover_links_rechecked':562,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'limits':['Scoped inventory, not whole workspace/live database.','Manual O12/version comparison, not complete-document or byte diff.','Text addition not proven operational population change; count/ratio coexist in both editions, actual scoring/weights unresolved.','Later reporting application not signed contract variation, payment, compliance or patient effect.','All 60 stops/alias/domain preserved; five source operations preflight checked, none failed. Browser source-navigation tab closed.','Reference-only selected text, no bytes/hash/archive or visual PDF review; assistant mode2 acceptance, not user/independent review.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
