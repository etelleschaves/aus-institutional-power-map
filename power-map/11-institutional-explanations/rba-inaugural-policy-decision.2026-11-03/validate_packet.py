# coding: utf-8
"""Offline scoped preservation/source checks; not implementation or legal proof."""
from pathlib import Path
from datetime import datetime,date
from html.parser import HTMLParser
import json,hashlib,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2];M=R/'power-map'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class Text(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip-=1
 def handle_data(self,d):
  if not self.skip:self.parts.append(d)
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):need((R/x['path']).is_file() and sha(R/x['path'])==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1426,'Inventory')
 for x in base:verify(x)
 hr=read(M/'handover-overnight-v17.2026-11-03/verification.json');need(hr['ok'] and hr['dated_case_packets_indexed']==62 and hr['local_links_checked']==156,'Handover receipt')
 for x in hr['output_files']:verify(x)
 for p in hr['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(len(sources)==len(ids)==3,'Sources');lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Log hash');logs=read(Path(lr['path']));need(len(logs)==3,'Downloads');texts={}
 for s,l in zip(sources,logs):
  p=Path(s['path']);tp=Path(s['text_path']);need(sha(p)==s['sha256']==l['sha256'] and p.stat().st_size==s['bytes']==l['bytes'] and sha(tp)==s['text_sha256'],'Raw/text hashes');need(l['status']==200 and l['url']==l['final_url']==s['url'] and l['path']==s['path'] and not s['governed_archive'],'Provenance')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and s['response_started_at']==l['started_at'] and s['response_completed_at']==l['completed_at'],'Capture times')
  raw=p.read_text();x=Text();x.feed(raw);t=re.sub(r'\s+',' ',' '.join(x.parts)).strip();need(t==tp.read_text(),'Fresh extraction');texts[s['id']]=t
  for k,v in s['html_metadata'].items():
   m=re.search(r'<meta name="'+re.escape(k)+r'" content="([^"]+)"',raw);need((m.group(1) if m else None)==v,'Metadata byte binding')
 expected={'minutes':{'dc.date':'2025-04-15','dcterms.created':'2025-04-15','dcterms.modified':'2026-10-27'},'statement':{'dc.date':'2025-04-01','dcterms.created':'2025-04-01','dcterms.modified':'2026-08-05'},'charter':{'dc.date':None,'dcterms.created':'2025-04-03','dcterms.modified':'2025-04-04'}}
 need({s['id']:s['html_metadata'] for s in sources}==expected,'Date distinctions')
 aa=read(D/'anchors.json');need(len(aa['html_rows'])==7 and aa['pdf_rows']==aa['visual_review']==[],'Anchor scope');anchors=set()
 for a in aa['html_rows']:
  anchors.add(a['id']);t=texts[a['source_id']];i=t.rfind(a['start_marker']);j=t.find(a['end_marker'],i);need(i==a['start_character'] and j==a['end_character'] and i>=0 and j>i and hashlib.sha256(t[i:j].encode()).hexdigest()==a['text_sha256'],'Anchor '+a['id'])
 for sid,phrases in {'minutes':['31 March and 1 April 2025','inaugural meeting','4.10 per cent','4.00 per cent','agreed to seek the views of the Governance Board','A decision could then be made in due course'],'statement':['1 April 2025','cash rate target unchanged at 4.10 per cent','Exchange Settlement balances at 4 per cent'],'charter':['Governance Board Charter March 2025','limiting the Monetary Policy Board','day-to-day management']}.items():
  for phrase in phrases:need(phrase in texts[sid],'Source phrase '+phrase)
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['RBA-F'+str(i) for i in range(1,6)] and all(v is False for k,v in fs.items() if k!='rows'),'Finding limits')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=anchors and f['qualification'],'Finding refs')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(D.parent/'whadjuk-statutory-framework.2026-11-03/decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Mode2/holds');need([x['finding_id'] for x in dec['rows']]==[f['id'] for f in fs['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(M/'13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 mm=read(D/'mechanism.json');need(len(mm['institutional_layers'])==5 and len(mm['rate_rows'])==2 and len(mm['event_rows'])==4 and mm['canonical_edges_proposed']==[] and not mm['schema_or_predicate_changes'] and mm['research_only'],'Mechanism scope');need([x['value_percent'] for x in mm['rate_rows']]==[4.10,4.00] and all(x['change']=='unchanged' and set(x['source_ids'])<=ids for x in mm['rate_rows']),'Rates');need(mm['event_rows'][0]['start']=='2025-03-31' and mm['event_rows'][0]['end']==mm['event_rows'][1]['date']=='2025-04-01' and mm['event_rows'][2]['date']=='2025-04-15','Date semantics')
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and sl['download_attempts']==logs and sl['successful_downloads']==3 and sl['failed_downloads']==0 and sl['new_access_denials']==[],'Search metrics');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'No prohibited actions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[];md=(D/'README.md').read_text()
 for token in ['1,426','156','4.10%','4.00%','15 April 2025','27 October 2026','5 August 2026','3 April','4 April']:need(token in md,'Narrative consistency '+token)
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',md):
  if '://' in link:need(link in {s['url'] for s in sources},'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt outputs')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_output_hashes_checked':2,'handover_links_checked':156,'raw_source_hashes_and_fresh_extractions':3,'HTML_range_anchors':7,'PDF_or_visual_pages_reviewed':0,'metadata_date_sets_checked':3,'rate_rows_checked':2,'accepted_bounded_findings':5,'search_queries':3,'successful_downloads':3,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Scoped hashes and links, not full workspace/live database or legal audit.','Current official HTML captures, not original-vintage proof or governed archives; no PDF visual checks.','Metadata dates are not exact substantive revision/adoption/commencement evidence.','No independent verification of statutory authority, appointments/voting, completed consultation, market implementation or economic outcomes.','Assistant research acceptance under delegated authority; no individual user or independent review.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
