"""Check scoped preservation and evidence boundaries; source bytes unavailable."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'nba-statutory-financial-framework.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2508,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_ssaf_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={s['id'] for s in ss};need(len(ss)==len(sids)==3,'Sources')
 for s in ss:need(s['evidence_status'] in ['reference_only_primary_web_reader','tool_url_unavailable'] and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Reference evidence')
 aa=read(D/'anchors.json');need(len(aa['manual_rows'])==15 and aa['visual_review']==[],'Anchors');aids={a['id'] for a in aa['manual_rows']};pagekeys=set()
 for a in aa['manual_rows']:
  need(a['source_id'] in sids and a['locator'] and a['analyst_observation'] and not a['source_hash_bound'],'Anchor attribution')
  for p in a['pdf_pages']:
   need(1<=p<=next(s['PDF_pages_reported_by_reader'] for s in ss if s['id']==a['source_id']),'Page range');pagekeys.add((a['source_id'],p))
 fs=read(D/'findings.json');ids=['SSA'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='44' and fs['bounded_question'] and [f['id'] for f in fs['rows']]==ids,'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=aids,'Finding qualification/reference')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][7]['claim_type']=='analyst_recommendation','Recommendation attribution');
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 pr=read(D/'process.json');positive=['research_only', 'allocation_expenditure_separated', 'recipient_classes_qualified', 'assurance_scopes_distinguished', 'displayed_discrepancies_preserved', 'later_rule_not_backdated']
 for k,v in pr.items():need(v is (k in positive),'Processboundary '+k)
 sl=read(D/'search-log.json');need(sl['screenshot_attempts']==3 and len(sl['screenshot_limitations'])==2 and sl['failed_source_requests']==[],'No new failure');need(sl['new_access_denials']==0,'Scopednotesrestriction');need(len(sl['queries'])==3 and sl['opened_primary_sources']==3 and sl['substantive_primary_sources_read']==3 and sl['reader_technical_errors']==[],'Coverage')
 for k in ['capture_attempts','successful_captures','failed_captures','visual_pages','previously_stopped_direct_requests','denied_source_retries']:need(sl[k]==0,'No attempt '+k)
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']:need(sl[k] is False,'Restriction '+k)
 need(all(x['substantive_content_read'] for x in ss),'Readable text sources')
 from decimal import Decimal as Q
 z=fs['reported_measures'];calc=fs['analyst_arithmetic'];need(Q(z['SRC'])+Q(z['SUPRA'])+Q(z['USU'])==Q(z['student_led_total'])==Q(calc['recipient_student_led_sum']),'Recipient sum')
 need(Q(z['fulltime_charges'])+Q(z['parttime_charges'])==Q(calc['charge_sum']) and Q(calc['charge_sum'])-Q(z['actual_revenue'])==Q(calc['charge_sum_less_revenue']),'Charges/revenue measures')
 need(z['fulltime_students']+z['parttime_students']==z['reported_students'] and Q(z['study_skills_spending'])<0,'Counts/negative preserved')
 need(Q(z['actual_available'])-Q(z['actual_carryover'])==Q(calc['available_less_carryover']) and Q(calc['available_less_carryover'])-Q(z['reported_actual_spending'])==Q(calc['available_less_carryover_less_spend']),'Displayed balance difference')
 n=z['annual_note_2024_thousands'];need(n['opening']+n['SAHELP']+n['student_fees']==n['available'] and n['available']-n['expenses']==n['closing'],'Financial-note displayed arithmetic')
 need(Q(z['reported_actual_spending'])-n['expenses']*1000==Q(calc['allocation_expense_less_annual_display']) and n['closing']*1000-Q(z['actual_carryover'])==Q(calc['annual_closing_display_less_allocation_carryover']),'Unreconciled differences')
 need(sum(z['displayed_percentages'])==calc['individual_displayed_percentages_sum']!=z['displayed_aggregate_percentage'],'Percentage presentation distinction')
 need(all(v is False for v in fs['stage_boundaries'].values()),'No unsupported stage completion')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next boundary');need(sl['cached_reference_followups_after_find_errors']==0,'Cached source status')
 hd=R/'power-map/handover-overnight-v58.2026-11-03';hv=read(hd/'verification.json');need(hv['ok'] and hv['protected_files_checked']==2505 and hv['local_links_checked']==381,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 need(len(nxt['do_not_blindly_retry'])==23 and nxt['inherited_stops_preserved'],'Technical stops retained');need(set(read(P/'next-step.json')['do_not_blindly_retry'])<=set(nxt['do_not_blindly_retry']),'Inherited stops complete')
 inherited=set(read(P/'next-step.json')['do_not_blindly_retry']);need(not inherited.intersection({s['url'] for s in ss if s['evidence_status']=='reference_only_primary_web_reader'}),'Inherited stops')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in ss},'Citation '+t)
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'prior_safe_receipts_reproduced':prior==read(P/'verification.json'),'opened_primary_targets':3,'opened_reference_only_sources':3,'manual_locators':15,'selected_PDF_text_pages':len(pagekeys),'captures_attempted':0,'captured_primary_sources':0,'fresh_extractions':0,'visual_PDF_pages':0,'screenshot_attempts':3,'failed_captures':0,'new_access_denials':0,'denied_source_retries':0,'queries':3,'reader_technical_errors':0,'accepted_bounded_findings':8,'handover_links_rechecked':381,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'local_links_checked':len(links),'limits':['Scoped inventory, not whole workspace/live database.','Current source text read via web tool; no saved bytes or offline source-text revalidation.','Provider-reported allocation and financial-note comparison only; text review, legal versions, reconciliation, execution/payment and causal outcomes unverified.','Mode2 assistant acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
