# coding: utf-8
from pathlib import Path
from datetime import datetime,date
from html.parser import HTMLParser
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'aec-delegation-search.2026-11-03';H=R/'power-map/handover-overnight-v25.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1635,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1632 and hv['local_links_checked']==205 and hv['dated_case_packets_indexed']==79,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');sources=ss['sources'];need([s['id'] for s in sources]==['initial','review'],'Source IDs');verify(ss['retrieval_log']);logs=read(Path(ss['retrieval_log']['path']));need(len(logs)==2,'Capture count');texts={}
 for x in ss['project_inputs']:verify(x)
 for s,l in zip(sources,logs):
  need(s['url']==l['url']==l['final_url'] and s['url'].startswith('https://takeovers.gov.au/reasons-decisions/2024-atp-') and s['retrieval']==l and l['status']==200 and not s['governed_archive'],'Source/capture status')
  verify(s['source']);verify(s['normalized_text']);p=Path(s['source']['path']);need(l['path']==str(p) and l['sha256']==sha(p) and l['bytes']==p.stat().st_size,'Capture metadata')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture chronology')
  ex=Extract();ex.feed(p.read_text());fresh=re.sub(r'\s+',' ',' '.join(ex.parts)).strip();tx=Path(s['normalized_text']['path']).read_text();need(fresh==tx,'Fresh extraction '+s['id']);texts[s['id']]=tx
 aa=read(D/'anchors.json');need(len(aa['rows'])==8 and aa['visual_review']==[],'Anchor count');ranges={}
 for a in aa['rows']:
  tx=texts[a['source_id']];start=tx.index(a['start_marker']);end=tx.index(a['end_marker'],start+len(a['start_marker']));q=tx[start:end];need(start==a['start_character'] and end==a['end_character_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['range_sha256'],'Anchor '+a['id']);ranges[a['id']]=q
 need(len(ranges)==8,'Unique anchors')
 # Verify materially different procedural stages from the actual reasons, not only metadata.
 need('decided not to conduct proceedings' in ranges['initial-decision'] and 'do not (and do not need to) consider whether to make any interim or final orders' in ranges['initial-decision'],'Initial disposition')
 need('Acting President granted her consent' in ranges['review-consent'] and 'appropriate in the circumstances of this matter to conduct proceedings' in ranges['review-process'],'Review process')
 need('declined to make a declaration' in ranges['review-decision'] and 'make no final orders, including as to costs' in ranges['review-decision'],'Review disposition')
 need('Assuming no other shareholders participate' in ranges['initial-offer'] and '99.2468%' in ranges['initial-offer'],'Conditional control scenario')
 need('It did not alter our view' in ranges['review-submission'],'Participation/influence distinction')
 need('Should Rio proceed to compulsory acquisition' in ranges['review-benefits'],'Conditional later mechanism')
 mech=read(D/'mechanism.json');expected={'initial_decision':'2024-09-24','initial_reasons_to_parties':'2024-10-07','initial_reasons_published':'2024-10-10','review_conduct_notified':'2024-10-04','review_brief':'2024-10-07','review_decision':'2024-10-14','review_reasons_to_parties':'2024-11-11','review_reasons_published':'2024-11-15'}
 for k,v in expected.items():need(mech[k]==v,'Date field '+k)
 for sid,strings in [('initial',['Decision dated 24 September 2024','Reasons given to parties on 7 October 2024','Reasons published 10 October 2024']),('review',['Friday, 4 October 2024','Monday, 7 October 2024','Decision dated 14 October 2024','Reasons given to parties 11 November 2024','Reasons published 15 November 2024'])]:
  for s in strings:need(s in texts[sid],'Source date '+s)
 need(date.fromisoformat(mech['review_conduct_notified'])<date.fromisoformat(mech['initial_reasons_to_parties'])<date.fromisoformat(mech['review_decision']),'Process chronology');need(mech['research_only'] and mech['canonical_edges_proposed']==[] and len(mech['actors'])==8,'Mechanism scope')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['ERA-F'+str(i) for i in range(1,6)] and all(v is False for k,v in fs.items() if k!='rows'),'Findings scope')
 for f in fs['rows']:need(set(f['anchor_ids'])<=set(ranges) and bool(f['qualification']),'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([r['finding_id'] for r in dec['rows']]==fids and all(r['status']=='accepted_bounded_research' for r in dec['rows']),'Decision scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==2 and sl['new_access_denials']==0 and sl['inherited_stops_preserved'],'Source boundaries');need(not any(sl[k] for k in ['denied_targets_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Action scope')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','user_decision_required_now']),'Next scope')
 links=[];urls={s['url'] for s in sources}
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in urls,'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision25_links_checked':205,'official_HTML_captures_verified':2,'fresh_extractions_reproduced':2,'exact_text_anchors_verified':8,'visual_pages_reviewed':0,'accepted_bounded_findings':5,'process_dates_checked':8,'historical_law_independently_verified':False,'transaction_or_delivery_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped inventory, not full workspace/live database audit.','Current temporary HTML captures, not governed archives or historical snapshots; no PDF/visual comparison.','Published procedural decisions and attributed accounts only, no independent historical-law check or private material.','No transaction completion, acquisition, payment, rehabilitation or later-case-history verification.','Assistant delegated acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
