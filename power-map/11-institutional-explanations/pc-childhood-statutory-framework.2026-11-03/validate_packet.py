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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1288,'Protected inventory')
 for x in base:verify(x)
 O=D.parent/'pc-childhood-inquiry-process.2026-11-03';prior=read(O/'verification.json');need(prior['ok'] and prior['protected_files_checked']==1277,'Prior receipt')
 for x in prior['packet_files']:verify(x)
 H=R/'power-map/handover-overnight-v12.2026-11-03';hr=read(H/'verification.json');need(hr['ok'] and hr['local_links_checked']==111,'Handover receipt')
 for x in hr['output_files']:verify(x)
 for x in hr['local_link_targets']:need((R/x).is_file(),'Handover link '+x)
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'act10','act11','act10-metadata','act11-metadata','versions','amendment','proclamation','proclamation-metadata'} and len(sources)==8,'Sources');texts={}
 for s in sources:
  p=Path(s['path']);t=Path(s['text_path']);need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw '+s['id']);need(sha(t)==s['text_sha256'],'Text hash '+s['id']);fresh=extract(p);need(fresh==t.read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh
  start=datetime.fromisoformat(s['response_started_at']);end=datetime.fromisoformat(s['response_completed_at']);need(start.tzinfo is not None and end.tzinfo is not None and start<=end and not s['governed_archive'] and not s['visual_review'],'Capture timing/scope')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Retrieval log hash');logs=read(Path(lr['path']));need(len(logs)==8,'Log count')
 for s,l in zip(sources,logs):need(l['status']==200 and l['url']==s['url']==l['final_url'] and l['sha256']==s['sha256'] and l['completed_at']==s['response_completed_at'],'Capture provenance')
 verify(ss['prior_case_packet']);ed=ss['editions'];need([e['source_id'] for e in ed]==['act10','act11'],'Edition inventory')
 for e in ed:
  need(e['metadata_exact_marker'] in texts[e['metadata_source_id']] and e['header_exact_marker'] in texts[e['source_id']],'Metadata/header '+e['source_id'])
  for dt in e['event_dates']:need(date.fromisoformat(e['from'])<=date.fromisoformat(dt)<=date.fromisoformat(e['through']),'Temporal mapping '+dt)
 need('Registered: 8 January 2024' in texts['act11'],'Registration date distinction')
 pm=next(x for x in sources if x['id']=='proclamation-metadata');ps=next(x for x in sources if x['id']=='proclamation');need(ps['url'] in Path(pm['path']).read_text(),'Official proclamation link')
 aa=read(D/'anchors.json');need(len(aa['html_rows'])==31 and len(aa['comparisons'])==12 and not aa['visual_review_performed'],'Anchor scope');blocks={}
 for a in aa['html_rows']:
  t=texts[a['source_id']];i=t.rfind(a['start_marker']);j=t.find(a['end_marker'],i);need(i>=0 and j>i and i==a['start_character'] and j==a['end_character'] and hashlib.sha256(t[i:j].encode()).hexdigest()==a['text_sha256'],'Anchor '+a['id']);blocks[a['id']]=t[i:j]
 for c in aa['comparisons']:need((blocks[c['left']].strip()==blocks[c['right']].strip())==(c['expected']=='equal'),'Comparison '+str(c))
 old='in each State and internal Territory, by advertisement published in a newspaper circulating in the State or Territory'
 new=', by publishing a notice in a manner that results in the notice being accessible to the public and reasonably prominent'
 # HTML normalization includes the preceding space before the substituted comma.
 for n in ['notice','hearing-notice']:need(blocks['act10-'+n].replace(' '+old,new)==blocks['act11-'+n],'Exact notice amendment '+n)
 checks=[('act10-functions','referred to it by the Minister'),('act10-referral','must make a written report'),('act10-referral','before the Minister has received'),('act10-referral','make a draft report available'),('act10-referral','the Commission must act accordingly'),('act11-tabling','25 sitting days of that House'),('act11-tabling','after the day on which the Minister receives it'),('act11-tabling','if the Commission recommends'),('act11-tabling','after the end of that period'),('act10-notice','As soon as practicable'),('act11-hearing-notice','Before the Commission begins'),('act11-hearings','public interest'),('act11-documents','the person objects'),('act11-guidelines','at least 2 different economic models'),('act11-guidelines','independent reference panel'),('act11-advice','under section 17'),('act11-annual','section 46'),('act11-division','by written instrument'),('amendment-item135','135 Sections 13 and 14'),('amendment-commencement','1 January 2024 (F2023N00465)'),('proclamation-commencement','fix 1 January 2024'),('proclamation-commencement','Part 4 of Schedule 1'),('amendment-history','s 13'),('amendment-history','s 14')]
 for aid,phrase in checks:need(phrase in blocks[aid],'Key wording '+aid+': '+phrase)
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['PL-F'+str(i) for i in range(1,9)] and all(v is False for k,v in f.items() if k!='rows'),'Finding inventory/limits')
 for x in f['rows']:need(x['assertion_type']=='declared' and set(x['source_ids'])<=ids and set(x['anchor_ids'])<=set(blocks) and bool(x['qualification']),'Finding references')
 m=read(D/'mechanism.json');need(len(m['stages'])==6 and m['canonical_ids_allocated']==[],'Mechanism scope')
 for x in m['stages']:need(x['anchor_id'] in blocks and bool(x['case_limit']),'Mechanism reference')
 need(m['inherited_dates']==read(O/'mechanism.json')['dates'],'Inherited dates/corrections')
 tab=m['tabling_conditions'];need(tab['count']==25 and tab['unit']=='sitting days of each House' and all(tab[k] is None for k in ['actual_deadline_date','House_tabling_date','Senate_tabling_date']),'Tabling scope')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Acceptance scope')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['successful_downloads']==8 and sl['new_access_denials']==[] and sl['failed_downloads']==[] and sl['download_attempts']==logs,'Coverage')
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
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_links_checked':111,'official_raw_inputs_and_fresh_extractions':8,'historical_edition_mappings':2,'html_anchor_groups':31,'selected_comparisons':12,'equal_comparisons':10,'qualified_notice_changes':2,'accepted_bounded_findings':8,'mechanism_stages':6,'local_links_checked':len(links),'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'receipt_tabling_compliance_adoption_or_outcomes_verified':False,'limits':['Selected historical duties, amendment and proclamation; not full-law, ministerial portfolio, original reference or Division-instrument audit.','No actual notices, Ministerial receipt, delay recommendation, House tabling, deadline or procedural compliance determined.','Prior13/14March discrepancy and corrected-report provenance remain; no causal uptake or outcomes inferred.','HTML text review with temporary working inputs, not governed archives or PDF visual review.','Scoped preservation, not live-database or independent human/legal review.'],'packet_files':outputs,'local_link_targets':links}

if __name__=='__main__':
 result=check();print(json.dumps(result,indent=2));sys.exit(0 if result['ok'] else 1)
