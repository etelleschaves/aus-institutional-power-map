"""Scoped integrity and evidence-boundary checks, not a live-source or legal audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'najp-state-provider-funding.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2820,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_rq_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={x['id'] for x in ss};need(len(ss)==len(sids)==2 and sum(x['substantive_content_read'] for x in ss)==1,'Source coverage')
 for x in ss:need(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Reference evidence')
 need(next(x for x in ss if x['id']=='annual-report')['PDF_pages_reported_by_reader']==49 and next(x for x in ss if x['id']=='act-target')['evidence_status']=='tool_target_inaccessible_no_HTTP_status','Source status')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==8 and aa['visual_review']==[],'Anchors');pagekeys=set()
 for x in aa['manual_rows']:
  need(x['source_id'] in sids and x['locator'] and x['analyst_observation'] and not x['source_hash_bound'],'Reference locator')
  for pg in x['pdf_pages']:need(x['source_id']=='annual-report' and 1<=pg<=49,'PDF page');pagekeys.add(pg)
 need(pagekeys=={33,35,36,43,47,48},'Selected report page scope')
 fs=read(D/'findings.json');ids=['RQ'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='34' and [x['id'] for x in fs['rows']]==ids,'Findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualification/anchor')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][7]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'Analyst and exercise boundaries')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 need(dec['recorded_on']=='2026-11-04','Decision record date')
 pr=read(D/'process.json');positive=['research_only', 'statutory_description_explicitly_attributed_to_report', 'income_not_individual_cash_transfer', 'received_wording_and_recognition_preserved', 'aggregate_cash_not_exact_tax_instalments', 'wagering_grants_tax_channels_separated', 'financial_audit_not_every_transaction_or_outcome', 'Act_failure_no_HTTP_status_not_assumed_denial', 'inherited_stops_and_gaps_preserved'];negative=['independent_statutory_text_verified', 'actual_individual_cash_settlement_verified', 'complete_reconciliation_or_breach_verified', 'political_or_causal_outcome_verified', 'source_visual_review_completed', 'canonical_application'];need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process boundary '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['opened_primary_sources']==2 and sl['substantive_primary_sources_read']==1 and sl['reader_technical_errors']==[] and len(sl['failed_source_requests'])==1,'Coverage')
 for k,n in {'new_access_denials':0,'technical_failed_request_attempts':1,'capture_attempts':0,'successful_captures':0,'failed_captures':0,'screenshot_attempts':0,'visual_pages':0,'source_bytes_saved':0,'accidental_duplicate_technical_requests':0,'denied_source_retries':0,'previously_stopped_direct_requests':0}.items():need(sl[k]==n,'Attempt count '+k)
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions','applicant_only_documents_accessed']:need(sl[k] is False,'Restriction '+k)
 ts=fs['temporal_scope'];need(ts['observed_on']=='2026-11-04' and ts['reporting_year_end']=='2026-06-30' and not ts['full_historical_or_latest_rule_chain_verified'],'Temporal limits')
 vals=fs['reported_amounts_AUD_thousands'];need(vals=={'betting_tax_income_2026':262412,'betting_tax_income_2025_comparative':243725,'aggregate_grants_contributions_cash_2026':255909,'wagering_income_2026':122944,'grants_other_contributions_income_2026':1664},'Amount/unit transcription')
 need(vals['betting_tax_income_2026']/1000==262.412 and vals['aggregate_grants_contributions_cash_2026']/1000==255.909 and 'different' in fs['rows'][3]['qualification'].lower(),'Units and distinct aggregate bases')
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');newurl=next(x['url'] for x in ss if x['id']=='act-target')
 need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(len(nxt['do_not_blindly_retry'])==47 and nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry']+[newurl] and nxt['new_stopped_sources']==sl['failed_source_requests'] and nxt['inherited_stops_preserved'],'Inherited stops plus exact new target')
 need(not set(oldnext['do_not_blindly_retry']).intersection({x['url'] for x in ss}),'Inherited stopped targets untouched')
 for k in ['preserved_PLMSP_inspection_gap_ref','preserved_CPTPP_gaps_ref','preserved_ADB_gaps_ref','preserved_NAJP_gaps_ref']:verify(nxt[k])
 need('this RQ report study' in nxt['restricted_surface'] and 'One public annual-report PDF' in nxt['applicant_only_access_boundary'],'Scope')
 hv=read(R/'power-map/handover-overnight-v73.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==2817 and hv['local_links_checked']==475,'Handover receipt')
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
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'prior_safe_receipt_reproduced':prior==read(P/'verification.json'),'opened_primary_targets':2,'substantive_primary_sources_read':1,'manual_locators':8,'selected_PDF_text_pages':len(pagekeys),'queries':4,'captures_attempted':0,'captured_primary_sources':0,'failed_captures':0,'source_hashes':0,'fresh_extractions':0,'screenshot_attempts':0,'visual_PDF_pages':0,'technical_failed_request_attempts':1,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':8,'handover_links_rechecked':475,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'limits':['Scoped inventory, not whole workspace/live database.','Attributed annual-report mechanism and accounting observations; original Act target uninspectable with no HTTP status.','Income, received wording and aggregate cash are not an exact instalment reconciliation or independently verified bank settlement.','Financial audit does not establish every statutory/transactional/outcome claim. Reference-only, no bytes/hash/archive or visual review.','Mode 2 assistant acceptance, not individual user or independent review; all inherited gaps/stops preserved.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
