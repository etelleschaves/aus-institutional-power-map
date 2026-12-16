"""Scoped integrity and evidence-boundary checks, not a live-source or legal audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'plmsp-contract-support-boundaries.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2764,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_cptpp_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={s['id'] for s in ss};need(len(ss)==len(sids)==7 and sum(s['substantive_content_read'] for s in ss)==3,'Source coverage')
 for s in ss:need(not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'No source bytes/archive')
 need(sum(x['readable_in_reader'] for x in ss)==6 and sum(x['used_for_findings'] for x in ss)==3,'Core versus navigation coverage')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==11 and aa['visual_review']==[],'Anchors');pagekeys=set()
 for x in aa['manual_rows']:
  need(x['source_id'] in sids and x['locator'] and x['analyst_observation'] and not x['source_hash_bound'],'Reference locator')
  for pg in x['pdf_pages']:
   need(x['source_id']=='cptpp-treaty' and pg in [2,4],'Selected treaty page');pagekeys.add(pg)
 need(pagekeys=={2,4},'PDF page scope')
 fs=read(D/'findings.json');ids=['CPR'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='57' and [x['id'] for x in fs['rows']]==ids,'Findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualification/anchor')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][7]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'Analyst and exercise boundaries')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 pr=read(D/'process.json');positive=['research_only', 'original_and_reproduced_text_distinguished', 'nonbinding_terms_not_treaty_amendment', 'consensus_exceptions_preserved', 'reported_endorsement_not_final_change', 'possible_secretariat_not_established_body', 'review_not_automatic_appeal_predicate', 'historical_scope_not_current_status', 'inherited_stops_and_PLMSP_gap_preserved'];negative=['complete_legal_framework_verified', 'actual_amendment_or_domestic_effect_verified', 'actual_secretariat_verified', 'causal_outcome_verified', 'source_visual_review_completed', 'canonical_application'];need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process boundary '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['opened_primary_sources']==7 and sl['readable_primary_targets']==6 and sl['substantive_primary_sources_read']==3,'Search coverage')
 for k,n in {'new_access_denials':0,'technical_failed_request_attempts':1,'capture_attempts':0,'successful_captures':0,'failed_captures':0,'screenshot_attempts':0,'visual_pages':0,'source_bytes_saved':0,'accidental_duplicate_technical_requests':0,'denied_source_retries':0,'previously_stopped_direct_requests':0}.items():need(sl[k]==n,'Attempt count '+k)
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions','applicant_only_documents_accessed']:need(sl[k] is False,'Restriction '+k)
 ts=fs['temporal_scope'];need(not ts['current_2026_status_claimed'] and not ts['standalone_original_chapter_27_inspected'] and ts['terms_endorsed_label']=='2023-11-15 PST' and ts['joint_statement_date']=='2024-11-28 PST','Temporal and original-source limits')
 nxt=read(D/'next-step.json');priorstops=read(P/'next-step.json')['do_not_blindly_retry'];newurl=next(x['url'] for x in ss if x['id']=='legacy-tpp-index')
 need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(len(nxt['do_not_blindly_retry'])==46 and set(nxt['do_not_blindly_retry'])==set(priorstops+[newurl]) and nxt['inherited_stops_preserved'],'Inherited stops plus new technical stop')
 need(len(nxt['new_stopped_sources'])==1 and nxt['new_stopped_sources']==sl['failed_source_requests'] and nxt['new_stopped_sources'][0]['url']==newurl,'New stopped request')
 need(not set(priorstops).intersection({s['url'] for s in ss}),'Inherited stopped targets untouched')
 verify(nxt['preserved_PLMSP_inspection_gap_ref']);need('this CPTPP historical study' in nxt['restricted_surface'] and 'Only public official pages' in nxt['applicant_only_access_boundary'],'Programme-specific scope')
 hv=read(R/'power-map/handover-overnight-v69.2026-11-03/verification.json');need(hv['ok'] and hv['protected_files_checked']==2761 and hv['local_links_checked']==447,'Handover receipt')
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
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'prior_safe_receipt_reproduced':prior==read(P/'verification.json'),'opened_primary_targets':7,'readable_primary_targets':6,'substantive_primary_sources_read':3,'manual_locators':11,'selected_PDF_text_pages':len(pagekeys),'queries':5,'captures_attempted':0,'captured_primary_sources':0,'failed_captures':0,'source_hashes':0,'fresh_extractions':0,'screenshot_attempts':0,'visual_PDF_pages':0,'technical_failed_request_attempts':1,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':8,'handover_links_rechecked':447,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'limits':['Scoped inventory, not whole workspace/live database.','Selected original incorporation text plus reproduced Chapter 27 excerpts; standalone original chapter and complete amendment history uninspected.','Historical procedure and reported 2024 endorsement, not latest status, formal amendment, domestic effect, secretariat or causal outcome.','Reference-only; no bytes/hash/archive, fresh extraction or visual review. Legacy index 502 stopped; PLMSP gap untouched.','Mode 2 assistant acceptance, not individual user or independent review.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
