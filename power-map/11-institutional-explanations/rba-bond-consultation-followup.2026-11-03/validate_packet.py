# coding: utf-8
"""Scoped evidence/preservation checks; not transaction or legal-compliance proof."""
from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'rba-statutory-framework.2026-11-03';I=D.parent/'rba-inaugural-policy-decision.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1448,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(len(sources)==len(ids)==2,'Sources');lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Log hash');logs=read(Path(lr['path']));need(len(logs)==1,'New downloads');texts={}
 original=next(s for s in read(I/'sources.json')['sources'] if s['id']=='minutes');inherited=sources[0].copy();need(inherited.pop('capture_status')=='inherited_unchanged' and inherited.pop('inherited_from')==str((I/'sources.json').relative_to(R)),'Inherited source attribution');inherited['id']='minutes';need(inherited==original,'Inherited source exactness')
 for s in sources:
  p=Path(s['path']);tp=Path(s['text_path']);need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'] and sha(tp)==s['text_sha256'] and not s['governed_archive'],'Raw/text hashes')
  a=datetime.fromisoformat(s['response_started_at']);b=datetime.fromisoformat(s['response_completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b,'Capture times')
  raw=p.read_text();x=Text();x.feed(raw);t=re.sub(r'\s+',' ',' '.join(x.parts)).strip();need(t==tp.read_text(),'Fresh extraction');texts[s['id']]=t
  for k,v in s['html_metadata'].items():
   m=re.search(r'<meta name="'+re.escape(k)+r'" content="([^"]+)"',raw);need(m is not None and m.group(1)==v,'Metadata byte binding')
 s=sources[1];l=logs[0];need(l['status']==200 and l['url']==l['final_url']==s['url'] and l['path']==s['path'] and l['sha256']==s['sha256'] and l['bytes']==s['bytes'] and l['started_at']==s['response_started_at'] and l['completed_at']==s['response_completed_at'],'New source provenance')
 need(s['html_metadata']=={'dc.date':'2025-08-26','dcterms.created':'2025-08-26','dcterms.modified':'2026-10-27'},'August metadata dates')
 aa=read(D/'anchors.json');need(len(aa['html_rows'])==6 and aa['pdf_rows']==aa['visual_review']==[],'Anchor scope');anchors=set();ranges={}
 for a in aa['html_rows']:
  anchors.add(a['id']);t=texts[a['source_id']];i=t.rfind(a['start_marker']);j=t.find(a['end_marker'],i);need(i==a['start_character'] and j==a['end_character'] and i>=0 and j>i and hashlib.sha256(t[i:j].encode()).hexdigest()==a['text_sha256'],'Anchor '+a['id']);ranges[a['id']]=t[i:j]
 for aid,phrase in [('april-proposal','agreed to seek the views of the Governance Board'),('august-meeting','11 and 12 August 2025'),('august-return','returned to their April 2025 discussion'),('august-advice','advice received from the Governance Board'),('august-advice','expected financial cost'),('august-bond-decision','should continue to run down as they mature'),('august-rate-boundary','decided unanimously to lower the cash rate target')]:need(phrase in ranges[aid],'Evidence '+aid)
 need('unanimous' not in ranges['august-bond-decision'],'Unanimity boundary')
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['RBC-F'+str(i) for i in range(1,5)] and all(v is False for k,v in fs.items() if k!='rows'),'Finding limits')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=anchors and f['qualification'],'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Mode2 and holds');need([x['finding_id'] for x in dec['rows']]==[f['id'] for f in fs['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 ch=read(D/'chain.json');need(len(ch['stages'])==4 and ch['reported_link_established'] and ch['research_only'] and ch['canonical_edges_proposed']==[] and not ch['independent_original_advice_corroboration'] and not ch['exclusive_causal_attribution'],'Chain scope');need(ch['stages'][1]['request_date'] is None and ch['stages'][1]['receipt_date'] is None and ch['stages'][1]['reported_by_meeting_end']=='2025-08-12' and ch['stages'][2]['meeting_start']=='2025-08-11' and ch['stages'][2]['meeting_end']=='2025-08-12' and not ch['stages'][3]['verified'],'Dates/execution boundary')
 sl=read(D/'search-log.json');need(len(sl['queries'])==6 and sl['download_attempts']==logs and sl['successful_downloads']==1 and sl['failed_downloads']==0 and sl['new_access_denials']==[],'Search coverage');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'No prohibited actions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[];md=(D/'README.md').read_text()
 for token in ['1,448','11–12 August 2025','26 August 2025','27 October 2026','six text anchors','unanimity']:need(token in md,'Narrative '+token)
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',md):
  if '://' in link:need(link in {s['url'] for s in sources},'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'handover_links_checked_via_predecessor':156,'raw_source_hashes_and_fresh_extractions':2,'inherited_source_captures':1,'new_successful_captures':1,'HTML_range_anchors':6,'PDF_or_visual_pages_reviewed':0,'accepted_bounded_findings':4,'search_queries':6,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Scoped hashes/links, not full workspace/live database or legal audit.','Official recipient-board account establishes a reported link; original GB advice, exact dates and compliance not verified.','No actual transaction, absence-of-sales or exclusive-causation conclusion.','Current temporary HTML copies; no original-vintage or governed archive claim. No PDF/visual review.','Assistant delegated acceptance; no individual user or independent review.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
