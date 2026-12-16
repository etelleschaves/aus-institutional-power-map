from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,date
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'apvma-chlorthal-cancellation.2026-11-03';H=R/'power-map/handover-overnight-v31.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1796,'Inventory')
 for x in base:verify(x)
 z=subprocess.run([sys.executable,str(P/'validate_packet.py')],capture_output=True,text=True);need(z.returncode==0 and z.stderr=='','Predecessor check');need(json.loads(z.stdout)==read(P/'verification.json'),'Predecessor receipt reproduced')
 hv=read(H/'verification.json');need(hv['ok'] and hv['local_links_checked']==235 and hv['both_FSANZ_receipts_reproduced'],'v31 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');logs=[]
 for x in ss['retrieval_logs']:verify(x);logs+=read(R/x['path'])
 verify(ss['inherited_sources']);verify(ss['inherited_anchors']);need(len(logs)==len(ss['sources'])==9,'Sources');texts={};raws={};urls={}
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['retrieval']==l and s['url']==l['url']==l['final_url'] and l['status']==200 and s['format']=='html' and not s['governed_archive'],'Provenance')
  for k in ['source','extracted_text']:verify(s[k])
  p=R/s['source']['path'];need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Source bytes')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture time')
  raw=p.read_text();e=Extract();e.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(e.parts)).strip();need(fresh==(R/s['extracted_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=fresh;raws[s['id']]=raw;urls[s['id']]=s['url']
 f=read(D/'framework.json');eds=f['historical_editions'];need([e['compilation_id'] for e in eds]==['C2022C00347','C2024C00084','C2020C00221'],'Editions')
 for e in eds:
  n=e['id'];need(e['metadata_marker'] in texts[n+'-meta'] and urls[n+'-text'] in raws[n+'-meta'],'Observed dated edition')
  need(e['compilation_id'] in texts[n+'-versions'] and '14 Oct 2024' in texts[n+'-versions'] and e['next_date']=='2024-10-14','History')
  for d in f['date_scope']:need(e['range_start']<=d<=e['range_end'],'Historical applicability')
  need(e['range_end']=='2024-10-13' and '/2024-10-09/text' in urls[n+'-meta'],'Temporal boundary')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==26 and aa['new_visual_pages_reviewed']==0,'Anchor scope');verify(aa['inherited_anchor_file']);anchors={}
 for a in aa['ranges']:
  tx=texts[a['source_id']];i=tx.rfind(a['start_marker']) if a['last_start_occurrence'] else tx.index(a['start_marker']);j=tx.index(a['end_marker'],i+len(a['start_marker']));q=tx[i:j];need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Range '+a['id']);anchors[a['id']]=q
 oldanchors={a['id'] for a in read(P/'anchors.json')['rows']};need(set(aa['inherited_anchor_ids'])==oldanchors and len(oldanchors)==10,'Inherited reference-only anchors')
 terms={'AG-A1':['necessary to prevent imminent risk','whether or not the product is being used','Subsection (1) does not apply to a suspension or cancellation under section 35A'],'AG-A2':['may also suspend or cancel','recording in the relevant APVMA file'],'AG-A3':['give written notice','publish in the Gazette'],'AG-A4':['whichever first occurs','does not authorise the holder or person to manufacture or import'],'AG-A5':['with the intention of supplying it','did not know, and could not reasonably be expected to have known','Subsection (2) is a civil penalty provision'],'AG-A6':['taken never to have occurred'],'AG-A7':['to recover stocks','to destroy, as stated in the notice','to report to the APVMA'],'AG-A8':['within 14 days','reasonable excuse','within 2 days','within 3 working days','circumstances prescribed'],'AG-A9':['by written notice','within a reasonable period','must be no longer than the period prescribed'],'AG-A10':['a law of a State'],'AG-A11':['writing under its common seal','130 or section 131AA','subject to the APVMA’s directions'],'AG-A12':['do not include making decisions','the Code set out in the Schedule'],'AG-A13':['may exercise any of the powers','All acts and things done'],'AG-A14':['by signed writing','under subsection 32(1)'],'AG-A15':['applies as a law for the government of the participating Territories'],'AG-A16':['in appropriate circumstances','as a law of that State'],'AG-A17':['would otherwise exceed the legislative power','A corresponding law may require or permit']}
 for id,vs in terms.items():
  for v in vs:need(v in anchors[id],'Substantive anchor '+id+' '+v)
 need(len(f['mechanisms'])==7 and len(f['clarifications_to_predecessor'])==4 and f['canonical_edges_proposed']==[] and not f['original_delegation_or_record_entry_verified'] and not f['actual_recall_disposal_or_compliance_verified'],'Mechanism limits')
 for m in f['mechanisms']:need(m['provisions'] and m['event_limit'],'Qualified mechanism')
 fs=read(D/'findings.json');fids=[x['id'] for x in fs['rows']];need(fids==['AG-F'+str(i) for i in range(1,9)] and fs['research_only'] and all(v is False for k,v in fs.items() if k not in ['rows','research_only']),'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=set(anchors)|oldanchors,'Qualified anchor references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==fids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_new_captures']==9 and sl['new_access_denials']==0,'Coverage');need(not any(sl[k] for k in ['stopped_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next scope')
 links=[]
 for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in target:need(target in urls.values(),'Citation')
  else:
   p=(D/target).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision31_links_checked':235,'predecessor_receipt_reproduced':True,'official_HTML_captures':9,'historical_editions':3,'fresh_extractions_reproduced':9,'exact_HTML_ranges':26,'inherited_reference_only_anchors':10,'new_visual_pages_reviewed':0,'accepted_bounded_findings':8,'new_access_denials':0,'stopped_source_retries':0,'original_delegation_entry_recall_disposal_or_compliance_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped hashes and links, not full workspace/live database audit.','Three historical editions with selected provisions, not all State/territory applied laws, regulations or later review transitions.','Current temporary captures, not historical retrieval snapshots or governed archives.','Predecessor Gazette/release remain reference-only; source truth not reproduced by its consistency validator.','No original delegation, record entry, holder service, later recall or actual disposal/compliance verified.','Assistant delegated research acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
