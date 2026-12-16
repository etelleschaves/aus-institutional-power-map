"""Validate scoped preservation, review attribution and evidence limits; no live source audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'food-relief-recipient-public-search.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2697,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_ancp_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={s['id'] for s in ss};need(len(ss)==len(sids)==7,'Sources')
 for s in ss:need(s['evidence_status'] in ['reference_only_primary_web_reader','technical_HTTP_502'] and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Reference evidence')
 aa=read(D/'anchors.json');need(len(aa['manual_rows'])==14 and aa['visual_review']==[],'Anchors');aids={a['id'] for a in aa['manual_rows']};pagekeys=set()
 for a in aa['manual_rows']:
  need(a['source_id'] in sids and a['locator'] and a['analyst_observation'] and not a['source_hash_bound'],'Anchor attribution')
  for p in a['pdf_pages']:
   need(1<=p<=next(s['PDF_pages_reported_by_reader'] for s in ss if s['id']==a['source_id']),'Page range');pagekeys.add((a['source_id'],p))
 fs=read(D/'findings.json');ids=['ANCP'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='54' and fs['bounded_question'] and [f['id'] for f in fs['rows']]==ids,'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=aids,'Finding qualification/reference')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][8]['claim_type']=='analyst_recommendation','Recommendation attribution')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 pr=read(D/'process.json');positive=['research_only', 'distinct_original_agenda_case', 'accreditation_eligibility_award_separated', 'published_formula_conditions_preserved', 'match_denominator_and_tranche_separated', 'policy_date_not_historical_applicability', 'named_listing_not_instrument_or_identity', 'refresh_not_completed_change', 'technical_502_not_access_denial', 'inherited_stops_preserved']
 need(set(pr)==set(positive+['actual_instrument_verified','actual_grant_payment_verified','actual_outcomes_verified','source_visual_review_completed','canonical_application']),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process boundary '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==1 and sl['opened_primary_sources']==7 and sl['substantive_primary_sources_read']==6 and len(sl['reader_technical_errors'])==1 and len(sl['failed_source_requests'])==1,'Coverage')
 need(sum(x['substantive_content_read'] for x in ss)==6 and len([x for x in ss if x['evidence_status']=='technical_HTTP_502'])==1,'Readable/access status')
 need(sl['new_access_denials']==0 and sl['technical_failed_request_attempts']==1 and sl['failed_source_requests'][0]['attempts']==1 and sl['failed_source_requests'][0]['status']=='HTTP 502 Bad Gateway','Technical failure recorded')
 for k in ['capture_attempts','successful_captures','failed_captures','screenshot_attempts','visual_pages','source_bytes_saved','accidental_duplicate_technical_requests','denied_source_retries','previously_stopped_direct_requests']:need(sl[k]==0,'No attempt '+k)
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions','applicant_only_documents_accessed']:need(sl[k] is False,'Restriction '+k)
 rr=fs['named_observation'];need(rr['source_label']=='Caritas Australia' and rr['listed_tier']=='Full accreditation' and rr['canonical_id'] is None and all(rr[k] is False for k in ['independent_corporate_identity_verified','original_decision_or_validity_verified','actual_grant_amount_verified']),'Named status boundary')
 pp=fs['published_policy_parameters'];need(pp['PDF_date_label']=='March 2024' and pp['PDF_footer_version']=='1.0' and pp['ordinary_tranches_percent']==[80,20] and pp['NGO_match_per_DFAT_5_dollars']==1 and not pp['historical_applicability_or_complete_amendments_verified'],'Policy boundaries')
 need(all(v is False for v in fs['stage_boundaries'].values()),'Unverified stages')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(len(nxt['do_not_blindly_retry'])==44 and nxt['inherited_stops_preserved'] and set(read(P/'next-step.json')['do_not_blindly_retry'])<=set(nxt['do_not_blindly_retry']),'Stops preserved')
 need(len(nxt['new_stopped_sources'])==1 and {x['url'] for x in nxt['new_stopped_sources']}=={x['url'] for x in sl['failed_source_requests']},'New stops')
 need(not set(read(P/'next-step.json')['do_not_blindly_retry']).intersection({s['url'] for s in ss}),'Inherited targets untouched')
 hd=R/'power-map/handover-overnight-v66.2026-11-03';hv=read(hd/'verification.json');need(hv['ok'] and hv['protected_files_checked']==2694 and hv['local_links_checked']==426,'Handover receipt')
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
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'prior_safe_receipts_reproduced':prior==read(P/'verification.json'),'opened_primary_targets':7,'substantive_primary_sources_read':6,'manual_locators':14,'selected_PDF_text_pages':len(pagekeys),'queries':1,'captures_attempted':0,'captured_primary_sources':0,'source_hashes':0,'fresh_extractions':0,'screenshot_attempts':0,'visual_PDF_pages':0,'technical_failed_request_attempts':1,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':9,'handover_links_rechecked':426,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'limits':['Scoped inventory, not whole workspace/live database.','Current policy/status text with March 2024 PDF label; not complete historical applicability, source-byte or visual verification.','Accreditation label and policy conditions do not establish original authority, NGO identity, RDE, contracts, grants, approval, payment, compliance or outcomes.','Mode 2 assistant acceptance, not individual user or independent review.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
