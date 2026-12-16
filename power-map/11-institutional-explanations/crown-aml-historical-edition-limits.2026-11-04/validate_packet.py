"""Scoped integrity and evidence-boundary checks, not a live-source or legal audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'austrac-crown-proposal-order-payment.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2946,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_crown_historical_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={x['id'] for x in ss};need(len(ss)==len(sids)==7 and sum(x['substantive_content_read'] for x in ss)==1,'Source coverage')
 for x in ss:need(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Reference evidence')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==9 and aa['visual_review']==[],'Anchors')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['analyst_observation'] and not x['source_hash_bound'] and x['pdf_pages']==[],'Locator')
 fs=read(D/'findings.json');ids=['CH'+str(i) for i in range(1,8)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['11'] and [x['id'] for x in fs['rows']]==ids,'Findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualification/anchor')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][6]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'Stage boundaries')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 need(dec['recorded_on']=='2026-11-04','Decision record date')
 pr=read(D/'process.json');positive=['research_only', 'intermediate_Act_edition_not_full_temporal_chain', 'programme_and_legislative_Rules_separated', 'civil_power_debt_and_receipt_separated', 'later_Rules_metadata_not_retroactive_text', 'technical_duplicate_disclosed', 'inherited_URL_alias_domain_stops_preserved'];negative=['full_historical_Act_Rules_chain_verified', 'judgment_date_law_verified', 'actual_payment_or_completed_remediation_verified', 'fresh_judgment_body_read', 'source_visual_review_completed', 'canonical_application'];need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==10 and sl['opened_primary_sources']==7 and sl['substantive_primary_sources_read']==1 and sl['metadata_only_targets']==2,'Coverage')
 need(len(sl['failed_source_requests'])==4 and sl['reader_technical_errors']==sl['failed_source_requests'] and sum(x['attempts'] for x in sl['failed_source_requests'])==sl['technical_failed_request_attempts']==5 and sl['accidental_duplicate_technical_requests']==1,'Honest technical attempts')
 for k in ['capture_attempts','successful_captures','failed_captures','visual_pages','source_bytes_saved','denied_source_retries','previously_stopped_direct_requests','previously_stopped_domains_requested','screenshot_attempts','new_access_denials','HTTP403_denied_requests']:need(sl[k]==0,'Attempts '+k)
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions','applicant_only_documents_accessed']:need(sl[k] is False,'Restriction '+k)
 ts=fs['temporal_scope'];need(ts['verified_Act_compilation']=='C2019C00011' and ts['compilation_date']=='2018-12-20' and ts['metadata_effective_end']=='2020-01-31' and ts['registered']=='2019-01-07','Verified interval')
 need(ts['Rules_metadata_version']=='F2022C00715' and ts['Rules_metadata_date']>ts['inherited_conduct_end'] and not ts['full_historical_Act_Rules_chain_verified'] and not ts['judgment_date_law_verified'] and not ts['operative_Rules_chapters_read'],'Temporal incompleteness')
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(len(nxt['do_not_blindly_retry'])==60 and nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry']+[x['url'] for x in sl['failed_source_requests']] and nxt['new_stopped_sources']==sl['failed_source_requests'] and nxt['inherited_stops_preserved'],'Exact stops')
 need(nxt['stopped_url_aliases']==oldnext['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==1,'Alias')
 need(nxt['do_not_access_domains']==oldnext['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Domain')
 prior_stops=set(oldnext['do_not_blindly_retry'])|{x['equivalent_resolved_url'] for x in oldnext['stopped_url_aliases']}
 need(not prior_stops.intersection({x['url'] for x in ss}) and not any('abcb.gov.au' in x['url'] for x in ss),'Inherited stops untouched')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need('Crown historical study' in nxt['restricted_surface'] and 'Public HTML/PDF' in nxt['applicant_only_access_boundary'],'Scope')
 hv=read(R/'power-map/handover-overnight-v82.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==2943 and hv['local_links_checked']==546,'Handover receipt')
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
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'prior_safe_receipt_reproduced':prior==read(P/'verification.json'),'opened_primary_targets':7,'substantive_primary_sources_read':1,'metadata_only_targets':2,'manual_locators':9,'selected_PDF_text_source_page_pairs':0,'queries':10,'captured_primary_sources':0,'source_hashes':0,'visual_PDF_pages':0,'new_access_denials':0,'technical_failed_request_attempts':5,'accidental_duplicate_technical_requests':1,'new_stopped_primary_targets':4,'denied_source_retries':0,'accepted_bounded_findings':7,'handover_links_rechecked':546,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'limits':['Scoped inventory, not whole workspace/live database.','Intermediate2018Act independently read; full2016–2023Act/Rules chain and judgment-date law remain unresolved.','Later Rules metadata not operative historical chapter text; no actual payment/completed remediation or fresh judgment body.','Four technical targets stopped, five failed attempts including one inadvertent duplicate; no HTTP denial established.','Reference-only text; no source bytes/hash/archive or visual review. Assistant mode2 acceptance, not user/independent review.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
