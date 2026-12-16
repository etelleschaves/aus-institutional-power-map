from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'ombudsman-income-apportionment.2026-11-03';H=R/'power-map/handover-overnight-v34.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1871,'Inventory')
 for x in base:verify(x)
 old=read(P/'verification.json');z=subprocess.run([sys.executable,str(P/'validate_packet.py')],capture_output=True,text=True);reproduced=z.returncode==0 and json.loads(z.stdout)==old;need(reproduced,'Predecessor receipt reproduction')
 hv=read(H/'verification.json');need(hv['ok'] and hv['local_links_checked']==250 and hv['protected_files_checked']==1857 and hv['both_Nathanson_receipts_reproduced'],'Handover receipt')
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');verify(ss['retrieval_log']);logs=read(R/ss['retrieval_log']['path']);need(len(logs)==len(ss['sources'])==8 and all(x['status']==200 for x in logs),'Capture scope');texts={};raws={};urls={}
 for s,l in zip(ss['sources'],logs):
  need(s['retrieval']==l and s['id']==l['id'] and s['url']==l['url']==l['final_url'] and not s['governed_archive'],'Provenance')
  for k in ['source','extracted_text']:verify(s[k])
  p=R/s['source']['path'];need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw bytes');e=Extract();raw=p.read_text();e.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(e.parts)).strip();need(fresh==(R/s['extracted_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=fresh;raws[s['id']]=raw;urls[s['id']]=s['url']
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture time')
 stems=['feb','jul','aug','dec']
 for stem in stems:need(urls[stem+'-text'] in raws[stem+'-meta'],'Observed document link '+stem)
 aa=read(D/'anchors.json');need(len(aa['ranges'])==52 and not aa['PDF_or_visual_review'],'Anchor scope');verify(aa['inherited_case_anchors_ref']);anchors={}
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.rfind(a['start_marker']) if a['last_occurrence'] else s.index(a['start_marker']);j=s.index(a['end_marker'],i+len(a['start_marker']));q=s[i:j];need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Range '+a['id']);anchors[a['id']]=q
 terms={'5':['of his or her own motion','a matter of administration','action taken by a Minister','action taken by a delegate'],'8':['before commencing an investigation','shall be conducted in private','opportunities to appear','either orally or in writing','inform that Minister accordingly'],'9':['notice in writing served on the person','reason to believe','not entitled to require','does not otherwise affect a claim of legal professional privilege'],'11A':['fails to comply','Federal Court of Australia','informed the Minister in writing'],'15':['should be cancelled or varied','shall report accordingly','any recommendations','proposes to take','Minister concerned'],'16':['within a reasonable time','may inform the Prime Minister','shall have regard to any comments'],'17':['has acted under subsection 16(1)','may also forward'],'19':['15 sitting days','after the Minister receives','subsection 8(5)'],'34':['by instrument in writing','other than his or her powers under sections 15, 16, 17, 19 and 20ZJ','instrument of delegation or a copy'],'35':['Subject to this section','a certificate in writing'],'35A':['Subject to sections 35B and 35C','public interest','likely to interfere','subsection 8(5)','fair and reasonable','notwithstanding subsection 8(2)'],'36':['when so required in pursuance of this Act','reasonable excuse']}
 for stem in stems:
  for sec,vs in terms.items():
   for v in vs:need(v in anchors[stem+'-'+sec],'Substantive anchor '+stem+'-'+sec+' '+v)
 fw=read(D/'framework.json');es=fw['editions'];need([x['source_id'] for x in es]==stems and [x['id'] for x in es]==['C2021C00508','C2023C00177','C2023C00218','C2023C00291'],'Editions')
 for x in es:
  q=anchors[x['source_id']+'-edition'];need(x['id']+' C'+str(x['compilation']) in q,'Edition ID')
  for k in ['effective_start','effective_end']:need(datetime.fromisoformat(x[k]).strftime('%d %B %Y') in q,'Edition dates '+x['source_id'])
  dt=datetime.fromisoformat(x['compilation_registered']);need('Registered: '+str(dt.day)+' '+dt.strftime('%B %Y') in texts[x['source_id']+'-text'],'Compilation registration')
 need(fw['canonical_edges_proposed']==[] and len(fw['mechanisms'])==7 and fw['section8_reconciliation'],'Framework scope')
 fs=read(D/'findings.json');ids=[x['id'] for x in fs['rows']];need(ids==['OS-F'+str(i) for i in range(1,8)] and fs['research_only'] and not fs['original_notices_delegations_transmission_or_remediation_verified'] and not fs['inherited_case_source_upgraded'],'Finding scope')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=set(anchors),'Finding anchors')
 dec=read(D/'decisions.json');prev=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in prev.items() if k!='rows'},'Authority/holds');verify(dec['authority_ref']);need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision scope');need(len(dec['retained_holds'])==11,'Holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==8 and sl['new_access_denials']==sl['technical_capture_failures']==0,'Search status');need(not any(sl[k] for k in ['stopped_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions');need(all(l['url'].startswith('https://www.legislation.gov.au/') for l in logs),'Official sources only')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next task')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls.values(),'Citation target')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':1871,'revision34_links_checked':250,'predecessor_receipt_reproduced':reproduced,'official_HTML_captures':8,'fresh_extractions_reproduced':8,'exact_HTML_ranges':52,'accepted_bounded_findings':7,'historical_compilations_checked':4,'new_access_denials':0,'stopped_source_retries':0,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped preservation, not full workspace/live database audit or independent legal review.','Temporary current HTML captures, not governed archival; no new PDF or visual review.','Selected Act provisions, not comprehensive regulations/classification/other enabling or transitional audit.','Original notices, service, delegation, minister/Parliament transmission and disclosure compliance unverified.','Agency acceptance remains attributed; actual remedies/outcomes unproved.','Earlier report/release403s and DSStimeout remain stopped; case evidence not upgraded.','Assistant mode2 research acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
