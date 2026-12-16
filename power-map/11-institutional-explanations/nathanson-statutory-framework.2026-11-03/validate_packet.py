from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'nathanson-judicial-review-remittal.2026-11-03';H=R/'power-map/handover-overnight-v33.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1846,'Inventory')
 for x in base:verify(x)
 old=read(P/'verification.json');z=subprocess.run([sys.executable,str(P/'validate_packet.py')],capture_output=True,text=True);reproduced=z.returncode==0 and json.loads(z.stdout)==old;need(reproduced,'Predecessor receipt reproduction')
 hv=read(H/'verification.json');need(hv['ok'] and hv['local_links_checked']==245 and hv['protected_files_checked']==1832 and hv['both_Trikafta_receipts_reproduced'],'Handover receipt')
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');verify(ss['retrieval_log']);logs=read(R/ss['retrieval_log']['path']);need(len(logs)==len(ss['sources'])==14 and all(x['status']==200 for x in logs),'Capture scope');texts={};raws={};urls={}
 for s,l in zip(ss['sources'],logs):
  need(s['retrieval']==l and s['id']==l['id'] and s['url']==l['url']==l['final_url'] and not s['governed_archive'],'Provenance')
  for k in ['source','extracted_text']:verify(s[k])
  p=R/s['source']['path'];need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw bytes');e=Extract();raw=p.read_text();e.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(e.parts)).strip();need(fresh==(R/s['extracted_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=fresh;raws[s['id']]=raw;urls[s['id']]=s['url']
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture time')
 stems=['migration-jan','migration-apr','migration-oct','aat','fca-2020','fca-2022','judiciary']
 for stem in stems:need(urls[stem+'-text'] in raws[stem+'-meta'],'Observed document link '+stem)
 aa=read(D/'anchors.json');need(len(aa['ranges'])==40 and not aa['PDF_or_visual_review'],'Anchor scope');verify(aa['inherited_case_anchors_ref']);anchors={}
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.rfind(a['start_marker']) if a['last_occurrence'] else s.index(a['start_marker']);j=s.index(a['end_marker'],i+len(a['start_marker']));q=s[i:j];need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Range '+a['id']);anchors[a['id']]=q
 terms={'migration-apr-500':['(ba) decisions of a delegate of the Minister under subsection 501CA(4) not to revoke','(c) a decision of a delegate of the Minister under subsection 501(3A) to cancel a visa.','(6B)','9 days','(6L)','84 days'],'migration-jan-496':['by writing signed by him or her','directions of the Minister'],'migration-jan-499':['does not empower the Minister to give directions that would be inconsistent with this Act or the regulations','15 sitting days'],'migration-jan-501CA':['invite the person to make representations','another reason why the original decision should be revoked'],'migration-apr-501':['The rules of natural justice','subsection (3) or (3A)'],'aat-24Z':['Migration and Refugee Division'],'aat-25':['An enactment may provide','modify'],'aat-39':['reasonable opportunity','inspect any documents','Subject to sections 35, 36 and 36B'],'aat-43':['affirming','varying','setting aside','remitting'],'aat-43C':['privative clause decision','AAT Act migration decision'],'migration-oct-476A':['Administrative Appeals Tribunal on review under section 500','paragraph 75(v)','Despite any other law','476B Remittal'],'migration-oct-477A':['35 days','interests of the administration of justice','subsection 477(3)'],'fca-2020-23':['in relation to matters in which it has jurisdiction'],'fca-2020-24':['original jurisdiction'],'fca-2020-25':['Full Court'],'fca-2020-28':['affirm, reverse or vary','remit'],'fca-2022-33':['special leave'],'judiciary-35A':['public importance','interests of the administration of justice'],'judiciary-37':['appellate jurisdiction','judgment as ought to have been given in the first instance'],'judiciary-44':['court of a State or court of a Territory','has jurisdiction']}
 for id,vs in terms.items():
  for v in vs:need(v in anchors[id],'Substantive anchor '+id+' '+v)
 cs=aa['comparisons'];need(len(cs)==9 and sum(x['equal_normalized_text'] for x in cs)==8,'Comparison count')
 for c in cs:need((anchors[c['left']]==anchors[c['right']])==c['equal_normalized_text'],'Comparison '+c['left'])
 addition=' (other than the panel established under section 199A)';need(anchors['migration-apr-499'].replace(addition,'')==anchors['migration-jan-499'] and addition in anchors['migration-apr-499'] and cs[1]['difference'],'Specific 499 amendment')
 fw=read(D/'framework.json');es=fw['editions'];need([x['source_id'] for x in es]==stems and [x['id'] for x in es]==['C2019C00046','C2019C00091','C2019C00289','C2018C00172','C2018C00342','C2022C00110','C2022C00081'],'Editions')
 for x in es:
  q=anchors[x['source_id']+'-edition'];need(x['id']+' C'+str(x['compilation']) in q,'Edition ID')
  for k in ['effective_start','effective_end']:
   dt=datetime.fromisoformat(x[k]);need(dt.strftime('%d %B %Y') in q,'Edition dates '+x['source_id'])
 need(fw['canonical_edges_proposed']==[] and len(fw['jurisdiction_chain'])==5 and fw['selected_text_comparison']['different']==1,'Framework scope')
 fs=read(D/'findings.json');ids=[x['id'] for x in fs['rows']];need(ids==['NS-F'+str(i) for i in range(1,9)] and fs['research_only'] and not fs['original_delegations_directions_pleadings_compliance_or_later_merits_verified'] and not fs['inherited_court_source_upgraded'],'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=set(anchors),'Finding anchors')
 dec=read(D/'decisions.json');prev=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in prev.items() if k!='rows'},'Delegated authority/holds');verify(dec['authority_ref']);need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision scope');need(len(dec['retained_holds'])==11,'Holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==14 and sl['new_access_denials']==sl['technical_capture_failures']==0,'Search status');need(not any(sl[k] for k in ['stopped_HighCourt_targets_requested','stopped_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions');need(all(l['url'].startswith('https://www.legislation.gov.au/') for l in logs),'Official sources only')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next task')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls.values(),'Citation target')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':1846,'revision33_links_checked':245,'predecessor_receipt_reproduced':reproduced,'official_HTML_captures':14,'fresh_extractions_reproduced':14,'exact_HTML_ranges':40,'selected_text_comparisons':9,'equal_selected_ranges':8,'different_selected_ranges':1,'accepted_bounded_findings':8,'historical_compilations_checked':7,'Act_families':4,'new_access_denials':0,'stopped_source_retries':0,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped preservation, not full workspace/live database audit or independent legal review.','Temporary current HTML captures, not governed archival; no new PDF or visual review.','Selected Migration volume2 and selected provisions only; not full constitutional, regulations, court-rules or transitional audit.','Original2018cancellation and2021special-leave stage editions not independently established.','Directions, actual signed delegations, pleadings, filing compliance and post-remittal outcomes remain unverified.','Earlier four HighCourt timeouts remain stopped and inherited court evidence remains reference-only.','Mode2assistant research acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
