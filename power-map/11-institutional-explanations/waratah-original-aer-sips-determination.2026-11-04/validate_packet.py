"""Scoped original Waratah determination and preservation checks; no network calls."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'cefc-waratah-finance-service-operation-stages.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3436,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_waratah_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(sids)==len(ss)==3,'Three unique primary targets')
 need(sids=={'gazette','landing','determination'} and sum(x['substantive_content_read'] for x in ss)==2,'Two readable publications, one failed target')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No claimed archival')
 pdf=next(x for x in ss if x['id']=='determination');need(pdf['url'].startswith('https://www.aer.gov.au/system/files/') and pdf['pdf_total_pages']==49 and pdf['reference']=='AER22005188','Original public source identity')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==7 and aa['visual_review']==[],'Seven locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['WD'+str(i) for i in range(1,8)];need(fs['research_only'] and fs['original_agenda_section']=='3' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No exercise or policy upgrade')
 need(fs['source_fields']=={'original_AER_determination_selected_text_read':True,'original_Gazette_read':False,'public_redactions_preserved':True,'original_historical_statutory_editions_verified':False},'Instrument vs legal edition boundaries')
 text=' '.join(x['finding'] for x in fs['rows']);need(all(t in text for t in ['6.4','5.5','operating expenditure','redacted','1 July 2023','every five years','extended-summer','700 MW/1400 MWh','500 MW/1000 MWh','300 MW/600 MWh','Nine events and three mechanisms']),'Material instrument distinctions')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','original_instrument_and_reported_exercise_separated','public_redactions_preserved','failed_Gazette_not_recovered','browser_AX_link_discovery_only','task_browser_tab_closed']
 negative=['historical_statutory_editions_verified','private_records_accessed','redacted_content_recovered','source_bytes_saved','visual_review_completed','original_Gazette_read','actual_financing_ownership_payment_operation_or_outcomes_verified','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['query_calls']==2 and sl['unique_primary_targets']==3 and sl['readable_primary_publications']==2 and sl['guarded_source_operations']==6,'Search coverage')
 need(len(sl['failed_source_requests'])==1 and sl['technical_failed_request_attempts']==1 and sl['new_access_denials']==0,'One technical failure, no inferred denial')
 for k in ['failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 b=sl['browser'];need(b['created_tab']=='25' and b['pdf_link_AX_index']==35 and b['closed'] and b['empty_task_tab_inventory_verified'],'AX-only browser cleanup')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+nxt['new_stopped_sources'] and len(nxt['do_not_blindly_retry'])==94 and len(nxt['new_stopped_sources'])==1,'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases']+nxt['new_stopped_aliases'] and len(nxt['stopped_url_aliases'])==4 and len(nxt['new_stopped_aliases'])==2 and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(bool(nxt['source_specific_blocker']),'Gazette gap retained')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==93 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==sl['failed_source_requests'],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==6 and len({x['url'] for x in ops})==3 and {x['url'] for x in ops}==urls,'Six guarded operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==(93 if i==0 else 94) and x['outcome'],'Guarded request')
  if i==0:stopped.update(nxt['new_stopped_sources']);stopped.update(x['equivalent_resolved_url'] for x in nxt['new_stopped_aliases'])
 need(ops[0]['url']==sl['failed_source_requests'][0]['url']==nxt['new_stopped_sources'][0] and all(x['aliases_at_preflight']==4 for x in ops[1:]),'Failure stopped before later independent branch')
 hv=read(R/'power-map/handover-overnight-v117.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3433 and hv['local_links_checked']==826,'H117 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H117 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_publications':2,'unique_primary_targets':3,'source_operations_preflight_checked':6,'manual_locators':7,'queries':4,'query_calls':2,'new_access_denials':0,'technical_failed_request_attempts':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':94,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':7,'handover_links_rechecked':826,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'original_Gazette_read':False,'public_redactions_preserved':True,'source_bytes_or_visual_review':False,'actual_financing_ownership_payment_operation_or_outcomes_verified':False,'task_browser_tab_closed':True,'pending_or_uncertain_actions':False,'limits':['Scoped inventory and selected public text, not whole workspace/live database or independent legal/financial/engineering assurance.','No historical statutory-edition, actual-delegation, financing/control/payment/performance or causal-outcome verification.','One technical Gazette failure without observed HTTP status, stopped with equivalent encodings/copies. No recovery or repeated failed request.','No source bytes/hash/archive, complete PDF/visual audit, private records, confidential-content reconstruction, contact/upload or external action.','Assistant mode2 research acceptance, not individual user/independent review, canonical application, policy adoption or hold release. All inherited gaps remain.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
