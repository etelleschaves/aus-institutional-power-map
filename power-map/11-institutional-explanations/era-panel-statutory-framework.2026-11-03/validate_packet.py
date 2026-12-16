# coding: utf-8
from pathlib import Path
from datetime import datetime,date
from html.parser import HTMLParser
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'era-panel-review.2026-11-03';H=R/'power-map/handover-overnight-v25.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1646,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1632 and hv['local_links_checked']==205,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');sources=ss['sources'];expectedids=['corp-sep-meta','corp-oct-meta','corp-sep','corp-oct','asic-sep-meta','asic-oct-meta','asic-sep','asic-oct','asic-reg-meta','asic-reg','corp-reg-meta','corp-reg','amend-meta','amend-text'];need([s['id'] for s in sources]==expectedids,'Source IDs');logs=[];texts={};raws={};urls={s['id']:s['url'] for s in sources}
 for x in ss['retrieval_logs']:verify(x);logs+=read(Path(x['path']))
 need(len(logs)==14,'Capture count')
 for s,l in zip(sources,logs):
  need(s['url']==l['url']==l['final_url'] and s['url'].startswith('https://www.legislation.gov.au/') and s['retrieval']==l and l['status']==200 and not s['governed_archive'],'Source/capture status')
  verify(s['source']);verify(s['normalized_text']);p=Path(s['source']['path']);need(l['path']==str(p) and l['sha256']==sha(p) and l['bytes']==p.stat().st_size,'Capture metadata')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture chronology')
  raw=p.read_text();ex=Extract();ex.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(ex.parts)).strip();tx=Path(s['normalized_text']['path']).read_text();need(fresh==tx,'Fresh extraction '+s['id']);texts[s['id']]=tx;raws[s['id']]=raw
 aa=read(D/'anchors.json');need(len(aa['rows'])==38 and aa['visual_review']==[],'Anchor count');ranges={}
 for a in aa['rows']:
  tx=texts[a['source_id']];start=tx.rindex(a['start_marker']) if a['use_last_start'] else tx.index(a['start_marker']);end=tx.index(a['end_marker'],start+len(a['start_marker']));q=tx[start:end];need(start==a['start_character'] and end==a['end_character_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['range_sha256'],'Anchor '+a['id']);ranges[a['id']]=q
 need(len(ranges)==38,'Unique anchors')
 for x in aa['inherited_case_refs']:verify(x)
 fw=read(D/'framework.json');eds=fw['editions'];need([(e['compilation'],e['number']) for e in eds]==[('C2024C00418',136),('C2024C00605',137),('C2024C00415',100),('C2024C00713',101),('F2024C00778',54),('F2024C00821',198)],'Edition identity')
 for e in eds:
  need(e['display'] in texts[e['id']+'-meta'],'Metadata interval '+e['id']);need('Compilation No. '+str(e['number']) in texts[e['id']],'Text edition '+e['id']);dt=date.fromisoformat(e['from']);need('Compilation date: '+str(dt.day)+' '+dt.strftime('%B %Y') in texts[e['id']],'Compilation date '+e['id']);need(urls[e['id']] in raws[e['id']+'-meta'],'Metadata text linkage '+e['id'])
 need(urls['amend-text'] in raws['amend-meta'],'Amendment linkage')
 need(fw['scope_dates']==['2024-09-24','2024-09-26','2024-10-04','2024-10-07','2024-10-14'],'Scope dates')
 for dt in fw['scope_dates']:
  for family in ['corp','asic']:
   relevant=[e for e in eds if e['id'].startswith(family+'-') and e['id']!=family+'-reg' and e['from']<=dt<=e['through']];need(len(relevant)==1,'Act coverage '+family+' '+dt)
  for e in eds[-2:]:need(e['from']<=dt<=e['through'],'Regulation coverage '+dt)
 cs=fw['comparisons'];need(len(cs)==12,'Comparison count');changed=[]
 for c in cs:
  a=ranges[c['before_anchor']];b=ranges[c['after_anchor']];equal=a==b;need(equal==c['exact_normalized_range_equal'],'Comparison '+c['before_anchor'])
  if not equal:
   changed.append(c['before_anchor']);normalized=a.replace('Administrative Appeals Tribunal Act 1975','Administrative Review Tribunal Act 2024').replace('Administrative Appeals Tribunal','Administrative Review Tribunal');need(normalized==b,'Only stated reference difference '+c['before_anchor'])
 need(changed==['corp-sep-application-timing','corp-sep-review'],'Changed ranges')
 need('must' in ranges['reg-screening'] and 'prepare a brief' in ranges['reg-screening'] and 'notify the decision' in ranges['reg-screening'],'Screening/notification')
 need('not bound by the rules of evidence' in ranges['reg-powers'] and 'must consider all relevant information' in ranges['reg-powers'],'Evidence duties')
 need('only with the consent of the President' in ranges['corp-sep-review'] and 'set aside the decision reviewed and substitute a new decision' in ranges['corp-oct-review'],'Consent/review powers')
 need('2 business days after the day on which the decision was made' in ranges['review-deadline'],'Deadline trigger')
 need('constituted by 3 members' in ranges['asic-sep-constitution'] and 'Minister may appoint a member to act as President' in ranges['asic-sep-acting'],'Institutional capacities')
 need('rules of procedural fairness' in ranges['asic-oct-procedure'],'Procedural fairness')
 need('whether or not the circumstances constitute a contravention' in ranges['corp-oct-declaration'] and 'only decline to make a declaration' in ranges['corp-oct-declaration'],'Declaration/public interest')
 need('if it has declared circumstances to be unacceptable' in ranges['corp-oct-relief'] and 'unfairly prejudice' in ranges['corp-oct-relief'] and 'even if:' in ranges['corp-oct-relief'] and 'not exceeding 2 months' in ranges['corp-oct-relief'],'Distinct relief conditions')
 need('657EA(1) Administrative Appeals Tribunal Act 1975 Administrative Review Tribunal Act 2024' in ranges['amend-crossrefs'] and '14 October 2024' in ranges['amend-commencement'],'Amendment/date')
 need('proceeding in the AAT' in ranges['amend-pending'] and 'subject to a contrary intention' in ranges['amend-references'],'Transition scope')
 need('full beneficial interests in at least 90%' in ranges['corp-oct-acquisition'] and 'at least 10% of the securities covered by the compulsory acquisition notice' in ranges['corp-oct-acquisition'] and 'fair value' in ranges['corp-oct-acquisition'],'Acquisition conditions')
 need('pay, issue or transfer the consideration' in ranges['corp-oct-completion'] and 'register the person as the holder' in ranges['corp-oct-completion'],'Completion distinction')
 need(fw['inherited_case_dates']==read(P/'mechanism.json') and fw['case_dates_not_rewritten'] and fw['research_only'] and fw['canonical_edges_proposed']==[],'Case preservation')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['ERAL-F'+str(i) for i in range(1,9)] and fs['selected_historical_framework_verified'] and all(v is False for k,v in fs.items() if k not in ['rows','selected_historical_framework_verified']),'Findings scope')
 for f in fs['rows']:need(set(f['anchor_ids'])<=set(ranges) and bool(f['qualification']),'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([r['finding_id'] for r in dec['rows']]==fids and all(r['status']=='accepted_bounded_research' for r in dec['rows']),'Decision scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==14 and sl['new_access_denials']==0 and sl['inherited_stops_preserved'],'Source boundaries');need(len(sl['web_reader_technical_failures'])==5 and len(sl['queries'])==6,'Search coverage');need(not any(sl[k] for k in ['denied_targets_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Action scope')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','user_decision_required_now']),'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in urls.values(),'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision25_links_checked':205,'official_HTML_captures_verified':14,'fresh_extractions_reproduced':14,'historical_editions_checked':6,'exact_text_anchors_verified':38,'paired_ranges_compared':12,'identical_pairs':10,'changed_reference_pairs':2,'visual_pages_reviewed':0,'accepted_bounded_findings':8,'case_dates_preserved':True,'whole_law_or_compliance_certified':False,'transaction_or_delivery_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped inventory, not full workspace/live database audit.','Current temporary official HTML captures; no governed archives or PDF/visual review.','24September–14October2024 selected framework; no pre-scope or post-scope edition certification.','Two reference changes retained; no complete transitional/proclamation or imported-definition equivalence audit.','Original appointments/directions, procedural/guidance editions, service/lodgment and compliance remain unverified.','No transaction, consideration, compulsory acquisition, rehabilitation or lease outcome inferred.','Assistant delegated acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
