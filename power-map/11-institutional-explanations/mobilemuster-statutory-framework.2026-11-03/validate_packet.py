"""Offline provenance, historical scope, evidence and scoped preservation checks."""
from pathlib import Path
from datetime import datetime,timedelta,date
import json,hashlib,re,subprocess,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'mobilemuster-accreditation-performance.2026-11-03';T=Path('/tmp/maw-mobilemuster-statute-20261103')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def body(q):
 ls=q.splitlines();a=next(i for i,s in enumerate(ls) if re.match(r'^Section \d',s.strip()))+1;b=next(i for i,s in enumerate(ls[a:],a) if 'Recycling and Waste Reduction Act 2020' in s);return re.sub(r'\s+',' ',' '.join(ls[a:b])).strip()
def check():
 errors=[]
 def need(b,msg):
  if not b:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2106,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 spec=importlib.util.spec_from_file_location('prev_mobilemuster_statute',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior==read(P/'verification.json') and prior['ok'],'Prior safe receipts')
 src=read(D/'sources.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==len(src['sources'])==7,'Sources');texts={}
 for s,l in zip(src['sources'],logs):
  need(s['retrieval']==l and s['url']==l['url']==l['final_url'] and l['status']==200 and not s['governed_archive'],'Provenance');need(s['url'].startswith('https://www.legislation.gov.au/'),'Official source')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Capture time')
  for k in ['source','normalized_text']:
   assert Path(s[k]['path']).parent==T;verify(s[k])
  p=Path(s['source']['path']);need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw capture')
  if p.suffix=='.pdf':q=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode()
  else:
   e=m.Extract();e.feed(p.read_text());q=re.sub(r'\s+',' ',' '.join(e.parts)).strip()
  need(q==Path(s['normalized_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=q
 ps={k:texts[k].split('\f') for k in ['act1','act2','rules']};need([len(ps[k]) for k in ps]==[207,207,20],'PDF page counts')
 aa=read(D/'anchors.json');need(len(aa['pages'])==59 and len(aa['ranges'])==4 and len(aa['visual_review'])==4,'Anchor scope');qs={}
 for a in aa['pages']:
  q=ps[a['source_id']][a['physical_page_1based']-1];need(hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'PDF anchor');qs[a['id']]=re.sub(r'\s+',' ',q)
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.index(a['start_marker']);j=s.index(a['end_marker'],i);q=s[i:j];need((i,j)==(a['start'],a['end_exclusive']) and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'HTML range');qs[a['id']]=q
 for v in aa['visual_review']:
  assert Path(v['image']['path']).parent==T;verify(v['image'])
 for x in aa['inherited_evidence'].values():verify(x)
 comp=read(D/'comparison.json');need(len(comp['rows'])==18 and comp['all_selected_equal'],'Comparison scope')
 for row in comp['rows']:
  b={k:body(ps[k][row['physical_page_1based']-1]) for k in ['act1','act2']};need(b['act1']==b['act2'] and row['equal'],'Selected body comparison')
  for k,v in b.items():need(hashlib.sha256(v.encode()).hexdigest()==row[k+'_sha256'],'Body digest')
 checks={'edition1-scope':['C2021C00501 C01 01 September 2021 - 13 October 2024','Registered 07 November 2021'],'edition2-scope':['C2024C00639 C02 14 October 2024 - 30 June 2026'],'rules-details-scope':['Registered 16 December 2020 Effective 16 December 2020'],'rules-versions-scope':['0 total','As made 1 total'],'rules-p5':['17 December 2020','the start of the day after'],'rules-p11':['the day the Minister makes the decision','end of 5 years','by written notice','take all reasonable steps'],'rules-p18':['give the Minister an annual report','include evidence','income and expenses','up-to-date'],'act2-p88':['one or more measurable outcomes','administrator is a body corporate'],'act2-p89':['as soon as practicable'],'act2-p116':['in accordance with a condition','for an approved co-regulatory arrangement','commercial interests','not in the public interest'],'act2-p136':['whether the administrator','likely to'],'act2-p137':['an authorised officer','an approved auditor','a single audit'],'act2-p199':['15 sitting days','operation of this Act'],'act2-p200':['in writing, delegate','SES employee','power to make rules'],'act1-p178':['Administrative Appeals Tribunal'],'act2-p178':['Administrative Review Tribunal']}
 for k,terms in checks.items():
  for t in terms:need(t in qs[k],'Substance '+k+' '+t)
 ed=src['editions'];need(ed[0]['effective_from']<='2022-07-01'<='2023-06-30'<=ed[0]['effective_through'] and ed[1]['effective_from']<='2024-12-05'<=ed[1]['effective_through'],'Period fit')
 need((date.fromisoformat(ed[2]['registered'])+timedelta(days=1)).isoformat()==ed[2]['section2_commencement']=='2020-12-17' and ed[2]['metadata_effective']=='2020-12-16','Date conflict retained')
 fs=read(D/'findings.json');ids=['MMS'+str(i) for i in range(1,8)];need(fs['research_only'] and [f['id'] for f in fs['rows']]==ids,'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=set(qs),'Finding anchor reference')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 proc=read(D/'process.json');verify(proc['inherited_process_pin']);need(proc['inherited_case_process']==read(P/'process.json'),'Case process preserved');need(proc['historical_selected_framework_verified'] and proc['rules_date_discrepancy_retained'] and proc['conditions_may_set_deadline'] and proc['universal_rule21_deadline'] is None,'Framework distinction')
 need(not any(proc[k] for k in ['actual_grant_and_conditions_verified','exact_grant_term_verified','expanded_product_2024_coverage_verified','report_delivery_and_timeliness_verified','original_2023_report_bytes_verified','2019_grant_transition_verified','actual_statutory_audit_verified','actual_delegation_verified','independent_implementation_verified','outcomes_verified','canonical_application']),'Non-inference')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==7 and sl['failed_captures']==sl['new_access_denials']==sl['stopped_source_requests']==0 and len(sl['reader_errors'])==4,'Search coverage');need(not any(sl[k] for k in ['listing_timeout_retried','excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next boundary');pl=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {x['url'] for x in src['sources']},'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link '+t);pl.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==11,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':2106,'prior_safe_receipts_reproduced':prior==read(P/'verification.json'),'handover42_links_checked':prior['handover42_links_checked'],'official_captures':7,'fresh_extractions':7,'PDF_page_anchors':59,'metadata_ranges':4,'visual_PDF_pages':4,'selected_page_body_matches':18,'accepted_bounded_findings':7,'reader_route_technical_errors':4,'failed_captures':0,'new_access_denials':0,'stopped_source_requests':0,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(pl),'limits':['Scoped protected inventory, not whole workspace/live database.','Selected framework and18 page bodies, not whole-Act equivalence or full external transition/savings/other-rules audit.','Rules metadata16December2020 versus operative17December retained; study-period fit unaffected.','Original grant/conditions/dates/product scope,2019 transition, report delivery/compliance, actual statutory audit/delegation and outcomes unverified.','Corrected2026 FY23 PDF and reference-only listing limit preserved; stopped capture not retried.','Temporary captures, not governed archives; delegated assistant acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
