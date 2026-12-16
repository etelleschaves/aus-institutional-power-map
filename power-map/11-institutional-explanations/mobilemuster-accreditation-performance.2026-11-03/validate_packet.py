"""Offline provenance, evidence-anchor, link and scoped preservation validation."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,subprocess,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];T=Path('/tmp/maw-mobilemuster-20261103');M=R/'power-map';P=D.parent/'atsb-wallan-statutory-framework.2026-11-03';HD=M/'handover-overnight-v42.2026-11-03';H=M/'Project_handover_overnight_v42.2026-11-03.md'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class Extract(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ['style','script']:self.skip+=1
 def handle_endtag(self,t):
  if t in ['style','script']:self.skip-=1
 def handle_data(self,s):
  if not self.skip:self.parts.append(s)
def check():
 errors=[]
 def need(b,msg):
  if not b:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2094,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 spec=importlib.util.spec_from_file_location('prior_mobilemuster',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior==read(P/'verification.json') and prior['ok'],'Safe prior ATSB/CGC/TPB/Census receipts')
 hv=read(HD/'verification.json');need(hv['ok'] and hv['protected_files_checked']==2091,'Handover42 receipt')
 for x in hv['output_files']:verify(x)
 hlinks=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',H.read_text()):
  if '://' not in t:
   p=(M/t).resolve();need(p.is_file(),'Handover link '+t);hlinks.append(str(p.relative_to(R)))
 need(hlinks==hv['local_link_targets'] and len(hlinks)==296,'Handover42 link coverage')
 src=read(D/'sources.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==len(src['sources'])==4,'Sources');texts={}
 for s,l in zip(src['sources'],logs):
  need(s['retrieval']==l and s['url']==l['url'] and not s['governed_archive'],'Capture provenance')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Current timestamps')
  if l['status']!=200:
   need(l['id']=='government' and 'timed out' in l['error'] and 'source' not in s,'Reference-only failed capture');continue
  need(l['final_url']==l['url'],'Redirect identity')
  for k in ['source','normalized_text']:
   assert Path(s[k]['path']).parent==T;verify(s[k])
  p=Path(s['source']['path']);need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Captured bytes')
  if p.suffix=='.pdf':q=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode()
  else:
   e=Extract();e.feed(p.read_text());q=re.sub(r'\s+',' ',' '.join(e.parts)).strip()
  need(q==Path(s['normalized_text']['path']).read_text(),'Re-extraction');texts[s['id']]=q
 aa=read(D/'anchors.json');need(len(aa['pages'])==9 and len(aa['ranges'])==2 and len(aa['visual_review'])==3,'Anchor counts');ps=texts['report-pdf'].split('\f');need(len(ps)==33,'32-page PDF');qs={}
 for a in aa['pages']:
  q=ps[a['physical_page_1based']-1];need(hashlib.sha256(q.encode()).hexdigest()==a['sha256'] and a['printed_page']==a['physical_page_1based']-2,'PDF anchor');qs[a['id']]=re.sub(r'\s+',' ',q)
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.index(a['start_marker']);j=s.index(a['end_marker'],i);q=s[i:j];need((i,j)==(a['start'],a['end_exclusive']) and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'HTML range');qs[a['id']]=q
 for v in aa['visual_review']:
  assert Path(v['image']['path']).parent==T;verify(v['image'])
 for k,terms in {'report-p7':['updated in February 2026'],'report-p13':['798.745','96.3','12%','89%','methodology'],'report-p15':['not currently covered','held in storage'],'report-p27':['TES','Annual Collection Rate'],'report-p28':['does not measure','998 mobile phone users'],'report-p29':['by unit sales','by revenue','past 5 years'],'renewal-body':['another five years','Rules 2020'],'report-page-body':['Wed 15 Nov 2023','43.5 tonnes']}.items():
  for term in terms:need(term in qs[k],'Substance '+k+' '+term)
 need(src['sources'][3]['url'] in (T/'report-page.html').read_text(),'Actual report-page PDF link')
 ids=['MM'+str(i) for i in range(1,7)];fs=read(D/'findings.json');need(fs['research_only'] and [x['id'] for x in fs['rows']]==ids,'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=set(qs)|{'government-listing'},'Finding references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Delegated decisions')
 met=read(D/'metrics.json');need(len(met['rows'])==10 and met['arithmetic_check']['computed_percent']==96.3/798.74*100 and met['arithmetic_check']['rounded_percent']==12,'Metrics internal arithmetic');need(not met['independent_inputs_verified'] and not met['targets_verified_as_binding_conditions'],'Metric limits')
 proc=read(D/'process.json');need(proc['reported_renewal_years']==5 and proc['renewal_announcement_date']=='2024-12-05','Attributed renewal')
 need(all(proc[k] is None for k in ['grant_decision_date','grant_commencement','grant_expiry']),'Unproved term dates')
 need(not any(proc[k] for k in ['grant_conditions_verified','historical_statutory_framework_verified','expanded_products_2024_coverage_verified','independent_audit_reviewed','independent_implementation_verified','independent_outcomes_verified','canonical_application']),'Non-inference')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==3 and sl['failed_captures']==1 and sl['new_access_denials']==sl['previously_stopped_source_requests']==0,'Search and stops');need(not any(sl[k] for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 gates=read(M/'13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next boundary');pl=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in src['sources']},'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link '+t);pl.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==11,'Packet file count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':2094,'safe_ATSB_CGC_TPB_Census_receipts_reproduced':prior==read(P/'verification.json'),'handover42_links_checked':296,'captured_sources':3,'fresh_extractions':3,'reference_only_sources':1,'PDF_page_anchors':9,'HTML_ranges':2,'visually_reviewed_PDF_pages':3,'accepted_bounded_findings':6,'failed_capture_stops':1,'new_access_denials':0,'previously_stopped_source_requests':0,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(pl),'limits':['Scoped inventory, not whole workspace or live database.','Temporary captures, not governed archives; government listing reference-only.','Current updated FY23 PDF, not original2023 bytes.','Internal metric arithmetic and source attribution, not audit or independent implementation/impact.','Original accreditation decision, conditions, dates, later expanded-product coverage and historical statutory framework unverified.','No individual user or independent review claimed.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
