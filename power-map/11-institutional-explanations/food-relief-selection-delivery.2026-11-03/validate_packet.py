"""Validate scoped preservation, review attribution and evidence limits; no live source audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'vma-adoption-public-search.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2672,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_food_relief_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={s['id'] for s in ss};need(len(ss)==len(sids)==5,'Sources')
 for s in ss:need(s['evidence_status']=='reference_only_primary_web_reader' and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Reference evidence')
 aa=read(D/'anchors.json');need(len(aa['manual_rows'])==13 and aa['visual_review']==[],'Anchors');aids={a['id'] for a in aa['manual_rows']};pagekeys=set()
 for a in aa['manual_rows']:
  need(a['source_id'] in sids and a['locator'] and a['analyst_observation'] and not a['source_hash_bound'],'Anchor attribution')
  for p in a['pdf_pages']:
   need(1<=p<=next(s['PDF_pages_reported_by_reader'] for s in ss if s['id']==a['source_id']),'Page range');pagekeys.add((a['source_id'],p))
 fs=read(D/'findings.json');ids=['FR'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='39' and fs['bounded_question'] and [f['id'] for f in fs['rows']]==ids,'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=aids,'Finding qualification/reference')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][7]['claim_type']=='analyst_recommendation','Recommendation attribution')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 pr=read(D/'process.json');positive=['research_only', 'original_agenda_case_distinct', 'policy_selection_delivery_roles_separated', 'delegate_capacities_not_merged', 'requirements_not_actual_compliance', 'funding_period_and_scope_limits_preserved', 'provider_labels_not_legal_identity', 'award_agreement_payment_outcome_separated', 'inherited_stops_preserved']
 need(set(pr)==set(positive+['actual_instruments_verified','actual_payment_verified','causal_outcomes_verified','source_visual_review_completed','canonical_application']),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process boundary '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['opened_primary_sources']==5 and sl['substantive_primary_sources_read']==5 and sl['reader_technical_errors']==[] and sl['failed_source_requests']==[],'Coverage')
 need(sum(x['substantive_content_read'] for x in ss)==5,'Readable sources')
 for k in ['new_access_denials','capture_attempts','successful_captures','failed_captures','screenshot_attempts','visual_pages','source_bytes_saved','technical_failed_request_attempts','accidental_duplicate_technical_requests','denied_source_retries','previously_stopped_direct_requests']:need(sl[k]==0,'No attempt '+k)
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions','applicant_only_documents_accessed']:need(sl[k] is False,'Restriction '+k)
 need(sl['queries'][0].startswith('site.dss.gov.au ') and sl['first_query_operator_limit'],'Query limit disclosed')
 need(len(fs['provider_observations'])==4 and all(x['canonical_id'] is None and not x['independent_legal_identity_verified'] and not x['individual_amount_verified'] and not x['actual_payment_verified'] for x in fs['provider_observations']),'Provider boundaries')
 scope=fs['unresolved_scope'];need(scope['advance_offer_AUD_million_up_to']==20.1 and scope['announcement_food_relief_AUD_million']==20.0 and scope['advance_offer_period']==['2025-07-01','2030-06-30'] and not scope['amount_period_variation_reconciled'] and not scope['additional_crisis_food_relief_only'],'Funding/period boundaries')
 need(fs['priority_subgraph']=='26.5 human services' and all(v is False for v in fs['stage_boundaries'].values()),'Unverified stages')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(len(nxt['do_not_blindly_retry'])==41 and nxt['inherited_stops_preserved'] and set(read(P/'next-step.json')['do_not_blindly_retry'])<=set(nxt['do_not_blindly_retry']),'Stops preserved')
 need(nxt['new_stopped_sources']==[] and set(nxt['do_not_blindly_retry'])==set(read(P/'next-step.json')['do_not_blindly_retry']),'No new stops; inherited exact')
 need(not set(read(P/'next-step.json')['do_not_blindly_retry']).intersection({s['url'] for s in ss}),'Inherited targets untouched')
 hd=R/'power-map/handover-overnight-v65.2026-11-03';hv=read(hd/'verification.json');need(hv['ok'] and hv['protected_files_checked']==2658 and hv['local_links_checked']==417,'Handover receipt')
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
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'prior_safe_receipts_reproduced':prior==read(P/'verification.json'),'opened_primary_targets':5,'substantive_primary_sources_read':5,'manual_locators':13,'selected_PDF_text_pages':len(pagekeys),'queries':4,'captures_attempted':0,'captured_primary_sources':0,'source_hashes':0,'fresh_extractions':0,'screenshot_attempts':0,'visual_PDF_pages':0,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':8,'handover_links_rechecked':417,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'limits':['Scoped inventory, not whole workspace/live database.','Current public text observations, not saved source bytes or visual checks.','Process/design, announced funding and provider labels are attributed; original legal authority, recipient instruments, payments, compliance and outcomes remain unverified.','Mode 2 assistant acceptance, not individual user or independent review.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
