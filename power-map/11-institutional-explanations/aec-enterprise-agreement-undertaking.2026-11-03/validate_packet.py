"""Reproduce scoped preservation, extraction and evidence-reference checks offline."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import hashlib,json,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
H=R/'power-map/handover-overnight-v35.2026-11-03'
P=D.parent/'ombudsman-statutory-framework.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1885,'Inventory')
 for x in base:verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1882 and hv['local_links_checked']==255 and hv['both_Ombudsman_receipts_reproduced'],'v35 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');verify(ss['retrieval_log']);logs=read(R/ss['retrieval_log']['path'])
 need(len(logs)==len(ss['sources'])==4 and all(l['status']==200 for l in logs),'Capture scope')
 texts={};raws={};urls={}
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['retrieval']==l and s['url']==l['url']==l['final_url'] and not s['governed_archive'],'Provenance')
  for k in ['source','extracted_text']:verify(s[k])
  p=R/s['source']['path'];need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw bytes')
  if s['format']=='pdf':
   z=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,check=True);fresh=z.stdout.decode();need(z.stderr.decode()==l['extraction_stderr'],'PDF extraction stderr')
   need(l['extraction_stderr']==('Syntax Warning: Invalid Font Weight\n'*32 if s['id']=='annual' else ''),'Warning scope')
  else:
   raw=p.read_text();e=Extract();e.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(e.parts)).strip();raws[s['id']]=raw
  need(fresh==(R/s['extracted_text']['path']).read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh;urls[s['id']]=s['url']
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture time')
 need(texts['undertaking']=='\f','Image-only undertaking; no invented OCR')
 for sid in ['agreement','undertaking']:need(urls[sid].split('/')[-1] in raws['landing'],'Observed PDF link')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==1 and len(aa['PDF_pages'])==17 and aa['PDF_page_counts']=={'agreement':82,'undertaking':1,'annual':180},'Anchor scope');anchors={}
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.index(a['start_marker']);j=s.index(a['end_marker'],i);q=s[i:j];need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'HTML range');anchors[a['id']]=q
 for sid,n in aa['PDF_page_counts'].items():need(len(texts[sid].split('\f'))-1==n,'PDF page count '+sid)
 for a in aa['PDF_pages']:
  q=texts[a['source_id']].split('\f')[a['page_1_based']-1];need(hashlib.sha256(q.encode()).hexdigest()==a['page_text_sha256'],'Page anchor '+a['id']);anchors[a['id']]=re.sub(r'\s+',' ',q)
 need([(v['source_id'],v['page_1_based']) for v in aa['visual_review']]==[('undertaking',1),('agreement',2),('agreement',8),('agreement',66),('annual',83),('annual',155)],'Visual scope')
 for v in aa['visual_review']:
  verify(v['render']);need(v['review_mode']=='assistant_manual_visual_review' and not v['independent_review'],'Manual attribution');anchors[v['id']]=v['observation']
 terms={'agreement-P8':['section 183','7 days after approval','28 February 2027'],'agreement-P9':['genuinely agreed','better off overall','in writing'],'agreement-P10':['at least every 12 months','14 days','28 days'],'agreement-P20':['$111.25','completed 10 days'],'agreement-P39':['is entitled to be paid'],'agreement-P40':['clauses 254 to 256'],'agreement-P56':['representation from a person of their choice'],'agreement-P62':['genuine opportunity','considering feedback'],'agreement-P63':['beyond the reasonable control','appoint a representative'],'agreement-P64':['confidential or commercially sensitive','taken not to apply'],'agreement-P65':['may establish','NES'],'agreement-P66':['arbitrate the dispute','binding on the parties'],'agreement-P67':['reasonable paid time','operational requirements'],'agreement-P68':['APS Code of Conduct'],'annual-P83':['44 AEC','30 June 2024','outlined in a Collective','Determination.'],'annual-P155':['Individual Flexibility Agreement','43','984','1,027','1,043'],'landing-A1':['6 May 2024']}
 for id,vs in terms.items():
  for v in vs:need(v in anchors[id],'Substantive anchor '+id+' '+v)
 m=read(D/'mechanism.json');need(len(m['actors'])==4 and [s['date'] for s in m['stages']]==['2024-03-21',None,'2024-05-06','2024-06-30'],'Actors/stages')
 for s in m['stages']:need(s['anchor_id'] in anchors and s['limit'],'Stage qualification')
 need([c['clause'] for c in m['corrections']]==[75,239,248,413] and all(c['agreement_anchor'] in anchors for c in m['corrections']),'Corrections')
 need(m['discrepancies']==[{'id':'IFA-count','narrative':44,'table37':43,'resolved':False,'scope':'Narrative asat30June2024 refers toTable37currentreportperiod; no correction or different denominator supplied. Keep both; do not treat tablecategories as disjoint legal coverage or infer exclusion ofIFAemployees fromEA.'}],'Count discrepancy')
 need(len(m['gaps'])==6 and m['canonical_edges_proposed']==[],'Gaps/no edges')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['EA-F'+str(i) for i in range(1,7)] and fs['research_only'] and fs['original_FWC_approval_historical_law_or_individual_performance_verified'] is False,'Finding limits')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=set(anchors),'Finding references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==fids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==4 and sl['technical_capture_timeouts']==sl['new_access_denials']==0,'Search scope');need(not any(sl[k] for k in ['stopped_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['user_decision_required_now'],'Next scope')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls.values(),'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet file count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision35_links_checked':255,'prior_Ombudsman_validation':'Pinned v35 receipt records both Ombudsman receipts reproduced; no redundant rerun for distinct case.','official_captures':4,'fresh_extractions_reproduced':4,'HTML_ranges':1,'PDF_page_anchors':17,'PDF_page_counts':aa['PDF_page_counts'],'visual_pages_reviewed':6,'accepted_bounded_findings':6,'unresolved_source_count_discrepancies':1,'technical_capture_timeouts':0,'new_access_denials':0,'stopped_source_retries':0,'original_FWC_approval_historical_law_or_individual_performance_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped preservation, not full workspace/live database audit.','Four temporary working captures, not governed archives.','Six manual visual reviews; validator verifies image hashes and attribution, not independently their semantic interpretation.','Undertaking has no extracted text; annual-report font warnings preserved; selected pages reviewed, not exhaustive legal or employment audit.','Original approval, undertaking acceptance, union notice, exact commencement, original delegations and individual compliance/performance unverified.','Annual-report narrative 44 and table 43 discrepancy unresolved.','Assistant delegated research acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
