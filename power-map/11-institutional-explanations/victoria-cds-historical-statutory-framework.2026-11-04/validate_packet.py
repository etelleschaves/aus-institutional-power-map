"""Scoped integrity and evidence-boundary checks; not legal or live-source assurance."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
from datetime import date
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'victoria-cds-roles-reported-returns.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3030,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_cds_law_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor')
 ss=read(D/'sources.json');sources=ss['sources'];sids={x['id'] for x in sources};urls={x['url'] for x in sources};need(len(sources)==len(sids)==len(urls)==10,'Ten targets')
 for x in sources:need(not x['substantive_legal_text_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Metadata/error evidence only')
 ed=ss['editions'];need([(x['kind'],x['version'],x['effective'],x['next_version_effective'],x['case_date']) for x in ed]==[('Act','005','2023-03-01','2023-06-01','2023-04-14'),('Act','008','2023-11-01','2023-11-29','2023-11-01'),('Regulations','002','2023-03-01','2023-08-08','2023-04-14'),('Regulations','005','2023-11-01','2024-07-01','2023-11-01')],'Selected edition dates')
 for x in ed:
  need(date.fromisoformat(x['effective'])<=date.fromisoformat(x['case_date'])<date.fromisoformat(x['next_version_effective']),'Version/date interval')
  need(x['metadata_url'] in urls and x['pdf_url'] in urls,'Original edition link')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==10 and aa['visual_review']==[],'Anchors')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and x['pdf_pages']==[] and not x['source_hash_bound'],'Reference locator')
 fs=read(D/'findings.json');ids=['CDL'+str(i) for i in range(1,6)];need(fs['research_only'] and fs['original_agenda_section']=='64' and fs['cross_reference_agenda_sections']==['11'] and [x['id'] for x in fs['rows']]==ids,'Findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified anchor')
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation','Recommendation separation')
 for k in ['statutory_text_verification_completed','legal_powers_and_obligations_verified','transitional_retrospective_or_commencement_effects_verified','original_appointments_agreements_payments_compliance_or_outcomes_verified']:need(fs[k] is False,'Substantive gap '+k)
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['date_to_edition_selection']==[{k:x[k] for k in ['case_date','kind','version','effective','next_version_effective']} for x in ed],'Metadata mapping')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Disposition')
 need(not dec['individual_user_review'] and not dec['independent_review'] and len(dec['retained_holds'])==11 and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Research authority only')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','preflight_all_explicit_targets','inherited_stops_preserved','failed_requests_stopped_once_each','metadata_not_substantive_law','legal_authority_not_exercise'];negative=['statutory_text_inspected','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['opened_primary_targets']==10 and sl['substantive_statutory_text_sources_read']==0 and sl['metadata_pages_read']==6 and sl['guarded_source_operations']==12,'Search coverage')
 fails=sl['failed_source_requests'];newurls=[x['url'] for x in fails];need(len(fails)==len(set(newurls))==4 and set(newurls)=={x['pdf_url'] for x in ed} and all(x['attempts']==1 and x['outcome']=='technical_unavailable_stopped_without_retry' for x in fails) and sl['technical_failed_request_attempts']==4,'Four stopped failures')
 for k in ['HTTP_access_denials','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Restriction '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next limits')
 need(nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry']+newurls and len(nxt['do_not_blindly_retry'])==67 and nxt['new_stopped_sources']==fails,'Stop inheritance')
 need(nxt['stopped_url_aliases']==oldnext['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==1 and nxt['do_not_access_domains']==oldnext['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Alias/domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==63 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in oldnext['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==newurls,'Preflight inherited input')
 ops=pf['source_operations'];need(len(ops)==12 and {x['url'] for x in ops}==urls,'Guarded operation accounting')
 stopped=set(oldnext['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']),'Stopped-source guard')
 for u in newurls:need(sum(x['url']==u for x in ops)==1,'No failed retry '+u)
 hv=read(R/'power-map/handover-overnight-v88.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3027 and hv['local_links_checked']==594,'H88 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H88 link '+p)
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls,'Source citation '+t)
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':10,'source_operations_preflight_checked':12,'metadata_pages_read':6,'substantive_statutory_text_sources_read':0,'manual_locators':10,'queries':2,'technical_failed_request_attempts':4,'new_access_denials':0,'failed_requests_repeated':0,'new_stopped_primary_targets':4,'retained_total_stopped_primary_targets':67,'accepted_bounded_metadata_limit_findings':5,'handover_links_rechecked':594,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','Date-to-edition metadata only; no statutory body, legal powers/obligations/commencement or event-specific compliance verification.','Four unavailable PDFs stopped once each without alternate formats/copies/host/archive recovery.','No bytes/hash/archive, PDF text/pages or visual review. Assistant mode2 acceptance, not user/independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
