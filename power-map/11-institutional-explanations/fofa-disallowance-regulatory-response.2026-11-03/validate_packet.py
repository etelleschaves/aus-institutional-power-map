# coding: utf-8
from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'robodebt-pwc-correspondence.2026-11-03';H=R/'power-map/handover-overnight-v22.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1571,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1568 and hv['local_links_checked']==191 and hv['dated_case_packets_indexed']==74,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');sources=ss['sources'];need([s['id'] for s in sources]==['asic-overview','asic-release','treasury'],'Source IDs');verify(ss['retrieval_log']);logs=read(Path(ss['retrieval_log']['path']));need(len(logs)==3,'Capture count');texts={};raws={}
 for s,l in zip(sources,logs):
  need(s['url']==l['url'] and s['url'].startswith(('https://www.asic.gov.au/','https://treasury.gov.au/')) and s['retrieval']==l and l['status']==200 and not s['governed_archive'],'Source/capture status')
  verify(s['source']);verify(s['normalized_text']);p=Path(s['source']['path']);need(l['path']==str(p) and l['sha256']==sha(p) and l['bytes']==p.stat().st_size,'Capture metadata')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture chronology')
  raw=p.read_text();ex=Extract();ex.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(ex.parts)).strip();tx=Path(s['normalized_text']['path']).read_text();need(fresh==tx,'Fresh extraction '+s['id']);texts[s['id']]=tx;raws[s['id']]=raw
 refs=ss['reference_only_sources'];need(len(refs)==1,'Metadata reference count');ref=refs[0];need(ref['id']=='revising-metadata' and ref['id_on_page']=='F2014L01707' and ref['version_interval_on_page']=='15 December 2014 - 16 December 2014' and not any(ref[k] for k in ['source_bytes_saved','governed_archive','substantive_text_read']) and ref['source_sha256'] is None,'Metadata limits')
 aa=read(D/'anchors.json');anchors={a['id'] for a in aa['rows']}|{a['id'] for a in aa['manual_rows']};need(len(aa['rows'])==7 and len(aa['manual_rows'])==1 and len(anchors)==8 and aa['visual_review']==[],'Anchor count')
 for a in aa['rows']:
  tx=texts[a['source_id']];start=tx.index(a['start_marker']);end=tx.index(a['end_marker'],start+len(a['start_marker']));q=tx[start:end].strip();need(start==a['start_character'] and start+len(q)==a['end_character_exclusive'] and q==a['excerpt'] and hashlib.sha256(q.encode()).hexdigest()==a['excerpt_sha256'],'Anchor '+a['id'])
 need(aa['manual_rows'][0]['source_id']=='revising-metadata' and not aa['manual_rows'][0]['source_hash_bound'],'Manual limits')
 meta=aa['raw_HTML_metadata'];need(len(meta)==1,'Raw metadata count');fields={k:re.search(r'<meta name="'+re.escape(k)+r'" content="([^"]+)"',raws['asic-release']).group(1) for k in ['dcterms.date.created','dcterms.date.modified','displayDate','documentNumber']};need(fields==meta[0]['fields']=={'dcterms.date.created':'2014-11-19','dcterms.date.modified':'2014-11-19','displayDate':'19 November 2014','documentNumber':'14-307MR'},'Release metadata')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['FOFAR-F'+str(i) for i in range(1,5)] and fs['official_regulatory_statement_captured'] and all(v is False for k,v in fs.items() if k not in ['rows','official_regulatory_statement_captured']),'Finding scope')
 for f in fs['rows']:need(set(f['anchor_ids'])<=anchors and f['qualification'],'Finding refs')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([r['finding_id'] for r in dec['rows']]==fids and all(r['status']=='accepted_bounded_research' for r in dec['rows']),'Decision scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 me=read(D/'mechanism.json')
 for x in me['selection_refs']:verify(x)
 need([r['date'] for r in me['temporal_events']]==['2014-07-01','2014-11-19','2014-12-16','2015-07-01'] and me['research_only'] and me['canonical_edges_proposed']==[] and not me['performance_or_legal_exemption_inferred'],'Mechanism scope')
 need('2 March 2016' in texts['asic-overview'] and '1 March 2016' in texts['treasury'] and 'unresolved' in me['later_chronology_discrepancy']['status'],'Later date gap')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==3 and sl['failed_captures']==0 and sl['new_access_denials']==2 and sl['tool_redirect_failures']==1 and len(sl['access_stops'])==3,'Access scope')
 need([r['classification'] for r in sl['access_stops']]==['robots_restriction','access_denial','tool_redirect_failure'],'Stop classifications');need(not any(sl[k] for k in ['failed_downloads_retried','denied_targets_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[];urls={s['url'] for s in sources+refs}
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in urls,'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision22_links_checked':191,'official_HTML_captures_verified':3,'fresh_extractions_reproduced':3,'exact_text_anchors_verified':7,'reference_only_metadata_locators':1,'release_metadata_fields_verified':4,'visual_pages_reviewed':0,'accepted_bounded_findings':4,'robots_and_HTTP_access_stops':2,'tool_redirect_failures':1,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped inventory, not full workspace/live database audit.','Current temporary statement captures, not historical snapshots or governed archives.','Register metadata reference-only; no original Senate resolution/vote or historical substantive legal-effect verification.','No particular enforcement disposition, statutory exemption, licensee compliance or consumer outcomes established.','Later1/2March2016 discrepancy unresolved.','Assistant delegated acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
