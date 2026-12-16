"""Offline capture, anchor, transition and preservation checks; no AEC event verification."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,date
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'aec-agreement-approval-search.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1906,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output([sys.executable,str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json') and prior['revision35_links_checked_via_predecessor']==255,'Predecessor receipt')
 ss=read(D/'sources.json');verify(ss['retrieval_log']);verify(ss['sandbox_attempt_log']);logs=read(R/ss['retrieval_log']['path']);sand=read(R/ss['sandbox_attempt_log']['path']);good=[x for x in logs if x['status']==200];bad=[x for x in logs if x['status']!=200]
 need(len(good)==len(ss['sources'])==6 and len(bad)==1 and bad[0]['id']=='c57-v4' and bad[0]['error']=='HTTP Error 404: Not Found' and 'path' not in bad[0],'Capture scope')
 need(len(sand)==3 and all('nodename nor servname' in x['error'] and 'path' not in x for x in sand),'Sandbox DNS attempts')
 texts={};urls=[]
 for s,l in zip(ss['sources'],good):
  need(s['retrieval']==l and s['id']==l['id'] and s['url']==l['url']==l['final_url'] and not s['governed_archive'],'Provenance')
  verify(s['source']);verify(s['normalized_text']);p=R/s['source']['path'];need(p.stat().st_size==l['bytes'] and sha(p)==l['sha256'],'Source bytes')
  e=Extract();e.feed(p.read_text());q=re.sub(r'\s+',' ',' '.join(e.parts)).strip();need(q==(R/s['normalized_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=q;urls.append(s['url'])
 for l in logs+sand:
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Truthful capture time')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==35 and aa['visual_pages_reviewed']==0,'Anchor scope');qs={}
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.rfind(a['start_marker']) if a['occurrence']=='last' else s.find(a['start_marker']);j=s.find(a['end_marker'],i+len(a['start_marker']));q=s[i:j];need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Anchor '+a['id']);qs[a['id']]=q
 need([x['section'] for x in aa['comparisons']]==['s54','s183','s190','s191'],'Comparison scope')
 for x in aa['comparisons']:need(x['equal']==(qs[x['left']].strip()==qs[x['right']].strip()),'Text comparison')
 need([x['equal'] for x in aa['comparisons']]==[False,True,True,True],'Expected qualified comparison')
 need(qs['c49-s54'].split('(2)')[0]==qs['c57-s54'].split('(2)')[0] and 'subsection 278(1A)' in qs['c57-s54'] and 'subsection 278(1A)' not in qs['c49-s54'],'Commencement/cessation distinction')
 terms={'c57-metadata':['27 February 2024 - 08 June 2024'],'c49-metadata':['26 March 2023 - 05 June 2023'],'c57-v1-front':['Registered: 28 February 2024','in 3 volumes'],'c49-v1-front':['Registered: 31 March 2023'],'c57-s182':['majority','valid vote'],'c57-s185':['signed copy','14 days','fair to extend'],'c57-s186':['section 187','better off overall test','4 years','representation'],'c57-s190':['written undertaking','financial detriment','substantial changes','sought the views','signing'],'c57-s191':['after accepting an undertaking','taken to be a term'],'c57-s201':['notice under subsection 183(1)','Approval decision to note undertakings'],'c57-s54':['7 days after','later day','ceases to operate'],'c57-s52':['in operation','covers'],'c57-s183':['before the FWC approves'],'transition-genuine':['notification time occurs before','as if the amendments had not been made'],'transition-BOOT':['made on and after'],'amending-commencement':['Part 14','Part 16','6 June 2023'],'amending-table-limit':['not part of this Act'],'c49-s180':['7 ‑ day period','access period'],'c49-s188':['minor procedural or technical errors','not likely to have been disadvantaged'],'c57-s188':['statement of principles','sufficient interest','minor procedural or technical errors'],'c57-s189':['exceptional circumstances','public interest'],'c57-s193':['Test time']}
 for id,vs in terms.items():
  for v in vs:need(v in qs[id],'Substantive anchor '+id+' '+v)
 f=read(D/'framework.json');eds=f['historical_editions'];need([e['compilation'] for e in eds]==[57,49] and [e['register_id'] for e in eds]==['C2024C00062','C2023C00072'],'Editions')
 for day in ['2024-03-21','2024-04-15','2024-04-22']:need(eds[0]['period_start']<=day<=eds[0]['period_end'],'Date coverage only')
 need(f['amending_act']['commencement_date']=='2023-06-06' and f['transition']['selected_AEC_genuine_agreement_regime'] is None and not f['transition']['notification_time_verified'] and not f['transition']['agreement_making_time_verified'],'Transition qualification')
 need(f['preserved_discrepancy']=={'narrative':44,'table37':43,'resolved':False} and f['canonical_edges_proposed']==[],'No inference/application')
 fs=read(D/'findings.json');ids=[x['id'] for x in fs['rows']];need(ids==['AECLAW-F'+str(i) for i in range(1,8)] and fs['research_only'] and fs['AEC_approval_acceptance_commencement_or_individual_performance_verified'] is False,'Findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=set(qs),'Finding anchors')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['sandbox_attempts']==sand and sl['successful_captures']==6 and sl['HTTP404_targets']==1 and sl['new_access_denials']==0,'Search log');need(not any(sl[k] for k in ['stopped_FWC_targets_requested','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and nxt['case_approval_chain_paused'] and not nxt['application_authorized'] and not nxt['user_decision_required_now'],'Next scope')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls,'Source link')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':prior['ok'],'revision35_links_checked_via_predecessor':255,'official_HTML_captures':6,'fresh_extractions_reproduced':6,'exact_text_ranges':35,'selected_comparisons':4,'equal_comparisons':3,'unequal_comparisons':1,'historical_compilations':2,'amending_Acts':1,'PDF_or_visual_pages':0,'accepted_bounded_findings':7,'initial_sandbox_DNS_failures':3,'missing_volume_HTTP404':1,'new_access_denials':0,'stopped_FWC_requests':0,'AEC_approval_acceptance_commencement_or_individual_performance_verified':False,'AEC_transition_regime_selected':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Selected historical statutory framework, not complete regulations/principles or legal advice.','Case notification, making, approval, acceptance, union notice and commencement unverified.','44/43 reported-count discrepancy unresolved; no individual compliance or performance proof.','Temporary working captures, not governed archives.','Assistant delegated research acceptance, not independent or individual user review.','Scoped preservation and inherited links, not whole workspace/live database audit.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
