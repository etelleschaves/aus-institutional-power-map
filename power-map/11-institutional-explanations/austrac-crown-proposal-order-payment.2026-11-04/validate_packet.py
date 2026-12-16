"""Scoped integrity and evidence-boundary checks, not a live-source or legal audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'newcastle-access-revocation-deeming.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2932,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_crown_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={x['id'] for x in ss};need(len(ss)==len(sids)==5 and all(x['substantive_content_read'] for x in ss),'Source coverage')
 for x in ss:need(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Reference evidence')
 need(next(x for x in ss if x['id']=='annual2026')['PDF_pages_reported_by_reader']==184,'PDF metadata')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==10 and aa['visual_review']==[],'Anchors');pagekeys=set()
 for x in aa['manual_rows']:
  need(x['source_id'] in sids and x['locator'] and x['analyst_observation'] and not x['source_hash_bound'],'Locator')
  for pg in x['pdf_pages']:need(x['source_id']=='annual2026' and 1<=pg<=184,'PDF page');pagekeys.add((x['source_id'],pg))
 need(len(pagekeys)==7,'Selected pages')
 fs=read(D/'findings.json');ids=['CR'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['11'] and [x['id'] for x in fs['rows']]==ids,'Findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualification/anchor')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][7]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'Stage boundaries')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 need(dec['recorded_on']=='2026-11-04','Decision record date')
 pr=read(D/'process.json');positive=['research_only', 'proposal_order_payment_remediation_separated', 'named_respondent_capacities_preserved', 'civil_not_criminal_boundary', 'combined_instalments_and_separate_costs_checked', 'interest_default_and_variation_conditions_preserved', 'aggregate_receipts_not_Crown_mapping', 'inherited_URL_alias_and_domain_stops_preserved'];negative=['Crown_payment_settlement_verified', 'independent_remediation_outcome_verified', 'historical_Act_Rules_verified', 'source_visual_review_completed', 'canonical_application'];need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==6 and sl['opened_primary_sources']==sl['substantive_primary_sources_read']==5 and sl['navigation_only_targets']==0 and sl['reader_technical_errors']==[] and sl['failed_source_requests']==[],'Coverage')
 for k in ['technical_failed_request_attempts','capture_attempts','successful_captures','failed_captures','visual_pages','source_bytes_saved','accidental_duplicate_technical_requests','denied_source_retries','previously_stopped_direct_requests','previously_stopped_domains_requested','screenshot_attempts','new_access_denials','HTTP403_denied_requests']:need(sl[k]==0,'Attempts '+k)
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions','applicant_only_documents_accessed']:need(sl[k] is False,'Restriction '+k)
 ts=fs['temporal_scope'];need(ts['order_date']=='2023-07-11' and ts['judgment_entry_date'] is None and not ts['historical_Act_independently_read'] and not ts['later_appeal_variation_or_current_status_verified'],'Temporal scope')
 c=fs['amount_checks'];need(c['penalties_millions']==[300,150] and c['combined_instalments_millions']==[125,125,200] and sum(c['penalties_millions'])==sum(c['combined_instalments_millions'])==450 and c['separate_costs_millions']==3.4,'Order amounts')
 need(c['penalty_payee']=='Commonwealth of Australia' and c['costs_payee']=='applicant' and not c['actual_Crown_payments_verified'] and not c['annual_figures_Crown_attributed'],'Money stages')
 need(c['annual2026_court_fines_thousands']==200045 and c['annual2026_fees_fines_cash_thousands']==200463,'Aggregate figures and units')
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(len(nxt['do_not_blindly_retry'])==56 and nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry'] and nxt['new_stopped_sources']==[] and nxt['inherited_stops_preserved'],'Exact stops')
 need(nxt['stopped_url_aliases']==oldnext['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==1,'Alias')
 need(nxt['do_not_access_domains']==oldnext['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Domain')
 prior_stops=set(oldnext['do_not_blindly_retry'])|{x['equivalent_resolved_url'] for x in oldnext['stopped_url_aliases']}
 need(not prior_stops.intersection({x['url'] for x in ss}) and not any('abcb.gov.au' in x['url'] for x in ss),'Stopped sources untouched')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need('Crown study' in nxt['restricted_surface'] and 'Public HTML/PDF' in nxt['applicant_only_access_boundary'],'Scope')
 hv=read(R/'power-map/handover-overnight-v81.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==2929 and hv['local_links_checked']==538,'Handover receipt')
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
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'prior_safe_receipt_reproduced':prior==read(P/'verification.json'),'opened_primary_targets':5,'substantive_primary_sources_read':5,'manual_locators':10,'selected_PDF_text_source_page_pairs':len(pagekeys),'queries':6,'captured_primary_sources':0,'source_hashes':0,'visual_PDF_pages':0,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':8,'handover_links_rechecked':538,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'limits':['Scoped inventory, not whole workspace/live database.','Primary published Court disposition, not sealed entry/service, later appeal/variation/default or Crown-specific receipt.','Annual aggregate reported receipts do not identify Crown; no completed-remediation/causal inference.','Selected reference-only text; no source bytes/hash/archive or visual review. Historical Act/Rules editions not independently read.','Assistant mode2 acceptance, not individual user/independent review. All56primary stops, alias/domain and inherited gaps preserved.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
