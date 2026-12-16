"""Scoped preservation and search-coverage checks; not a reporting-compliance audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'becs-roundtable-authorisation-reported-exercise.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3114,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_becs2_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 sr=read(D/'sources.json');verify(sr['inherited_report_ref']);ss=sr['sources'];sids={x['id'] for x in ss};urls={x['url'] for x in ss};need(len(ss)==len(sids)==len(urls)==2 and sum(x['substantive_content_read'] for x in ss)==1,'Announcement and denied register')
 for x in ss:need(not x['subsequent_report_content_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'No new report body/archive')
 target=next(x['url'] for x in ss if x['id']=='register-target');need(next(x['evidence_status'] for x in ss if x['id']=='register-target')=='HTTP403_denied_no_body','Explicit denial category')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==4 and aa['visual_review']==[],'Four context/routing/error anchors')
 for x in aa['manual_rows']:
  need(x['source_id'] in sids|{'inherited-first-report'} and x['locator'] and x['observation'] and x['pdf_pages']==[] and not x['source_hash_bound'],'Anchor')
  if x['source_id']=='inherited-first-report':verify(x['inherited_record_ref'])
 fs=read(D/'findings.json');ids=['BR'+str(i) for i in range(1,5)];need(fs['research_only'] and fs['original_agenda_section']=='68' and fs['cross_reference_agenda_sections']==['64','3','25'] and [x['id'] for x in fs['rows']]==ids and fs['authorisation']=='AA1000690' and fs['deferred_meeting_date']=='2025-11-21','Scope/identity')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified evidence')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No absence/noncompliance/outcome inference')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Routing/limit acceptance')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application/individual review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','exact_denied_register_stopped_once','incomplete_search_not_absence','prior_deferral_finding_preserved'];negative=['subsequent_report_body_inspected','register_body_inspected','compliance_breach_or_outcome_inferred','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['query_calls']==2 and sl['unique_opened_primary_targets']==2 and sl['announcement_pages_read']==1 and sl['register_bodies_read']==sl['subsequent_report_bodies_read']==0 and sl['guarded_source_operations']==3,'Coverage')
 fails=sl['failed_source_requests'];need(len(fails)==1 and fails[0]['url']==target and fails[0]['attempts']==sl['failed_source_request_attempts']==sl['new_access_denials']==sl['HTTP403_denied_requests']==1 and fails[0]['outcome']=='HTTP403_access_denial_stopped_without_retry','One exact403stop')
 for k in ['technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next scope')
 need(nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry']+[target] and len(nxt['do_not_blindly_retry'])==73 and nxt['new_stopped_sources']==fails and nxt['inherited_stops_preserved'],'Stop inheritance')
 need(nxt['stopped_url_aliases']==oldnext['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==oldnext['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['new_independent_primary_leads_not_opened']==[],'Aliases/domain/no invented lead')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==72 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in oldnext['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[target],'Preflight input')
 ops=pf['source_operations'];need(len(ops)==3 and {x['url'] for x in ops}==urls and sum(x['url']==target for x in ops)==1,'Source operation accounting')
 stopped=set(oldnext['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']),'Guarded source')
 hv=read(R/'power-map/handover-overnight-v94.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3111 and hv['local_links_checked']==642,'H94 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H94 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':2,'source_operations_preflight_checked':3,'announcement_pages_read':1,'register_bodies_read':0,'subsequent_report_bodies_read':0,'manual_locators':4,'queries':5,'new_access_denials':1,'HTTP403_denied_requests':1,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':73,'retained_total_equivalent_aliases':2,'accepted_bounded_routing_limit_findings':4,'handover_links_rechecked':642,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','Announcement/exactroute and one403only; no subsequentreport or registerbody inspection.','Five-query displayed search coverage incomplete; no reportabsence, lateness, nonfiling, noncompliance or outcome inference.','Denied register stopped once; no alternative recovery, guessedPDFs or substitute-summary inspection.','Reference-only, no bytes/hash/archive/PDFtext/pages/download/extraction/visual review. Mode2assistant routing/limit acceptance, not user/independent or substantive negative review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
