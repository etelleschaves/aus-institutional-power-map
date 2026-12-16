"""Offline edition, source provenance, comparison and scoped preservation checks."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,date
import json,hashlib,re,subprocess,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'atsb-wallan-safety-recommendation.2026-11-03';T=Path('/tmp/maw-atsb-statute-20261103')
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
def page_body(q):
 ls=q.splitlines();start=next(i for i,s in enumerate(ls) if re.match(r'^Section \d',s.strip()))+1;end=next(i for i,s in enumerate(ls[start:],start) if 'Transport Safety Investigation Act 2003' in s)
 return re.sub(r'\s+',' ',' '.join(ls[start:end])).strip()
def check():
 errors=[]
 def need(b,msg):
  if not b:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2079,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 spec=importlib.util.spec_from_file_location('prev_atsb_statute',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior==read(P/'verification.json') and prior['ok'],'Prior ATSB/CGC/TPB/Census receipts')
 src=read(D/'sources.json');assert src['retrieval_log']['path']==str(T/'retrieval-log.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==len(src['sources'])==4,'Source count');texts={}
 for s,l in zip(src['sources'],logs):
  need(s['retrieval']==l and s['url']==l['url']==l['final_url'] and l['status']==200 and not s['governed_archive'],'Provenance');need(s['url'].startswith('https://www.legislation.gov.au/'),'Official sources')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Capture timestamps')
  for k in ['source','normalized_text']:
   assert Path(s[k]['path']).parent==T;verify(s[k])
  p=Path(s['source']['path']);need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw capture')
  if p.suffix=='.pdf':q=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode()
  else:
   e=Extract();e.feed(p.read_text());q=re.sub(r'\s+',' ',' '.join(e.parts)).strip()
  need(q==Path(s['normalized_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=q
 aa=read(D/'anchors.json');need(len(aa['pages'])==46 and len(aa['ranges'])==2 and len(aa['visual_review'])==3,'Anchor counts');qs={};ps={k:texts[k].split('\f') for k in ['act9','act10']}
 need(len(ps['act9'])==96 and len(ps['act10'])==97,'PDF page counts')
 for a in aa['pages']:
  q=ps[a['source_id']][a['physical_page_1based']-1];need(hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'PDF anchor');qs[a['id']]=re.sub(r'\s+',' ',q)
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.index(a['start_marker']);j=s.index(a['end_marker'],i);q=s[i:j];need((i,j)==(a['start'],a['end_exclusive']) and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Metadata range');qs[a['id']]=q
 for v in aa['visual_review']:
  assert Path(v['image']['path']).parent==T;verify(v['image'])
 for k in ['receipt','process']:verify(aa['inherited_evidence'][k])
 comp=read(D/'comparison.json');need(len(comp['rows'])==16 and comp['all_selected_equal'],'Comparison scope')
 for row in comp['rows']:
  bs={k:page_body(ps[k][row['physical_page_1based']-1]) for k in ['act9','act10']};need(bs['act9']==bs['act10'] and row['equal'],'Body continuity')
  for k,b in bs.items():need(hashlib.sha256(b.encode()).hexdigest()==row[k+'_sha256'],'Comparison hash')
 checks={'edition9-scope':['C2016C00617 C09 10 March 2016 - 19 March 2024'],'edition10-scope':['C2024C00120 C10 20 March 2024'],'act9-p48':['be in the form prescribed by the regulations'],'act10-p48':['contain the information prescribed by the regulations']}
 for k in ['act9','act10']:
  checks.update({k+'-p23':['making safety recommendations','independently investigating'],k+'-p24':['not functions of the ATSB','does not prevent the prosecution','Subject to section 21'],k+'-p40':['directed in writing by the Minister','must decide'],k+'-p44':['as soon as practicable','safety recommendations'],k+'-p45':['within 90 days','proposes to take','reasons why','30 penalty units'],k+'-p46':['on a confidential basis','preparing submissions','taking steps to remedy'],k+'-p47':['not admissible','does not apply to a coronial inquiry'],k+'-p80':['other than the power to publish a report under section 25','criteria prescribed'],k+'-p18':['does not make the Crown liable to be prosecuted']})
 for k,vs in checks.items():
  for v in vs:need(v in qs[k],'Source substance '+k+' '+v)
 ed=src['editions'];need([(x['compilation'],x['registered']) for x in ed]==[('C2016C00617','2016-06-09'),('C2024C00120','2024-04-05')],'Edition identity')
 need(ed[0]['effective_from']<='2023-08-09'<=ed[0]['effective_through'] and ed[1]['effective_from']<='2025-07-22','Temporal fit')
 fs=read(D/'findings.json');ids=[f['id'] for f in fs['rows']];need(fs['research_only'] and ids==['ATSBS'+str(i) for i in range(1,7)],'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=set(qs),'Finding references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 proc=read(D/'process.json');verify(proc['inherited_process_pin']);need(proc['inherited_case_process']==read(P/'process.json'),'Case fields unchanged');need(proc['historical_selected_framework_verified'] and proc['response_period_days']==90,'Qualified framework')
 need(not any(proc[k] for k in ['response_timeliness_verified','actual_delegation_verified','actual_cooperation_arrangement_verified','statutory_closure_category_established','independent_implementation_verified','outcomes_verified','canonical_application']),'Non-inference')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==4 and sl['failed_captures']==sl['new_access_denials']==sl['stopped_source_requests']==0,'Search limits');need(not any(sl[k] for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next boundary');pl=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in src['sources']},'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Packet link');pl.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==11,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':2079,'prior_ATSB_CGC_TPB_Census_receipts_reproduced':prior==read(P/'verification.json'),'handover41_links_checked':prior['handover41_links_checked'],'new_official_captures':4,'fresh_extractions_reproduced':4,'PDF_page_anchors':46,'HTML_ranges':2,'PDF_visual_pages':3,'selected_page_body_matches':16,'accepted_bounded_findings':6,'failed_captures':0,'new_access_denials':0,'stopped_source_requests':0,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(pl),'limits':['Scoped inventory, not whole workspace/live database.','Selected Act framework and16 page-body comparison, not whole-Act equivalence or comprehensive regulations/modifications/savings audit.','Prior ATSB case reference-only; three stopped captures not retried.','No original response, timeliness, actual delegation/cooperation, independent implementation or measured safety outcome verified.','Case typo and separate receipt dates retained. Temporary captures, not governed archives; assistant delegated research acceptance.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
