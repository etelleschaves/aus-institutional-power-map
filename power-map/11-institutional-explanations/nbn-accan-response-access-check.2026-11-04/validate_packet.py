"""Scoped integrity and access-boundary checks, not substantive response verification."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'accan-nbn-funded-consumer-participation.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3086,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_nbnreply_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={x['id'] for x in ss};urls={x['url'] for x in ss};need(len(ss)==len(sids)==len(urls)==2,'Listing and failed target')
 for x in ss:need(not x['substantive_response_content_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Metadata/error evidence only')
 listing=next(x for x in ss if x['id']=='listing');target=next(x for x in ss if x['id']=='reply-target');need(listing['listing_date']=='2025-12-17' and not target['document_date_verified'],'Listing not document date')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==4 and aa['visual_review']==[],'Four metadata/error anchors')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and x['pdf_pages']==[] and not x['source_hash_bound'],'No response page inspection')
 fs=read(D/'findings.json');ids=['NR'+str(i) for i in range(1,5)];need(fs['research_only'] and fs['original_agenda_section']=='63' and fs['cross_reference_agenda_sections']==['11','12','25'] and [x['id'] for x in fs['rows']]==ids and fs['listing_date']=='2025-12-17','Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified anchor')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No substantive comparison/outcome inference')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Metadata/limit acceptance')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application/individual review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_sources_preflight_checked','inherited_stops_preserved','one_failed_request_stopped','equivalent_query_alias_recorded','listing_not_response_contents','later_search_snippets_not_substitute'];negative=['response_body_inspected','substantive_comparison_completed','adoption_payment_or_outcome_verified','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==1 and sl['query_calls']==1 and sl['unique_opened_primary_targets']==2 and sl['listing_pages_read']==1 and sl['response_bodies_read']==0 and sl['guarded_source_operations']==2,'Coverage')
 fails=sl['failed_source_requests'];need(len(fails)==1 and fails[0]['attempts']==sl['technical_failed_request_attempts']==1 and fails[0]['url']==target['url'] and fails[0]['outcome']=='technical_unavailable_stopped_without_retry','One stopped original')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next scope')
 need(nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry']+[target['url']] and len(nxt['do_not_blindly_retry'])==71 and nxt['new_stopped_sources']==fails and nxt['inherited_stops_preserved'],'Stop inheritance')
 aliases=nxt['new_stopped_aliases'];need(len(aliases)==1 and nxt['stopped_url_aliases']==oldnext['stopped_url_aliases']+aliases and len(nxt['stopped_url_aliases'])==2,'Prior and new equivalent aliases')
 al=aliases[0];need(al['requested_url']==target['url'] and al['equivalent_resolved_url']==target['tool_reported_equivalent_url']==fails[0]['tool_reported_equivalent_url'],'Equivalent query identity')
 p1,q1=target['url'].split('?');p2,q2=al['equivalent_resolved_url'].split('?');need(p1==p2 and sorted(q1.split('&'))==sorted(q2.split('&')) and q1!=q2,'Only query order differs')
 need(nxt['do_not_access_domains']==oldnext['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['new_independent_primary_leads_not_opened']==[],'No domain change or invented lead')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==70 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in oldnext['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[target['url']] and pf['new_stopped_aliases']==aliases and pf['tool_reported_equivalent_checked_on_return'],'Preflight and return-time normalization')
 ops=pf['source_operations'];need(len(ops)==len({x['url'] for x in ops})==2 and {x['url'] for x in ops}==urls,'No repeated request')
 stopped=set(oldnext['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']),'Guarded target')
 need(al['equivalent_resolved_url'] not in {x['url'] for x in ops},'Alias not a second request')
 hv=read(R/'power-map/handover-overnight-v92.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3083 and hv['local_links_checked']==626,'H92 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H92 link '+p)
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls,'Source citation '+t)
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':2,'source_operations_preflight_checked':2,'listing_pages_read':1,'response_bodies_read':0,'manual_locators':4,'queries':1,'new_access_denials':0,'technical_failed_request_attempts':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'new_equivalent_query_aliases':1,'retained_total_stopped_primary_targets':71,'retained_total_equivalent_aliases':2,'accepted_bounded_metadata_limit_findings':4,'handover_links_rechecked':626,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','Listing/link metadata and one failure only; no responsebody/documentdate or substantive comparison.','Query order normalized in tool error, not observed HTTPredirect or second request; all equivalent recovery stopped.','No adoption, cause, payment/outcome or negative non-action inference from metadata/search snippets.','Reference-only, no source bytes/hash/archive/download/extraction/visual review. Mode2assistant metadata/limit acceptance, not substantive NBNor user/independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
