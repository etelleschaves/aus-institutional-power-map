"""Reproducible source, temporal, date-arithmetic and scoped-preservation checks."""
from pathlib import Path
from datetime import date,datetime,timedelta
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1142,'Protected inventory')
 for x in base:verify(x)
 old=D.parent/'cer-product-listing-nomination.2026-11-03';oldfiles=[p for p in old.iterdir() if p.is_file()];need(len(oldfiles)==10 and {str(p.relative_to(R)) for p in oldfiles}<={x['path'] for x in base},'Original packet protection')
 src=read(D/'sources.json');ss=src['sources'];inherited=src['inherited_report_sources_rechecked_without_network'];texts={}
 need([s['id'] for s in ss]==['c84','c85','versions'] and [s['id'] for s in inherited]==['proposal','consultation'],'Source inventory')
 for s in ss+inherited:
  p=Path(s['path']);t=Path(s['text_path']);need(p.is_file() and sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw source '+s['id']);need(sha(t)==s['text_sha256'],'Derivative '+s['id']);fresh=extract(p);need(fresh==t.read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh;need(not s['governed_archive'],'Archival scope');need(datetime.fromisoformat(s['response_completed_at']).tzinfo is not None,'Capture timezone')
 for s in ss:need(not s['visual_review'],'Visual scope')
 verify(src['inherited_source_manifest_ref']);prior=read(old/'sources.json')['sources'];need(all(s in prior for s in inherited),'Inherited provenance')
 ref=src['retrieval_log'];need(sha(Path(ref['path']))==ref['sha256'],'Retrieval log hash');logs=read(Path(ref['path']));need(len(logs)==3,'Retrieval count')
 for s,l in zip(ss,logs):need(l['url']==s['url'] and l['status']==200 and l['sha256']==s['sha256'] and l['completed_at']==s['response_completed_at'],'Retrieval provenance')
 need('Published 15 July 2024' in texts['proposal'] and '5 pm AEST 11 August 2024' in texts['proposal'],'Reported proposal dates')
 aa=read(D/'anchors.json');need(len(aa['versions'])==2 and len(aa['rows'])==10 and len(aa['comparisons'])==5,'Anchor inventory');blocks={}
 expected={'c84':('F2024C00360','2024-04-11','2024-10-13','2024-07-15'),'c85':('F2024C01001','2024-10-14','2024-12-13','2024-10-31')}
 for v in aa['versions']:
  need(tuple(v[k] for k in ['compilation_id','start','end','case_date'])==expected[v['id']],'Version mapping');need(date.fromisoformat(v['start'])<=date.fromisoformat(v['case_date'])<=date.fromisoformat(v['end']),'Date containment');need(v['phrase'] in texts['versions'],'Register interval')
 for a in aa['rows']:
  t=texts[a['source_id']];start=t.rfind(a['start_marker']);end=t.find(a['end_marker'],start+len(a['start_marker']));need(start==a['start_character'] and end==a['end_character'] and end>start,'Anchor boundaries '+a['id']);b=t[start:end].strip();blocks[a['id']]=b;need(len(b)==a['characters'] and hashlib.sha256(b.encode()).hexdigest()==a['text_sha256'],'Anchor hash '+a['id'])
 for c in aa['comparisons']:need((blocks[c['c84_anchor']]==blocks[c['c85_anchor']])==c['equal_normalized_text'] is True,'Comparison '+c['provision'])
 for phrase in ['within 28 days after the day','in writing','before 1 January 2023','must consider','contact details']:need(phrase in blocks['c85-20AE'],'Required wording '+phrase)
 req=read(D/'requirements.json');need([x['provision'] for x in req['rows']]==['20AE('+str(i)+')' for i in range(1,8)] and len(req['adjacent_boundaries'])==3,'Requirements inventory');need(not req['application_records_verified'] and not req['whole_stc_eligibility_audited'],'Application scope')
 timing=read(D/'timing-check.json');pub=date.fromisoformat(timing['publication_date_as_reported']);cut=datetime.fromisoformat(timing['announced_cutoff']).date();cal=pub+timedelta(days=28);need(cal.isoformat()==timing['calculated_day28_after_publication']=='2024-08-12','Day 28');need((cut-pub).days+1==timing['announced_calendar_dates_inclusive']==28 and (cal-cut).days==timing['difference_in_calendar_dates']==1,'Date discrepancy');need(not timing['legal_deadline_adjudicated'] and timing['actual_submission_acceptance_on_calculated_date'] is None and timing['reconciliation']=='unresolved' and len(timing['assumptions'])==3,'Timing qualifications')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['PLS-F'+str(i) for i in range(1,6)],'Finding inventory');need([x['assertion_type'] for x in f['rows']]==['observed','declared','declared','derived','hypothesis'],'Assertion types')
 for x in f['rows']:need(set(x['source_ids'])<={'c84','c85','versions','inherited-proposal','inherited-consultation'} and set(x['anchor_ids'])<=set(blocks) and bool(x['qualification']),'Finding references')
 need(all(f['rows'][-1].get(k) for k in ['rationale','falsification_condition','alternative']),'Hypothesis controls');need(not any(f[k] for k in ['executed_nomination_verified','actual_compliance_adjudicated','delivered_improvements_verified','specific_product_or_certificate_event_verified','legal_deadline_adjudicated','date_discrepancy_resolved']),'Finding limits')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Decision attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision scope')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 log=read(D/'search-log.json');need(log['search_query_requests']==0 and log['successful_downloads']==3 and log['new_access_denials']==[] and not log['technical_failure']['retried'],'Access record');need(not any(log[k] for k in ['prior_blocked_or_failed_targets_requested','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'],'Next step scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in ss},'Unregistered citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'original_packet_files_protected':len(oldfiles),'new_official_html_hashes_checked':3,'inherited_CER_html_hashes_checked':2,'derived_text_hashes_and_fresh_extractions':5,'retrieval_logs_checked':1,'historical_intervals_and_case_dates_checked':2,'selected_provision_blocks_checked':10,'cross_edition_comparisons':5,'equal_comparisons':5,'requirements_rows':7,'accepted_bounded_findings':5,'timing_hypotheses_unresolved':1,'local_links_checked':len(links),'retained_holds':holds,'nsw_gates_unsatisfied':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Temporary HTML inputs, not governed archival; no new PDF or visual review.','Selected provisions only, not complete application/saving analysis or whole eligibility audit.','No executed nomination, compliance, legal deadline, invalidity or delivered improvement established.','Scoped file preservation, not whole-workspace/live-database or independent human/legal audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 result=check();print(json.dumps(result,indent=2));sys.exit(0 if result['ok'] else 1)
