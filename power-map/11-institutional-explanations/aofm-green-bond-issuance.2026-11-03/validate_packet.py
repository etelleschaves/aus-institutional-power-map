"""Verify scoped files and reference consistency; not source-text reproduction."""
from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser
import json,hashlib,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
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
def extract(p):
 x=Text();x.feed(p.read_text());return re.sub(r'\s+',' ',' '.join(x.parts)).strip()
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file(),'Missing '+x['path'])
  if p.is_file():need(sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1302,'Protected inventory')
 for x in base:verify(x)
 H=R/'power-map/handover-overnight-v13.2026-11-03';hr=read(H/'verification.json');need(hr['ok'] and hr['protected_files_checked']==1299 and hr['local_links_checked']==119,'Handover receipt')
 for x in hr['output_files']:verify(x)
 for x in hr['local_link_targets']:need((R/x).is_file(),'Handover link '+x)
 s=read(D/'sources.json');sources=s['sources'];ids={x['id'] for x in sources};need(ids=={'announcement','syndication','program'} and len(sources)==3,'Source inventory');texts={}
 for x in sources:
  need(not x['governed_archive'] and not x['visual_review'],'Evidence scope')
  if x['id']=='announcement':
   need(x['evidence_mode']=='official_html_working_capture','Capture mode');raw=Path(x['path']);txt=Path(x['text_path']);need(sha(raw)==x['sha256'] and raw.stat().st_size==x['bytes'] and sha(txt)==x['text_sha256'],'Input hashes');fresh=extract(raw);need(fresh==txt.read_text(),'Fresh extraction');texts[x['id']]=fresh
  else:need(x['evidence_mode']=='reference_only_official_html_web_reader' and all(x[k] is None for k in ['path','sha256','text_path','text_sha256']),'Reference-only limits')
 logs=[]
 for lr in s['retrieval_logs']:need(sha(Path(lr['path']))==lr['sha256'],'Retrieval log');logs+=read(Path(lr['path']))
 need(len(logs)==7 and sum(l.get('status')==200 for l in logs)==1,'Capture/failure counts')
 for l in logs:
  start=datetime.fromisoformat(l['started_at']);end=datetime.fromisoformat(l['completed_at']);need(start.tzinfo is not None and end.tzinfo is not None and start<=end,'Retrieval timing')
  if l.get('status')==200:
   x=sources[0];need(l['url']==x['url']==l['final_url'] and l['sha256']==x['sha256'] and l['completed_at']==x['response_completed_at'],'Capture provenance')
  else:need(l['error']=='The read operation timed out' and 'path' not in l,'Failed capture classification')
 need(len(s['unverified_document_leads'])==4 and all(not x['body_verified'] for x in s['unverified_document_leads']),'Unread document scope')
 aa=read(D/'anchors.json');need(len(aa['html_rows'])==1 and len(aa['manual_rows'])==6 and not aa['visual_review_performed'],'Anchor inventory');aids=set()
 for x in aa['html_rows']:
  t=texts[x['source_id']];i=t.rfind(x['start_marker']);j=t.find(x['end_marker'],i);need(i>=0 and j>i and i==x['start_character'] and j==x['end_character'] and hashlib.sha256(t[i:j].encode()).hexdigest()==x['text_sha256'],'Byte-bound anchor');aids.add(x['id'])
 for x in aa['manual_rows']:need(x['source_id'] in ids and bool(x['locator']) and bool(x['observation']) and not x['source_byte_bound'] and not x['visual_checked'],'Manual locator scope');aids.add(x['id'])
 need(aids=={'GB-A'+str(i) for i in range(1,8)},'Anchor IDs')
 need('4 June 2024' in texts['announcement'] and '$7 billion' in texts['announcement'] and 'more than $22 billion' in texts['announcement'] and '105 investor institutions' in texts['announcement'],'Captured announcement wording')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['GB-F'+str(i) for i in range(1,7)] and all(v is False for k,v in f.items() if k!='rows'),'Findings/limits')
 for x in f['rows']:need(x['assertion_type']=='declared' and set(x['source_ids'])<=ids and set(x['anchor_ids'])<=aids and bool(x['qualification']),'Finding references')
 m=read(D/'mechanism.json');need(len(m['actors'])==5 and len(m['stages'])==4 and m['canonical_ids_allocated']==[],'Mechanism scope')
 for x in m['stages']:need(x['anchor_id'] in aids and bool(x['limit']),'Stage reference')
 v=m['reported_metrics'];need(v['transaction_amount_aud']==7000000000 and v['final_orderbook_aud']==22890000000 and v['final_orderbook_aud']>v['transaction_amount_aud'],'Distinct issuer-reported measures')
 need(v['launch_date']=='2024-06-03' and v['pricing_date']=='2024-06-04' and v['yield_to_maturity_percent']==4.295 and v['estimated_greenium_basis_points']==2,'Reported terms')
 need(v['investors_excluding_bank_trading']==91 and v['investors_including_bank_trading']==105 and v['domestic_allocation_percent_approx']==65 and v['offshore_allocation_excluding_trading_banks_percent_approx']==39,'Qualified denominators')
 need(all(v[k] is None for k in ['settlement_date','net_proceeds_aud','project_payment_aud']),'Unverified cash/settlement')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Acceptance scope')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and len(sl['queries'])==8 and sl['successful_downloads']==1 and sl['failed_downloads']==6 and sl['new_access_denials']==[],'Coverage/status')
 need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access scope')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['further_work_started'] and not nxt['application_authorized'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {x['url'] for x in sources},'Unregistered citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_links_checked':119,'reference_only_primary_sources':2,'raw_source_hashes_checked':1,'fresh_source_extractions':1,'visual_pages_reviewed':0,'byte_bound_html_ranges':1,'manual_locators_checked_for_consistency':6,'accepted_bounded_findings':6,'mechanism_stages':4,'local_links_checked':len(links),'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'settlement_allocation_payment_ownership_or_outcomes_verified':False,'limits':['Treasury announcement bytes verified; two AOFM sources remain reference-only web readings.','Large PDF/format reader failures and six direct timeouts; detailed framework/report/review bodies unverified.','No numerical allocation evidence accepted from snippets; no PDF/visual review or governed archive.','Quantity/reference consistency is not independent reproduction of AOFM source text or transaction verification.','Scoped protected-file checks, not a live-database or independent human/legal audit.'],'packet_files':outputs,'local_link_targets':links}

if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
