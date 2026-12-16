# coding: utf-8
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,date
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'acma-abc-editorial-review.2026-11-03';H=R/'power-map/handover-overnight-v29.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1724,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior==read(P/'verification.json') and prior['ok'],'Case receipt reproduced')
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1721 and hv['local_links_checked']==225,'v29 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');logs=[]
 for p in ss['retrieval_logs']:verify(p);logs+=read(R/p['path'])
 need(len(logs)==len(ss['sources'])==10,'Sources');texts={};raws={};urls={}
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['retrieval']==l and s['url']==l['url']==l['final_url'] and l['status']==200 and not s['governed_archive'],'Provenance')
  for k in ['source','extracted_text']:verify(s[k])
  p=R/s['source']['path'];need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw bytes');a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture time')
  raw=p.read_text();ex=Extract();ex.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(ex.parts)).strip();need(fresh==(R/s['extracted_text']['path']).read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh;raws[s['id']]=raw;urls[s['id']]=s['url'];need(s['format']=='html','Format')
 need(ss['visual_review']==[],'No visual review claim')
 fw=read(D/'framework.json');eds=fw['editions'];need(len(eds)==5,'Editions')
 for e in eds:
  mt=texts[e['id']+'-meta'];tx=texts[e['id']+'-text'];need(e['compilation']+' C'+str(e['number'])+' '+e['metadata_display'] in mt,'Metadata edition '+e['id']);need(urls[e['id']+'-text'] in raws[e['id']+'-meta'],'Observed text link')
  need('Compilation No. '+str(e['number']) in tx,'Text edition')
  for field,prefix in [('from','Compilation date: '),('registered','Registered: ')]:
   dt=date.fromisoformat(e[field]);need(prefix+str(dt.day)+' '+dt.strftime('%B %Y') in tx,'Text date '+e['id']+' '+field)
  for d in e['scope_dates']:need(e['from']<=d and (e['through'] is None or d<=e['through']),'Temporal scope')
 need(eds[2]['registered']>'2022-12-21' and eds[2]['from']<'2022-12-19','Later compilation registration qualified')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==32 and aa['visual_review']==[],'Anchors');ranges={}
 for a in aa['ranges']:
  tx=texts[a['source_id']];i=tx.rindex(a['start_marker']);j=tx.index(a['end_marker'],i+len(a['start_marker']));q=tx[i:j];need(i==a['start'] and j==a['end_exclusive'] and len(q)==a['length'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Range '+a['id']);ranges[a['id']]=q
 for p in aa['original_case_refs']:verify(p)
 cs=fw['range_comparisons'];need(len(cs)==20 and sum(c['equal'] for c in cs)==19,'Comparison counts')
 for c in cs:need((ranges[c['before']]==ranges[c['after']])==c['equal'],'Comparison '+c['before'])
 old=ranges['bsa-broadcast-general-investigation'];i=old.index('169A Investigation by the Commissioner');j=old.index('Division 2 — Investigations',i);need(old[:i]+old[j:]==ranges['bsa-final-general-investigation'],'Precisely delimited169A removal')
 required={'abc-final-board':['to maintain the independence and integrity','accurate and impartial','notify those codes to the ACMA','Nothing in subsection (1) or (2)','enforceable by proceedings in a court'],'bsa-final-national':['Except as expressly provided by this Act'],'abc-final-application':['otherwise expressly provides'],'bsa-final-licence-directions':['commercial television broadcasting licensee','subscription radio broadcasting service'],'bsa-final-complaint':['within 60 days','within that period but considers that response to be inadequate','within 30 days'],'bsa-final-investigate':['may investigate','desirable'],'bsa-final-recommend':['the complaint was justified','encourage','notice in writing','recommend','apology or retraction'],'bsa-final-escalate':['within 30 days after the recommendation was given','may give the Minister a written report','within 7 sitting days'],'bsa-final-report-publication':['must prepare a report on an investigation conducted at the direction','may cause a copy','confidential character','reasonable period, not exceeding 30 days'],'abc-final-minister':['national interest','notice in writing','within 7 sitting days','Except as provided by this section'],'abc-final-editorial':['Subject to this Act','may determine']}
 for id,terms in required.items():
  for term in terms:need(term in ranges[id],'Substantive clause '+id+' '+term)
 need(fw['inherited_case']==read(P/'mechanism.json') and fw['inherited_case_not_rewritten'] and fw['canonical_edges_proposed']==[],'Prior case unchanged')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['ACMAL-F'+str(i) for i in range(1,9)] and fs['selected_historical_framework_verified'],'Findings');need(all(v is False for k,v in fs.items() if k not in ['rows','selected_historical_framework_verified']),'Case limits')
 for f in fs['rows']:need(set(f['anchor_ids'])<=set(ranges) and bool(f['qualification']),'Qualified supports')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([d['finding_id'] for d in dec['rows']]==fids and all(d['status']=='accepted_bounded_research' for d in dec['rows']),'Acceptance')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==10 and sl['new_access_denials']==0 and len(sl['web_reader_failures'])==5,'Search coverage');need(not any(sl[k] for k in ['denied_or_timed_out_ACMA_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Source restrictions')
 n=read(D/'next-step.json');need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in urls.values(),'Source citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision29_links_checked':225,'official_HTML_captures':10,'fresh_extractions_reproduced':10,'historical_editions_checked':5,'exact_text_ranges':32,'selected_range_pairs':20,'identical_selected_range_pairs':19,'nonidentical_range_precisely_explained':1,'visual_pages_reviewed':0,'accepted_bounded_findings':8,'case_trigger_recommendation_escalation_or_remedy_verified':False,'new_source_denials':0,'ACMA_stopped_sources_retried':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':fw['scope_limits']+['Scoped hashes, not full workspace/live database audit.','Current temporary HTML, not governed archives; no PDF/image inspection.','Assistant delegated research acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
