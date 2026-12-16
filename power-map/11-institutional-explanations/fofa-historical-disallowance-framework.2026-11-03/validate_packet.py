# coding: utf-8
from pathlib import Path
from datetime import datetime,date
from html.parser import HTMLParser
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'fofa-disallowance-regulatory-response.2026-11-03';H=R/'power-map/handover-overnight-v22.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class Extract(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip-=1
 def handle_data(self,s):
  if not self.skip:self.parts.append(s)
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1582,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['local_links_checked']==191,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');sources=ss['sources'];need([s['id'] for s in sources]==['series','historical-meta','historical-text'],'Source IDs');logs=[];texts={}
 for x in ss['retrieval_logs']:verify(x);logs+=read(Path(x['path']))
 need(len(logs)==3,'Capture count')
 for s,l in zip(sources,logs):
  need(s['url']==l['url'] and s['url'].startswith('https://www.legislation.gov.au/') and s['retrieval']==l and l['status']==200 and not s['governed_archive'],'Source/capture status')
  verify(s['source']);verify(s['normalized_text']);p=Path(s['source']['path']);need(l['path']==str(p) and l['sha256']==sha(p) and l['bytes']==p.stat().st_size,'Capture metadata')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture chronology')
  ex=Extract();ex.feed(p.read_text());fresh=re.sub(r'\s+',' ',' '.join(ex.parts)).strip();tx=Path(s['normalized_text']['path']).read_text();need(fresh==tx,'Fresh extraction '+s['id']);texts[s['id']]=tx
 aa=read(D/'anchors.json');need(len(aa['rows'])==15 and aa['visual_review']==[],'Anchor count');anchors={a['id'] for a in aa['rows']};need(len(anchors)==15,'Anchor uniqueness')
 for a in aa['rows']:
  tx=texts[a['source_id']];start=tx.rindex(a['start_marker']) if a['use_last_start'] else tx.index(a['start_marker']);end=len(tx) if a['end_marker'] is None else tx.index(a['end_marker'],start+len(a['start_marker']));q=tx[start:end].strip();need(start==a['start_character'] and start+len(q)==a['end_character_exclusive'] and q==a['excerpt'] and hashlib.sha256(q.encode()).hexdigest()==a['excerpt_sha256'],'Anchor '+a['id'])
 need('01 Jul 2014 - 17 Jun 2015 C30 C2014C00407' in texts['series'] and 'C2014C00407 C30 01 July 2014 - 17 June 2015' in texts['historical-meta'],'Independent edition interval')
 need('Compilation start date: 1 July 2014' in texts['historical-text'] and 'prepared on 15 July 2014' in texts['historical-text'],'Compilation text')
 need(sources[2]['url'] in Path(sources[1]['source']['path']).read_text(),'Observed metadata-to-text link')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['FOFAL-F'+str(i) for i in range(1,9)] and fs['historical_general_framework_verified'] and all(v is False for k,v in fs.items() if k not in ['rows','historical_general_framework_verified']),'Finding scope')
 for f in fs['rows']:need(set(f['anchor_ids'])<=anchors and f['qualification'],'Finding refs')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([r['finding_id'] for r in dec['rows']]==fids and all(r['status']=='accepted_bounded_research' for r in dec['rows']),'Decision scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 fw=read(D/'framework.json');verify(fw['inherited_packet']);ed=fw['edition'];need(ed['compilation']=='C2014C00407' and ed['number']==30 and ed['title']=='Legislative Instruments Act 2003' and ed['from']=='2014-07-01' and ed['through']=='2015-06-17','Edition identity');need(fw['scope_dates']==['2014-11-19','2014-12-16'] and all(date.fromisoformat(ed['from'])<=date.fromisoformat(d)<=date.fromisoformat(ed['through']) for d in fw['scope_dates']),'Event version coverage');need(fw['research_only'] and fw['canonical_edges_proposed']==[],'Framework scope')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==3 and sl['new_access_denials']==0 and sl['inherited_stops']==read(P/'search-log.json')['access_stops'],'Source boundaries');need(not any(sl[k] for k in ['denied_targets_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Action scope')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','user_decision_required_now','stopped_sources_reopened']),'Next scope')
 links=[];urls={s['url'] for s in sources}
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in urls,'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision22_links_checked':191,'official_HTML_captures_verified':3,'fresh_extractions_reproduced':3,'exact_text_anchors_verified':15,'visual_pages_reviewed':0,'accepted_bounded_findings':8,'historical_edition':'C2014C00407 (C30), 1 July 2014–17 June 2015','retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped inventory, not full workspace/live database audit.','Current temporary historical-text captures, not historical snapshots or governed archives.','General statutory mechanism verified, not FOFA-specific procedural events, revival inventory or remaking compliance.','No independent historical Acts Interpretation Act accrued-right/liability analysis.','No implementation, enforcement or outcome verification.','Assistant delegated acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
