from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];H=R/'power-map/handover-overnight-v32.2026-11-03';P=D.parent/'apvma-chlorthal-statutory-framework.2026-11-03'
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
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1810,'Inventory')
 for x in base:verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1807 and hv['local_links_checked']==240 and hv['both_APVMA_receipts_reproduced'],'v32 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');verify(ss['retrieval_log']);logs=read(R/ss['retrieval_log']['path']);good=[l for l in logs if l['status']==200];bad=[l for l in logs if l['status']!=200];need(len(logs)==4 and len(good)==len(ss['sources'])==3 and len(bad)==1 and ss['unavailable_discovery']==bad,'Capture scope');need(bad[0]['id']=='announcement' and bad[0]['error']=='The read operation timed out' and 'path' not in bad[0],'Stopped capture')
 texts={};raws={};urls={}
 for s,l in zip(ss['sources'],good):
  need(s['id']==l['id'] and s['retrieval']==l and s['url']==l['url']==l['final_url'] and not s['governed_archive'],'Provenance')
  for k in ['source','extracted_text']:verify(s[k])
  p=R/s['source']['path'];need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw bytes')
  if s['format']=='pdf':
   z=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,check=True);fresh=z.stdout.decode();need(z.stderr.decode()==l['extraction_stderr']=='','PDF warning')
  else:
   raw=p.read_text();e=Extract();e.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(e.parts)).strip();raws[s['id']]=raw
  need(fresh==(R/s['extracted_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=fresh;urls[s['id']]=s['url']
 for l in logs:
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture/attempt time')
 need(urls['dusc-report'].split('www.pbs.gov.au')[1] in raws['dusc-page'],'Observed report link')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==1 and len(aa['PDF_pages'])==10 and aa['PDF_page_counts']=={'pbac':5,'dusc-report':28},'Anchor scope');anchors={}
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.index(a['start_marker']);j=s.index(a['end_marker'],i);q=s[i:j];need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Range');anchors[a['id']]=q
 for sid,n in aa['PDF_page_counts'].items():need(len(texts[sid].split('\f'))-1==n,'PDF page count')
 for a in aa['PDF_pages']:
  q=texts[a['source_id']].split('\f')[a['page_1_based']-1];need(hashlib.sha256(q.encode()).hexdigest()==a['page_text_sha256'],'Page anchor');anchors[a['id']]=re.sub(r'\s+',' ',q)
 need([(v['source_id'],v['page_1_based']) for v in aa['visual_review']]==[('pbac',1),('dusc-report',1),('dusc-report',11),('dusc-report',5),('dusc-report',25)],'Visual scope')
 for v in aa['visual_review']:verify(v['render'])
 terms={'PT-pbac-P1':['DECEMBER 2021','Recommended','price reduction','upper end','12 years and older','F508del'],'PT-dusc-report-P1':['1 April 2022','3,126','30,208','27,089','2,890','209','3,209','1,320'],'PT-dusc-report-P11':['7 July 2025','6 August 2025','31 July 2025','19 February 2025','first supply of a CFTR modulator','date of processing'],'PT-dusc-report-P12':['number of unique patients','counted twice'],'PT-dusc-report-P4':['Special Pricing Arrangements apply'],'PT-dusc-report-P5':['2 to 5 years of age','between 2 and 11 years'],'PT-dusc-report-P25':['1,610 patients, 1,153 (70%)','patients aged younger than two, on 1 July 2025'],'PT-dusc-report-P26':['median treatment duration had not been reached','cannot reliably be determined'],'PT-dusc-report-P27':['DUSC requested that the report be provided to the PBAC'],'PT-dusc-report-P28':['comments on the report were provided to DUSC prior'],'PT-A1':['Last updated 20 March 2026']}
 for id,vs in terms.items():
  for v in vs:need(v in anchors[id],'Substantive anchor '+id+' '+v)
 m=read(D/'mechanism.json');need([s['date'] for s in m['stages']]==['2021-12','2022-04-01','2024-01-01/2024-12-31','2025-10','2026-03-20'],'Stage dates')
 for s in m['stages']:need(s['anchor_id'] in anchors and s['limit'],'Qualified stages')
 metrics=m['metrics'];need([(x['patients'],x.get('prescriptions'),x.get('initiating_patients')) for x in metrics]==[(3126,30208,307),(2890,27089,209),(3209,None,None)],'Units/populations');need(metrics[2]['period_start']=='2022-04-01' and metrics[2]['period_end']=='2025-06-30' and metrics[2]['initiated_and_only_supplied_this_therapy']==1320,'Cumulative scope');need(all(x['period_start']=='2024-01-01' and x['period_end']=='2024-12-31' for x in metrics[:2]),'Annual scope')
 method=m['methodology'];need(method['main_extract_date']=='2025-07-07' and method['main_period']==['2014-12-01','2025-06-30'] and method['additional_extract_date']=='2025-08-06' and method['additional_cutoff']=='2025-07-31','Methods')
 ds=m['discrepancies'];need(len(ds)==2 and all(not d['resolved'] for d in ds),'Unresolved discrepancies');need(ds[1]['derived_percentage_stated_denominator']==1153/1610*100 and ds[1]['derived_percentage_prior_cohort']==1153/1646*100,'Derived arithmetic');need(m['canonical_edges_proposed']==[],'No edges')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['PT-F'+str(i) for i in range(1,7)] and fs['research_only'] and all(v is False for k,v in fs.items() if k not in ['rows','research_only']),'Finding limits')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=set(anchors),'Finding references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==fids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==3 and sl['technical_capture_timeouts']==1 and len(sl['generic_reader_errors'])==2 and sl['new_access_denials']==0,'Search scope');need(not any(sl[k] for k in ['stopped_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next scope')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls.values(),'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision32_links_checked':240,'prior_APVMA_validation':'Pinned v32 receipt confirms both receipts reproduced; no redundant rerun for this distinct case','official_captures':3,'fresh_extractions_reproduced':3,'HTML_ranges':1,'PDF_page_anchors':10,'PDF_page_counts':aa['PDF_page_counts'],'visual_pages_reviewed':5,'accepted_bounded_findings':6,'unresolved_source_discrepancies':2,'technical_capture_timeouts':1,'new_access_denials':0,'stopped_source_retries':0,'original_listing_net_price_raw_claims_or_causal_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped preservation, not full workspace/live database audit.','Three temporary captures, not governed archives; ministerial announcement unavailable.','Selected pages and five visual reviews, not complete scientific/economic review or every graph.','Official aggregate utilisation not independently recomputed from raw claims; no adherence, net expenditure or causal outcome inference.','Original listing instrument and later age eligibility unverified; two internal report inconsistencies preserved.','Assistant delegated research acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
