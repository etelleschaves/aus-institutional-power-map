# coding: utf-8
from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'fwo-melbourne-undertaking.2026-11-03';H=R/'power-map/handover-overnight-v20.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1532,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['local_links_checked']==179,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');sources=ss['sources'];ids=[s['id'] for s in sources];need(ids==['series','c64-meta','c65-meta','c64-v3','c65-v3','c64-v4'],'Source IDs');verify(ss['retrieval_log']);verify(ss['predecessor_sources']);logs=read(Path(ss['retrieval_log']['path']));need(len(logs)==6,'Capture count');texts={}
 for s,l in zip(sources,logs):
  need(s['url']==l['url'] and s['url'].startswith('https://www.legislation.gov.au/') and s['retrieval']==l and l['status']==200 and not s['governed_archive'],'Official source/capture status')
  verify(s['source']);verify(s['normalized_text']);p=Path(s['source']['path']);need(l['path']==str(p) and l['sha256']==sha(p) and l['bytes']==p.stat().st_size,'Capture metadata')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture chronology')
  ex=Extract();ex.feed(p.read_text());fresh=re.sub(r'\s+',' ',' '.join(ex.parts)).strip();text=Path(s['normalized_text']['path']).read_text();need(fresh==text,'Fresh extraction '+s['id']);texts[s['id']]=text
 aa=read(D/'anchors.json');anchors={a['id']:a for a in aa['rows']};need(len(anchors)==len(aa['rows'])==8 and aa['visual_review']==[],'Anchor/visual scope')
 for a in aa['rows']:
  s=texts[a['source_id']];start=s.rindex(a['start_marker']) if a['use_last_start'] else s.index(a['start_marker']);end=s.index(a['end_marker'],start+len(a['start_marker']));q=s[start:end].strip()
  need(start==a['start_character'] and start+len(q)==a['end_character_exclusive'] and q==a['excerpt'] and hashlib.sha256(q.encode()).hexdigest()==a['excerpt_sha256'],'Anchor '+a['id'])
 comp=aa['comparison'];q=anchors['s715-c64']['excerpt'];need(q==anchors['s715-c65']['excerpt'] and len(q)==comp['characters']==1979 and hashlib.sha256(q.encode()).hexdigest()==comp['sha256'] and comp['normalized_text_identical'],'Section comparison')
 for term in ['(1)','(2)','(3)','(4)','(5)','(6)','(7)','reasonably believes','written undertaking','consent','not been withdrawn','A person other than an inspector','section 716','eligible State or Territory Court','compensation']:
  need(term in q,'Section completeness '+term)
 need('C2024C00614 C64 14 October 2024 - 10 December 2024' in texts['c64-meta'] and 'C2024C00834 C65 11 December 2024 - 31 December 2024' in texts['c65-meta'],'Edition dates')
 need('No 13, 2013; No 13, 2021' in anchors['s715-history']['excerpt'],'Amendment entry')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['FWOUOMLAW-F'+str(i) for i in range(1,7)],'Findings')
 for f in fs['rows']:need(set(f['anchor_ids'])<=set(anchors) and f['qualification'],'Finding references')
 need(fs['announcement_date_statutory_text_verified'] and all(v is False for k,v in fs.items() if k not in ('rows','announcement_date_statutory_text_verified')),'Finding limits')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds')
 need([r['finding_id'] for r in dec['rows']]==fids and all(r['status']=='accepted_bounded_research' for r in dec['rows']),'Decisions')
 need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates')
 fw=read(D/'framework.json');verify(fw['case_predecessor']);verify(fw['case_findings']);need(fw['research_only'] and fw['canonical_edges_proposed']==[],'Framework scope')
 need([(v['id'],v['from'],v['through']) for v in fw['historical_versions']]==[('C2024C00614','2024-10-14','2024-12-10'),('C2024C00834','2024-12-11','2024-12-31')],'Framework versions')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==6 and sl['failed_captures']==0 and sl['new_access_denials']==[],'Access count')
 need(not any(sl[k] for k in ['FWO_DNS_failed_downloads_retried','denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in sources},'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision20_links_checked':179,'official_HTML_captures_verified':6,'fresh_extractions_reproduced':6,'exact_text_anchors_verified':8,'complete_s715_normalized_comparison_identical':True,'visual_pages_reviewed':0,'prior_FWO_reference_only_limit_retained':True,'new_access_denials':0,'accepted_bounded_findings':6,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped inventory, not full workspace/live database audit.','Current temporary captures, not governed archives or historical retrieval records.','Original FWO case sources remain reference-only; no verified signature date or new visual review.','No court disposition, payment, implementation, actual variation or compliance validation.','No complete jurisdictional, delegation, transition or external-modification audit.','Assistant delegated research acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
