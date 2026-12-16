"""Validate permitted legislative captures and scoped project state without excluded report access."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'acnc-rsl-governance.2026-11-03';H=R/'power-map/handover-overnight-v36.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1931,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R),'No external artifacts in inherited inventory'
  verify(x)
 prev=read(P/'verification.json');need(prev['ok'] and prev['protected_files_checked']==1920 and prev['same_batch_post_denial_request_disclosed'],'Pinned predecessor limits')
 for x in prev['packet_files']:verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['local_links_checked']==262 and hv['protected_files_checked']==1917,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');verify(ss['retrieval_log']);logs=read(R/ss['retrieval_log']['path']);need(len(logs)==len(ss['sources'])==4 and all(x['status']==200 for x in logs),'Capture scope')
 texts={};raws={};urls=[]
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['retrieval']==l and s['url']==l['url']==l['final_url'] and s['url'].startswith('https://www.legislation.gov.au/') and not s['governed_archive'],'Official provenance')
  for k in ['source','normalized_text']:
   assert str(R/s[k]['path']).startswith('/tmp/maw-rsl-law-20261103/'),'Only permitted legislative working files'
   verify(s[k])
  p=R/s['source']['path'];need(p.stat().st_size==l['bytes'] and sha(p)==l['sha256'],'Bytes')
  raw=p.read_text();e=Extract();e.feed(raw);q=re.sub(r'\s+',' ',' '.join(e.parts)).strip();need(q==(R/s['normalized_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=q;raws[s['id']]=raw;urls.append(s['url'])
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture times')
 need(urls[2] in raws['act-meta'] and urls[3] in raws['reg-meta'],'Original text links observed')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==30 and aa['PDF_or_visual_pages']==0,'Anchor scope');qs={}
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.rfind(a['start_marker']) if a['occurrence']=='last' else s.find(a['start_marker']);j=s.find(a['end_marker'],i+len(a['start_marker']));q=s[i:j];need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Anchor '+a['id']);qs[a['id']]=q
 terms={'act-metadata':['C2016C00306 C05','05 March 2016 - 17 December 2020'],'reg-metadata':['F2013C00451','01 July 2013 - 30 June 2018'],'act-front':['Registered: 15 April 2016'],'reg-front':['1 July 2013'],'a90-10':['written undertaking','federally regulated entity','external conduct standard','expressed to be an undertaking under this section','written consent','cancel the undertaking'],'a90-15':['has not been withdrawn or cancelled','still a registered entity','still a federally regulated entity','financial benefit','compensate'],'a40-5':['14 days','public interest','resolution (if any)','accepted by the Commissioner'],'a40-10':['more than 5 years','public interest'],'a150-35':['personal information','necessary'],'a205-15':['constitutional corporation','Territory'],'a70-5':['reasonably necessary','written notice','not be shorter than 14 days'],'a75-15':['consented','identity card','monitoring warrant'],'a115-55':['instrument in writing','SES employee','written directions'],'a35-10':['reasonably believes','welfare of members','written notice within 14 days'],'a35-15':['within 28 days','does not apply'],'a35-20':['may object'],'r45-10':['reasonable steps','adequate opportunity'],'r45-15':['indictable offence','60 penalty units'],'r45-25':['reasonable steps','material conflicts','insolvent'],'r45-protections':['good faith','independent assessment','material personal interest'],'r45-130':['until 1 July 2017','ceases to have effect','on 1 July 2017'],'court-definition':['Federal Court of Australia','Supreme Court of a State or Territory']}
 for id,vs in terms.items():
  for v in vs:need(v in qs[id],'Substantive anchor '+id+' '+v)
 f=read(D/'framework.json');need(f['scope_date']=='2018-05-15' and len(f['editions'])==2,'Historical scope')
 need([x['register_id'] for x in f['editions']]==['C2016C00306','F2013C00451'] and all(x['period_start']<=f['scope_date']<=x['period_end'] for x in f['editions']),'Version coverage')
 need(not f['case_specific_verified'] and not f['excluded_report_used'] and f['canonical_edges_proposed']==[] and len(f['gaps'])==5,'Limits')
 fs=read(D/'findings.json');ids=[x['id'] for x in fs['rows']];need(ids==['RSLLAW-F'+str(i) for i in range(1,8)] and fs['research_only'] and fs['original_undertaking_or_actual_compliance_verified'] is False,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=set(qs),'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==4 and len(sl['reader_limitations'])==2 and sl['new_access_denials']==sl['source_capture_failures']==sl['stopped_source_requests']==0,'Source scope')
 need(not any(sl[k] for k in ['excluded_report_opened_hashed_or_used','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and nxt['original_undertaking_and_completion_chain_paused'] and not nxt['application_authorized'],'Next scope')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls,'Source citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision36_links_checked':262,'predecessor_packet_receipt_pinned':True,'predecessor_validator_rerun':False,'predecessor_validator_skip_reason':'It hashes excluded2021report; this task does not open, hash or use that artifact.','official_HTML_captures':4,'fresh_extractions_reproduced':4,'exact_text_ranges':30,'historical_Act_compilations':1,'historical_Regulation_compilations':1,'accepted_bounded_findings':7,'PDF_or_visual_pages':0,'new_access_denials':0,'stopped_source_requests':0,'excluded_report_opened_hashed_or_used':False,'original_undertaking_or_actual_compliance_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Selected historical provisions, not complete NSW/tax/later-period framework.','Case jurisdictional classification, instrument, delegation, acceptance and compliance remain unverified.','Prior reference-only case sources not upgraded or reproduced.','Temporary legislative captures, not governed archives.','Assistant delegated research acceptance, not individual user or independent review.','Scoped preservation, not whole workspace/live database audit.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
