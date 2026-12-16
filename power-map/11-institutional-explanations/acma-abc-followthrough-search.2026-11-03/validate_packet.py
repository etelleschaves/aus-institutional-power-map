# coding: utf-8
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'acma-abc-statutory-framework.2026-11-03';H=R/'power-map/handover-overnight-v29.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1735,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior==read(P/'verification.json') and prior['ok'],'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['local_links_checked']==225,'v29 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');logs=[]
 for p in ss['retrieval_logs']:verify(p);logs+=read(R/p['path'])
 need(len(logs)==len(ss['sources'])==7,'Sources');texts={};raws={};urls={}
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['retrieval']==l and s['url']==l['url'] and l['status']==200 and not s['governed_archive'],'Provenance')
  for k in ['source','extracted_text']:verify(s[k])
  p=R/s['source']['path'];need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw bytes');a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture time')
  if s['format']=='pdf':
   z=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,check=True);fresh=z.stdout.decode();need(z.stderr.decode()==l['extraction_stderr']==ss['PDF_extraction_warning']=='Syntax Warning: Invalid Font Weight\n','PDF warning retained')
  else:
   raw=p.read_text();ex=Extract();ex.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(ex.parts)).strip();raws[s['id']]=raw
  need(fresh==(R/s['extracted_text']['path']).read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh;urls[s['id']]=s['url']
  need(l['final_url']==('https://www.abc.net.au/about' if s['id']=='ombudsman' else l['url']),'Redirect scope')
 need(sum(s['format']=='html' for s in ss['sources'])==6,'Formats');need(urls['annual-pdf'] in raws['annual-page'],'Observed PDF link')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==3,'HTML ranges');ranges={}
 for a in aa['ranges']:
  tx=texts[a['source_id']];i=tx.index(a['start_marker']);j=tx.index(a['end_marker'],i+len(a['start_marker']));q=tx[i:j];need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Range '+a['id']);ranges[a['id']]=q
 need('Dominion settlement' in ranges['ABCFT-A2'] and 'ACMA' in ranges['ABCFT-A2'] and 'Loading' in ranges['ABCFT-A3'],'Announcement/navigation scope')
 pages=texts['annual-pdf'].split('\f');need(len(pages)-1==284,'PDF pages');need([a['page_1_based'] for a in aa['PDF_pages']]==[1,136,137],'Page anchors')
 for a in aa['PDF_pages']:
  q=pages[a['page_1_based']-1];need(hashlib.sha256(q.encode()).hexdigest()==a['page_text_sha256'],'PDF anchor');ranges[a['id']]=q
 need([a['page_1_based'] for a in aa['visual_review']]==[136,137],'Visual scope')
 for a in aa['visual_review']:verify(a['render'])
 for a in aa['observed_replay_links']:need(a['url'] in raws['replay-page'] and not a['requested'],'Observed unrequested link')
 for p in aa['original_case_refs']:verify(p)
 cov=read(D/'coverage.json');need(cov['PDF_page_count']==284 and cov['visual_pages']==[136,137] and cov['negative_inference_prohibited'],'Coverage bounds')
 for scan in cov['keyword_scans']:
  tx=re.sub(r'\s+',' ',texts[scan['source_id']]).casefold();need(all(tx.count(t)==n for t,n in scan['counts'].items()),'Keyword scan '+scan['source_id'])
 need(cov['keyword_scans'][0]['counts']=={'bi-631':0,'bi 631':0,'big lie':0,'fox news':0,'four corners':10},'Bounded PDF term results')
 q=re.sub(r'\s+',' ',pages[136]);need('four' in q and 'three' in q and 'impartiality' in q and '189' in q and 'Seventy-four' in q,'Aggregate claims');need('still in development' in pages[135] and 'Independent' in pages[135],'Broader reform qualifications')
 obs=cov['annual_report_observations'];need(obs['ACMA_investigations_finalised_reported']==4 and obs['ACMA_investigations_with_breach_reported']==3 and obs['case_specific_mapping'] is None,'Aggregate no case mapping')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['ABCFT-F'+str(i) for i in range(1,6)] and fs['research_only'] and fs['current_disclosure_links_verified'] and fs['case_impartiality_no_breach_preserved'],'Findings');need(not any(fs[k] for k in ['case_specific_correction_or_implementation_verified','formal_recommendation_escalation_verified','absence_of_action_inferred']),'Limits')
 for f in fs['rows']:need(set(f['anchor_ids'])<=set(ranges) and bool(f['qualification']),'Qualified references')
 inherited=read(P/'framework.json')['inherited_case'];need(inherited['standard_outcomes']['no_breach']==['2.1','4.1','4.5','5.2','5.3','5.8'],'Case no-breach preserved')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([d['finding_id'] for d in dec['rows']]==fids and all(d['status']=='accepted_bounded_research' for d in dec['rows']),'Acceptance')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and len(sl['queries'])==9 and sl['new_access_denials']==0 and len(sl['unreadable_portal_pages'])==3,'Search log');need(not any(sl[k] for k in ['denied_or_timed_out_ACMA_sources_retried','ACMA_release_link_followed','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Actions')
 n=read(D/'next-step.json');need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and n['new_primary_lead']==aa['observed_replay_links'][0]['url'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in urls.values(),'Citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision29_links_checked':225,'successful_captures':7,'HTML_captures':6,'PDF_captures':1,'fresh_extractions_reproduced':7,'HTML_ranges':3,'PDF_page_anchors':3,'visual_pages_reviewed':2,'PDF_pages_total':284,'keyword_scans_reproduced':3,'observed_unrequested_replay_links':3,'search_queries_recorded':9,'accepted_bounded_findings':5,'case_specific_correction_or_implementation_verified':False,'absence_of_action_inferred':False,'new_source_denials':0,'ACMA_stopped_sources_retried':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped preservation, not full workspace/live database audit.','Current temporary captures, not governed archives or original publication snapshots.','PDF font warning preserved; two visual pages, not whole-document visual/OCR audit.','Portal unreadable; current complaints categories not hydrated; corrections archive not exhaustively searched.','Observed current disclosure and attributed aggregates are not case-specific corrective implementation.','Assistant delegated acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
