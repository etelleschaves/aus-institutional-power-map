"""Offline checks of provenance, scoped preservation and research boundaries."""
from pathlib import Path
from datetime import datetime
from decimal import Decimal
import json,hashlib,re,subprocess,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'bccc-anz-deceased-estates.2026-11-03';T=Path('/tmp/maw-anz-judgment-20261103')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2132,'Scoped inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 spec=importlib.util.spec_from_file_location('safe_anz_predecessor',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt chain')
 src=read(D/'sources.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==len(src['sources'])==1,'One capture');s=src['sources'][0];l=logs[0];need(s['retrieval']==l and l['status']==200 and s['url']==l['url']==l['final_url'] and not s['governed_archive'],'Provenance')
 need(s['url']=='https://download.asic.gov.au/media/gljljbtd/25-314mr-asic-v-anz-retail-cases-omnibus-2025-fca-1593.pdf','Exact independent source')
 for k in ['source','normalized_text']:
  assert Path(s[k]['path']).parent==T;verify(s[k])
 need(sha(T/'judgment.pdf')==l['sha256'] and (T/'judgment.pdf').stat().st_size==l['bytes']==601697,'Captured bytes')
 start=datetime.fromisoformat(l['started_at']);end=datetime.fromisoformat(l['completed_at']);need(start.tzinfo and end.tzinfo and start<=end and start.date().isoformat()=='2026-11-03','Current capture times')
 ind=src['independence_assessment'];verify(ind['observed_link_source']);html=Path(ind['observed_link_source']['path']).read_text();need(s['url'] in html and ind['link_label'] in html and ind['decision']=='independent_authorized_primary_record' and not ind['denied_BCCC_records_retried'],'Observed independent lead')
 q=subprocess.check_output(['pdftotext','-layout',str(T/'judgment.pdf'),'-']).decode();need(q==(T/'judgment.txt').read_text(),'Fresh extraction');pages=q.split('\f');need(len(pages)==90,'89 physical pages')
 a=read(D/'anchors.json');need(a['physical_pages_total']==89 and [x['physical_page_1based'] for x in a['pages']]==[1]+list(range(15,20))+list(range(72,90)),'24 page scope');qs={}
 for row in a['pages']:
  z=pages[row['physical_page_1based']-1];need(hashlib.sha256(z.encode()).hexdigest()==row['sha256'],'Page anchor');qs[row['id']]=re.sub(r'\s+',' ',z)
 need([x['physical_page_1based'] for x in a['visual_review']]==[17,18,86,88],'Visual scope')
 for row in a['visual_review']:
  assert Path(row['image']['path']).parent==T;verify(row['image'])
 terms={'J15':['VID 1211 of 2205','19 DECEMBER 2025','005 357 522'],'J16':['15 September 2019 to 30 June 2023','ss 912A(1)(a)','ss 47(1)(a)'],'J17':['$35 million','Commonwealth of Australia','within 30 days','no less than 90 days','next five times','costs of and incidental'],'J18':['full notice appears','authenticated order'],'J73':['facts agreed between the parties','admissions made by ANZ'],'J74':['1 March 2020','receiving the necessary information'],'J81':['In June 2024, ANZ completed an estate remediation program'],'J82':['$667,880.49','$69,321.52','10,507','9,137','first point','full extent of customer impact is unknown'],'J86':['1,421','17,556','$3,203,443.06','2,227','$158,004.29','9,137 of these 10,507 estates','1,370 estates'],'J88':['no need for any specific order concerning a compliance program','15 December 2025','$115 million']}
 for k,ts in terms.items():
  for t in ts:need(t in qs[k],'Evidence '+k+' '+t)
 fs=read(D/'findings.json');ids=['ANJ'+str(i) for i in range(1,8)];need(fs['research_only'] and [f['id'] for f in fs['rows']]==ids,'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=set(qs),'References')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 pr=read(D/'process.json');need(pr['research_only'] and pr['reproduced_orders_reviewed'] and pr['court_recorded_historical_remediation_payments'] and pr['court_recorded_program_completion']=='June2024','Evidence levels')
 for k in ['separate_authenticated_order_verified','original_BCCC_decision_verified','historical_statutes_independently_verified','SAFA_independently_inspected','affidavit_independently_inspected','independent_bank_payment_audit','complete_remediation_of_all_affected_estates_verified','full_affected_population_known','penalty_payment_verified','costs_payment_verified','publicity_performance_verified','appeal_or_discharge_status_verified','causal_effect_of_BCCC_sanction_verified','canonical_application']:need(pr[k] is False,'Non-inference '+k)
 rem=pr['remediation'];need(Decimal(rem['interest_delay_component']['AUD'])+Decimal(rem['broader_fee_component']['AUD'])==Decimal(rem['arithmetic_only_component_sum_AUD'])==Decimal('3871323.55'),'Arithmetic');need(rem['headline_difference_unresolved'] and rem['unique_combined_estates'] is None and rem['ASIC_accounts_to_estates_mapping'] is None,'Unresolved mapping');ap=rem['apology'];need(ap['sent']+ap['uncontactable']==ap['proxy_cohort']==10507 and ap['cross_reference_anomaly_paragraph']==413,'Apology cross reference')
 orders=read(D/'orders.json');need(orders['penalty']['AUD']==35000000 and orders['penalty']['payee']=='Commonwealth of Australia' and not orders['penalty']['actual_payment_verified'],'Penalty');need(not any([orders['costs']['actual_payment_verified'],orders['publicity']['full_annexed_notice_verified'],orders['publicity']['performance_verified'],orders['new_estate_compensation_order_in_reviewed_block'],orders['new_compliance_program_order'],orders['due_calendar_dates_calculated']]),'Order limits')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==1 and sl['inherited_denials']==read(P/'search-log.json')['new_denials'],'Coverage');need(all(sl[k]==0 for k in ['failed_captures','new_access_denials','previously_stopped_source_requests','denied_source_retries']),'No retries');need(not any(sl[k] for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','portal_or_account_access_attempted','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and nxt['do_not_retry']==[x['url'] for x in sl['inherited_denials']],'Next scope')
 links=[]
 for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in target:need(target==s['url'],'Source citation')
  else:
   p=(D/target).resolve();need(p.is_file() or p==D/'verification.json','Local link '+target);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==11,'12 file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':2132,'prior_safe_receipts_reproduced':prior==read(P/'verification.json'),'captured_primary_sources':1,'fresh_extractions':1,'PDF_page_anchors':24,'visual_PDF_pages':4,'accepted_bounded_findings':7,'new_access_denials':0,'denied_source_retries':0,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'limits':['Scoped inventory, not whole workspace/live database.','Reproduced orders only; separate authenticated order/full notice, appeal and performance not verified.','Court-recorded historical remediation, not independent bank audit or complete remedy for unknown affected population.','Original BCCC records remain denied; no retries or reconstruction.','Temporary current capture, not governed archive or historical original.','Assistant mode2 acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
