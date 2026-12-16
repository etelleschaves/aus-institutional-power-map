"""Scoped preservation, source-attempt and historical-evidence boundary checks."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'esafety-x-reporting-review-consent-penalty.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3142,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_esafety_law_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(ss)==len(urls)==len(sids)==4,'Four targets')
 need(sum(x['metadata_read'] for x in ss)==1 and all(not x['substantive_legislative_text_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Metadata only')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==5 and aa['visual_review']==[],'Five locators')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and x['pdf_pages']==[] and not x['source_hash_bound'],'Locator limits')
 fs=read(D/'findings.json');ids=['HL'+str(i) for i in range(1,6)];need(fs['research_only'] and fs['original_agenda_section']=='3' and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 verify(fs['agenda_ref']);verify(fs['predecessor_findings_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'Historical verification not inferred')
 t=fs['temporal_scope'];need(t=={'case_notice':'2023-02-22','case_response_deadline':'2023-03-29','case_contravention_end':'2023-05-05','read_original_version_start':'2021-07-23','read_original_version_end':'2022-01-22','original_version_covers_case_dates':False},'Original range excludes case dates')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','title_status_separated_from_version_applicability','metadata_shell_separated_from_legal_text','Court_account_separated_from_independent_historic_law','failed_sources_stopped','payment_and_outcomes_separated'];negative=['historical_law_verified','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==9 and sl['query_calls']==4 and sl['unique_opened_primary_targets']==sl['guarded_source_operations']==4 and sl['metadata_shell_records_read']==1 and sl['substantive_legislative_text_records_read']==0,'Coverage')
 fails=sl['failed_source_requests'];need(len(fails)==3 and len({x['url'] for x in fails})==3 and sl['technical_failed_request_attempts']==3 and all(x['attempts']==1 and x['outcome']=='technical_unavailable_stopped_without_retry' for x in fails),'Three failures no retry')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+[x['url'] for x in fails] and len(nxt['do_not_blindly_retry'])==77 and nxt['new_stopped_sources']==fails,'Stop inheritance')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==74 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[x['url'] for x in fails],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==4 and {x['url'] for x in ops}==urls and len({x['url'] for x in ops})==4,'No repeated targets')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==(74 if i<2 else 76),'Guarded request')
 hv=read(R/'power-map/handover-overnight-v96.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3139 and hv['local_links_checked']==658,'H96 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H96 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':4,'source_operations_preflight_checked':4,'metadata_shell_records_read':1,'substantive_legislative_text_records_read':0,'historical_law_verified':False,'manual_locators':5,'queries':9,'new_access_denials':0,'technical_failed_request_attempts':3,'failed_requests_repeated':0,'new_stopped_primary_targets':3,'retained_total_stopped_primary_targets':77,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':5,'handover_links_rechecked':658,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','One original Act metadata shell; no Act/BOSE provision bodies or applicable2023edition verified.','Three technical errors without HTTP status, stopped without recovery.','Reference-only metadata/errors, no bytes/hash/archive/download/extraction/visual review.','Mode2 assistant source-limit acceptance, not positive legal validation or individual user/independent review. Prior Court-described authority, payment and outcome gaps unchanged.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
