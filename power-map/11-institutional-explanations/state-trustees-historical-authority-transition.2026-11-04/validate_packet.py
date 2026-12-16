"""Scoped preservation and selected-source checks, not complete legal or live-source assurance."""
from pathlib import Path
from datetime import date
import hashlib,json,sys,re,importlib.util,subprocess
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'state-trustees-governance-funding-recommendations.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3058,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_stlaw_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json');sources=ss['sources'];sids={x['id'] for x in sources};urls={x['url'] for x in sources};need(len(sources)==len(sids)==len(urls)==11 and sum(x['substantive_statutory_text_read'] for x in sources)==1,'Source scope')
 for x in sources:
  need(x['governed_archive'] is False and x['source_bytes_saved_as_working_input'] is (x['id']=='omb105-pdf'),'Working/reference status')
  if x['id']!='omb105-pdf':need(x['source_sha256'] is None,'No unobserved source hash')
 temp=ss['temporary_inputs'];need(len(temp)==3 and len({x['path'] for x in temp})==3,'Three temporary input hashes')
 for x in temp:
  p=Path(x['path']);need(p.is_file() and p.stat().st_size==x['bytes'] and sha(p)==x['sha256'] and not x['governed_archive'],'Temporary input '+str(p))
 need(temp[0]['sha256']==temp[1]['sha256']==next(x['source_sha256'] for x in sources if x['id']=='omb105-pdf') and temp[1]['bytes']==660244,'Downloaded/working PDF identity')
 pdf=Path(temp[1]['path']);txt=Path(temp[2]['path']);fresh=subprocess.check_output(['pdftotext','-layout',str(pdf),'-']);need(fresh==txt.read_bytes(),'Fresh deterministic extraction')
 text=txt.read_text();pages=text.split(chr(12));need(len([p for p in pages if p.strip()])==148 and next(x['PDF_pages'] for x in sources if x['id']=='omb105-pdf')==148,'148-page working source')
 need('Authorised Version No. 105' in pages[0] and '2 July 2018' in pages[0],'Source edition header')
 page_terms={7:['administrative action means'],8:['authority means'],16:['principal officer means'],18:['responsible Minister means'],20:['specified entity means','State Trustees means','a majority of'],35:['13AB Ombudsman not','prejudice'],46:['16A Ombudsman may','Subject to section 13AB'],47:['Freedom of','right of appeal','proceedings in a court'],78:['23 Procedure on','(c)'],79:['(g) was wrong'],80:['recommendations'],81:['within a specified time','reasonable time'],82:['report to the Parliament'],85:['25 Annual and other','25AA Transmission of'],86:['one business day','taken to have been published'],87:['Parliament is in'],123:['12     State Trustees','The Chair of State','administering the']}
 for i,terms in page_terms.items():
  for term in terms:need(term in pages[i],'Selected provision page '+str(i)+' '+term)
 prov=ss['provenance'];need(prov['browser_download_tool_reported_seconds']==941.896 and prov['tool_timeout_requested_ms']==20000 and prov['timeout_was_not_effectively_enforced'] and prov['first_post_download_clock_observation_utc']=='2026-11-04T02:40:01Z' and not prov['exact_HTTP_retrieval_start_or_completion_time_recorded'] and not prov['governed_archive_or_backup_restore_assurance'] and prov['PDF_metadata_times_not_used_as_retrieval_times'],'Truthful retrieval/copy provenance')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==9 and aa['visual_review']==[],'Nine selected anchors')
 for x in aa['manual_rows']:
  need(x['source_id'] in sids and x['locator'] and x['observation'] and x['source_hash_bound'] is (x['source_id']=='omb105-pdf'),'Anchor')
  need(all(0<=p<148 for p in x['pdf_pages']) and (x['source_id']=='omb105-pdf' or x['pdf_pages']==[]),'PDF page bound')
 need(aa['manual_rows'][-1]['related_source_ids']==['omb106-pdf','old087-pdf','new002-pdf'],'All three failure sources anchored')
 fs=read(D/'findings.json');ids=['SL'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='71' and fs['cross_reference_agenda_sections']==['5','9'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified evidence')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No inferred exercise/complete chain')
 versions=fs['version_selection'];need([(x['kind'],x['version'],x['text_read']) for x in versions]==[('Ombudsman','105',True),('Ombudsman','106',False),('Guardianship1986','086',False),('Guardianship1986','087',False)],'Body versus metadata')
 for x in versions:need(date.fromisoformat(x['effective'])<=date.fromisoformat(x['case_date'])<date.fromisoformat(x['next_version_effective']),'Selected date interval')
 need(fs['new_guardianship_version_labels']=={'001':'2020-02-28','002':'2020-03-01'},'New consolidated labels only')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Research disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application/individual review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','one_selected_historical_text_read','later_edition_unchangedness_not_assumed','guardianship_transition_gap_preserved','legal_conditions_not_actual_compliance','temporary_inputs_not_governed_archive','failed_targets_stopped_once'];negative=['complete_historical_chain_verified','actual_orders_payments_or_implementation_verified','visual_review_completed','canonical_application','external_outreach_upload_publication'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and sl['query_calls']==1 and sl['unique_requested_primary_targets']==11 and sl['metadata_pages_read']==7 and sl['selected_statutory_text_sources_read']==1 and sl['source_operation_groups']==12,'Source coverage')
 fails=sl['failed_source_requests'];newurls=[x['url'] for x in fails];need(len(fails)==len(set(newurls))==3 and sl['technical_failed_request_attempts']==3 and all(x['attempts']==1 and x['outcome']=='technical_unavailable_stopped_without_retry' for x in fails),'Three unavailable originals')
 need(set(newurls)=={x['url'] for x in sources if x['evidence_status']=='technical_unavailable'},'Failure/source consistency')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','failed_browser_downloads','visual_pages']:need(sl[k]==0,'Attempts '+k)
 need(sl['successful_browser_downloads']==1 and not sl['pending_or_uncertain_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['external_outreach_upload_publication'],'Completed read-only retrieval')
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next scope')
 need(nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry']+newurls and len(nxt['do_not_blindly_retry'])==70 and nxt['new_stopped_sources']==fails and nxt['inherited_stops_preserved'],'Stop inheritance')
 need(nxt['stopped_url_aliases']==oldnext['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==1 and nxt['do_not_access_domains']==oldnext['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Alias/domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==67 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in oldnext['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==newurls,'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==12 and {x['url'] for x in ops}==urls,'All explicit targets accounted')
 stopped=set(oldnext['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x.get('status') not in ['pending','preflight_only'],'Guarded completed operation')
 for u in newurls:need(sum(x['url']==u for x in ops)==1,'No failed retry')
 hv=read(R/'power-map/handover-overnight-v90.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3055 and hv['local_links_checked']==610,'H90 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H90 link '+p)
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls,'Source citation '+t)
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':11,'source_operations_preflight_checked':12,'metadata_pages_read':7,'selected_statutory_text_sources_read':1,'temporary_input_hashes_checked':3,'fresh_extraction_reproduced':fresh==txt.read_bytes(),'PDF_page_count':148,'selected_PDF_pages_text_checked':len(page_terms),'manual_locators':9,'queries':3,'successful_browser_downloads':1,'visual_PDF_pages':0,'new_access_denials':0,'technical_failed_request_attempts':3,'failed_requests_repeated':0,'new_stopped_primary_targets':3,'retained_total_stopped_primary_targets':70,'accepted_bounded_findings':8,'handover_links_rechecked':610,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory and temporary-input checks, not whole workspace/live database.','Selected105framework only; unread106and guardianship originals leave2019applicability/transition incomplete.','Version labels are not full commencement/savings/repeal proof. No actual exercise, portfolio allocation, settlement or implementation certification.','Three unavailable originals stopped once; successful first browser download delay completed, no pending action or further download recovery.','Temporary/download/text hashes are not governed archival or historical website proof; exact network retrievaltime unlogged and no visual review. Mode2assistant acceptance, not user/independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
