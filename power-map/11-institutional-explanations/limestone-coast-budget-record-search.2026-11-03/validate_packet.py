"""Check scoped preservation and evidence boundaries; source bytes unavailable."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'limestone-coast-statutory-framework.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2430,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_limestone_budget_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={s['id'] for s in ss};need(len(ss)==len(sids)==11,'Sources')
 for s in ss:need(s['evidence_status']=='reference_only_primary_web_reader' and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Reference evidence')
 aa=read(D/'anchors.json');need(len(aa['manual_rows'])==14 and aa['visual_review']==[],'Anchors');aids={a['id'] for a in aa['manual_rows']};pagekeys=set()
 for a in aa['manual_rows']:
  need(a['source_id'] in sids and a['locator'] and a['analyst_observation'] and not a['source_hash_bound'],'Anchor attribution')
  for p in a['pdf_pages']:
   need(1<=p<=next(s['PDF_pages_reported_by_reader'] for s in ss if s['id']==a['source_id']),'Page range');pagekeys.add((a['source_id'],p))
 fs=read(D/'findings.json');ids=['LB'+str(i) for i in range(1,8)];need(fs['research_only'] and fs['original_agenda_section']=='65' and fs['bounded_question'] and [f['id'] for f in fs['rows']]==ids,'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=aids,'Finding qualification/reference')
 verify(fs['inherited_case_ref']);need(fs['rows'][6]['claim_type']=='analyst_recommendation','Recommendation attribution');
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 pr=read(D/'process.json');positive=['research_only','public_minutes_read','public_agendas_read','forecast_budget_actual_distinguished','carryover_request_distinguished','inherited_discrepancies_preserved']
 for k,v in pr.items():need(v is (k in positive),'Processboundary '+k)
 sl=read(D/'search-log.json');need(sl['screenshot_attempts']==0 and sl['screenshot_limitations']==[] and len(sl['failed_source_requests'])==0,'No new failure');need(sl['new_access_denials']==0,'Scopednotesrestriction');need(len(sl['queries'])==6 and sl['opened_primary_sources']==11 and len(sl['reader_technical_errors'])==0,'Coverage')
 for k in ['capture_attempts','successful_captures','failed_captures','visual_pages','previously_stopped_direct_requests','denied_source_retries']:need(sl[k]==0,'No attempt '+k)
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']:need(sl[k] is False,'Restriction '+k)
 verify(fs['statutory_packet_ref']);ar=read(R/fs['inherited_case_ref']['path'])['arithmetic_checks'];need(ar['summary_net_thousand']==-211 and ar['audited_net_thousand']==-181 and ar['audited_comprehensive_thousand']==45,'Inherited results unchanged')
 c=fs['comparison'];need(c['plan_budget']=={'landscape':5489539,'water':4596339} and c['annual_report_summary_budget']=={'landscape':5312000,'water':4772000},'Inherited budgets')
 for k in ['landscape','water']:need(c['report_minus_plan_budget'][k]==c['annual_report_summary_budget'][k]-c['plan_budget'][k],'Budget arithmetic '+k)
 need(c['audited_water_income']==4329000 and c['report_water_budget_less_income']==c['annual_report_summary_budget']['water']-c['audited_water_income']==443000,'Water variance')
 need(c['june_water_shortfall_forecast']==500000 and c['carryover_request_authority']==374000 and c['working_capital_transfer_resolution']==2078000,'Separate stages')
 need(c['june_water_shortfall_forecast']!=c['report_water_budget_less_income'] and not c['numeric_budget_revision_established'] and not c['financial_result_discrepancy_resolved'],'No invented reconciliation')
 need(len(sl['public_minutes_dates'])==8 and len(sl['public_agenda_dates'])==2,'Meeting coverage')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next boundary');need(sl['cached_reference_followups_after_find_errors']==0,'Cached source status')
 hd=R/'power-map/handover-overnight-v54.2026-11-03';hv=read(hd/'verification.json');need(hv['ok'] and hv['protected_files_checked']==2405 and hv['local_links_checked']==357,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 need(len(nxt['do_not_blindly_retry'])==19 and nxt['inherited_stops_preserved'],'Technical stops retained')
 inherited=set(read(P/'next-step.json')['do_not_blindly_retry']);need(not inherited.intersection({s['url'] for s in ss if s['evidence_status']=='reference_only_primary_web_reader'}),'Inherited stops')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in ss},'Citation '+t)
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'prior_safe_receipts_reproduced':prior==read(P/'verification.json'),'opened_reference_only_sources':11,'manual_locators':14,'selected_PDF_text_pages':len(pagekeys),'captures_attempted':0,'captured_primary_sources':0,'fresh_extractions':0,'visual_PDF_pages':0,'screenshot_attempts':0,'failed_captures':0,'new_access_denials':0,'denied_source_retries':0,'queries':6,'reader_technical_errors':0,'accepted_bounded_findings':7,'handover_links_rechecked':357,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'local_links_checked':len(links),'limits':['Scoped inventory, not whole workspace/live database.','Current source text read via web tool; no saved bytes or offline source-text revalidation.','Budget reconciliation remains unresolved; carryover request, interim forecast, future-year budget and audited figures are separate. Actual financial appendices and visual confirmation unavailable.','Mode2 assistant acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
