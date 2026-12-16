"""Read-only validation of bounded historical law research and protected files."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,date,timedelta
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1263,'Protected inventory')
 for x in base:verify(x)
 O=D.parent/'ndis-valmar-civil-penalty.2026-11-03';prior=read(O/'verification.json');need(prior['ok'] and prior['protected_files_checked']==1252 and prior['raw_source_hashes_checked']==0,'Prior receipt limits')
 for x in prior['packet_files']:verify(x)
 H=R/'power-map/handover-overnight-v11.2026-11-03';hr=read(H/'verification.json');need(hr['ok'] and hr['local_links_checked']==104,'Handover receipt')
 for x in hr['output_files']:verify(x)
 for x in hr['local_link_targets']:need((R/x).is_file(),'Handover link '+x)
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};edids=['ndis09','ndis10','ndis11','ndis21','rp01','rp04'];need(ids==set(edids+[i+'-metadata' for i in edids]) and len(sources)==12,'Source inventory');texts={}
 for s in sources:
  p=Path(s['path']);t=Path(s['text_path']);need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw '+s['id']);need(sha(t)==s['text_sha256'],'Text hash '+s['id']);fresh=extract(p);need(fresh==t.read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh
  start=datetime.fromisoformat(s['response_started_at']);end=datetime.fromisoformat(s['response_completed_at']);need(start.tzinfo is not None and end.tzinfo is not None and start<=end,'Capture timing '+s['id']);need(not s['governed_archive'] and not s['visual_review'],'Evidence scope')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Retrieval log hash');logs=read(Path(lr['path']));need(len(logs)==12,'Log count')
 for s,l in zip(sources,logs):need(l['status']==200 and l['url']==s['url']==l['final_url'] and l['sha256']==s['sha256'] and l['completed_at']==s['response_completed_at'],'Capture provenance')
 verify(ss['prior_case_packet']);ed=ss['editions'];need([e['source_id'] for e in ed]==edids,'Edition inventory')
 for e in ed:
  need(e['metadata_exact_marker'] in texts[e['metadata_source_id']] and e['header_exact_marker'] in texts[e['source_id']],'Metadata/header '+e['source_id'])
  fr=date.fromisoformat(e['from']);to=date.fromisoformat(e['through'] or e['observed_on']);ca=date.fromisoformat(e['case_interval_from']);cb=date.fromisoformat(e['case_interval_through']);need(fr<=ca<=cb<=to,'Temporal mapping '+e['source_id'])
 need(ed[0]['case_interval_from']=='2019-07-01' and ed[2]['case_interval_through']=='2020-05-14','Conduct endpoints')
 for a,b in zip(ed[:2],ed[1:3]):need(date.fromisoformat(a['case_interval_through'])+timedelta(days=1)==date.fromisoformat(b['case_interval_from']),'Gap in conduct editions')
 aa=read(D/'anchors.json');need(len(aa['html_rows'])==31 and len(aa['comparisons'])==18 and not aa['visual_review_performed'],'Anchor scope');blocks={}
 for a in aa['html_rows']:
  t=texts[a['source_id']];i=t.rfind(a['start_marker']);j=t.find(a['end_marker'],i);need(i>=0 and j>i and i==a['start_character'] and j==a['end_character'] and hashlib.sha256(t[i:j].encode()).hexdigest()==a['text_sha256'],'Anchor '+a['id']);blocks[a['id']]=t[i:j]
 for c in aa['comparisons']:
  vals=[]
  for k in ['left','right']:
   v=blocks[c[k]]
   if 'sub_start' in c:
    i=v.find(c['sub_start']);j=v.find(c['sub_end'],i) if c['sub_end'] else len(v);need(i>=0 and j>i,'Section comparison boundary');v=v[i:j]
   vals.append(v.strip())
  need((vals[0]==vals[1])==(c['expected']=='equal'),'Comparison '+str(c))
 need(blocks['ndis09-code'].replace('by NDIS providers.','by NDIS providers or members of the key personnel of NDIS providers.')==blocks['ndis21-code'],'Precise key-personnel difference')
 need(blocks['ndis09-bridge'].replace('the Federal Circuit Court','the Federal Circuit and Family Court of Australia (Division 2)')==blocks['ndis21-bridge'],'Precise court-name difference')
 checks=[('ndis09-application','participating jurisdictions'),('ndis09-jurisdiction','10A Definition of participating jurisdiction'),('ndis09-definition','Regulatory Powers (Standard Provisions) Act 2014'),('ndis09-breach','Civil penalty: 250 penalty units.'),('ndis09-code','Civil penalty: 250 penalty units.'),('ndis09-bridge','Commissioner is an authorised applicant'),('ndis09-bridge','the Federal Court'),('rp04-orders','within 6 years'),('rp04-orders','5 times the pecuniary penalty'),('rp04-orders','all relevant matters'),('rp04-orders','not liable to more than one pecuniary penalty'),('rp04-orders','sum of the maximum penalties'),('rp04-orders','rules of evidence and procedure for civil matters'),('rp04-orders','judgement debt'),('rp04-criminal','may not make a civil penalty order'),('rp04-criminal','criminal proceedings'),('ndis21-amendment-history','am No 116, 2021'),('ndis21-amendment-history','am No 13, 2021'),('rp04-amendment-history','am No 124, 2017')]
 for aid,phrase in checks:need(phrase in blocks[aid],'Key wording '+aid+': '+phrase)
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['VL-F'+str(i) for i in range(1,8)],'Finding inventory');need(all(v is False for k,v in f.items() if k!='rows'),'Finding limits')
 for x in f['rows']:need(x['assertion_type']=='declared' and set(x['source_ids'])<=ids and set(x['anchor_ids'])<=set(blocks) and bool(x['qualification']),'Finding references')
 m=read(D/'mechanism.json');need(len(m['stages'])==5 and m['canonical_ids_allocated']==[],'Mechanism scope')
 for x in m['stages']:need(x['anchor_id'] in blocks and bool(x['case_limit']),'Mechanism reference')
 calc=m['unit_ceiling_calculation'];need(calc['specified_units']*calc['body_corporate_multiplier']==calc['derived_units_per_contravention']==1250 and calc['dollar_conversion'] is None and calc['aggregate_case_maximum'] is None,'Unit arithmetic and limits')
 case=m['prior_reported_order'];need(case['amount_aud']==1916250 and case['date']=='2025-01-22' and all(case[k] is None for k in ['actual_payment','appeal_or_stay','service_outcomes']),'Prior-order limits')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Acceptance scope')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['successful_downloads']==12 and sl['new_access_denials']==[] and sl['court_or_commission_requests_this_task']==0 and sl['download_attempts']==logs,'Coverage')
 need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access limits')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['further_work_started'] and not nxt['application_authorized'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in sources},'Unregistered citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_links_checked':104,'official_raw_inputs_and_fresh_extractions':12,'historical_edition_mappings':6,'html_anchor_groups':31,'selected_comparisons':18,'equal_comparisons':16,'qualified_differences':2,'accepted_bounded_findings':7,'mechanism_stages':5,'local_links_checked':len(links),'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'payment_appeal_or_service_outcomes_verified':False,'limits':['Selected historical Act provisions and endnotes, not complete rules/registration/jurisdiction instruments or whole-of-law audit.','No Court source bytes or formal correction newly verified; prior reference-only limitations persist.','No penalty dollar-value or aggregate maximum audit, payment, appeal/stay/finality or outcomes verified.','HTML text review with temporary working captures, not governed archive or PDF visual review.','Scoped protected-file preservation, not live database or independent legal/human review.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 result=check();print(json.dumps(result,indent=2));sys.exit(0 if result['ok'] else 1)
