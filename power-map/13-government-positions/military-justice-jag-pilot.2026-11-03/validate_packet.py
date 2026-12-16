"""Offline integrity and selected-source checks; no legal-validity determination."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import date,datetime,timedelta
import hashlib,json,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip-=1
 def handle_data(self,t):
  if not self.skip:self.parts.append(t)
def extract(p):
 h=Parser();h.feed(p.read_text());return re.sub(r'\s+',' ',' '.join(h.parts))
def check():
 errors=[]
 def need(test,msg):
  if not test:errors.append(msg)
 def verify(ref):
  p=R/ref['path'];need(p.is_file(),'Missing '+ref['path'])
  if p.is_file():need(sha(p)==ref['sha256'],'Hash drift '+ref['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({r['path'] for r in base})==1060,'Baseline count')
 for ref in base:verify(ref)
 ss=read(D/'sources.json')['sources'];byid={s['id']:s for s in ss};urls={s['url'] for s in ss};texts={};rawcount=0;refcount=0
 need(len(ss)==len(byid)==len(urls)==6,'Source count')
 for s in ss:
  need(s['governed_archive'] is False,'Archival scope')
  if s['evidence_mode']=='temporary_bytes_and_derived_text':
   rawcount+=1;p=Path(s['local_path']);t=Path(s['text_path']);need(p.is_file() and t.is_file(),'Source missing '+s['id'])
   if not p.is_file() or not t.is_file():continue
   need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Source drift '+s['id']);need(sha(t)==s['text_sha256'],'Text drift '+s['id']);fresh=extract(p);need(fresh==t.read_text(),'Extraction drift '+s['id']);texts[s['id']]=fresh
   stamp=datetime.fromisoformat(s['response_completed_at']);need(stamp.tzinfo is not None and stamp.date().isoformat()=='2026-11-03','Timestamp '+s['id']);need(s['final_url']==s['url'],'Redirect consistency')
  else:
   refcount+=1;need(s['evidence_mode']=='web_reader_text_only' and all(s[k] is None for k in ['sha256','text_sha256','local_path','text_path','response_completed_at']),'Reference-only provenance')
 need(rawcount==4 and refcount==2,'Evidence modes');need(byid['MJ-S5']['visual_review'] is False and byid['MJ-S5']['reported_pdf_pages']==50,'PDF limitations');need(not Path('/tmp/maw-jag-20261103/report.pdf').exists(),'Unexpected unverified PDF')
 temporal=read(D/'temporal-scope.json');eds=temporal['editions'];need([x['id'] for x in eds]==['C2022C00344','C2023C00469'],'Edition identifiers')
 for e in eds:need(e['id'] in texts[e['metadata_source']],'Edition source '+e['id'])
 need('13 December 2022 - 27 November 2023' in texts['MJ-S2'] and '28 November 2023 - 10 December 2024' in texts['MJ-S1'],'Edition ranges')
 lo=date.fromisoformat(temporal['reporting_period']['from']);hi=date.fromisoformat(temporal['reporting_period']['through']);day=lo
 while day<=hi:
  need(sum(date.fromisoformat(e['from'])<=day<=date.fromisoformat(e['through']) for e in eds)==1,'Reporting day coverage '+str(day));day+=timedelta(days=1)
 letter=date.fromisoformat(temporal['printed_report_letter_date']);need(date.fromisoformat(eds[1]['from'])<=letter<=date.fromisoformat(eds[1]['through']),'Letter date coverage')
 need(all(temporal[k] is None for k in ['minister_receipt_date','house_tabling_dates','historical_first_publication_date']),'Unknown event dates');need(all(temporal[k] is False for k in ['current_law_claimed','timely_reporting_or_tabling_compliance_established','actual_appointment_or_direction_established','specific_review_exercise_or_outcome_established']),'Unestablished claims')
 ps=read(D/'provisions.json');need(len(ps['rows'])==len({p['id'] for p in ps['rows']})==22,'Provision count');blocks={}
 for p in ps['rows']:
  t=texts[p['source_id']];i=t.rfind(p['heading_prefix']);j=t.find(p['next_heading_prefix'],i+len(p['heading_prefix']));need(0<=i<j and i==p['normalized_start'] and j==p['normalized_end'],'Block offsets '+p['id']);b=t[i:j];need(hashlib.sha256(b.encode()).hexdigest()==p['block_sha256'],'Block hash '+p['id']);blocks[(p['source_id'],p['section'])]=b
 need(len(ps['comparisons'])==len({x['section'] for x in ps['comparisons']})==11,'Comparison count')
 for c in ps['comparisons']:need(c['identical_normalized_text'] and blocks[(c['earlier_source'],c['section'])]==blocks[(c['later_source'],c['section'])],'Selected equality '+c['section'])
 for sec,fragment in [('154','opinion on a question of law'),('155','sufficient grounds'),('156','shall not exercise'),('188B','subsection 154(4)'),('196A','15 sitting days')]:need(fragment in blocks[('MJ-S3',sec)],'Key condition '+sec)
 a=read(D/'passage-anchors.json');need(a['source_id']=='MJ-S5' and a['visual_reviews']==[] and len(a['rows'])==2,'Text-only anchor scope');need([x['physical_page'] for x in a['rows']]==[3,8] and sum(len(x['quote'].split()) for x in a['rows'])<=25,'Page/quotation scope')
 f=read(D/'findings.json');dec=read(D/'decisions.json');nxt=read(D/'next-step.json');log=read(D/'search-log.json');ids=[x['id'] for x in f['rows']];need(ids==['MJ-F'+str(i) for i in range(1,7)],'Findings inventory');need([x['assertion_type'] for x in f['rows']]==['declared']*4+['observed','declared'],'Assertion types')
 for x in f['rows']:
  need(set(x['source_ids'])<=set(byid) and bool(x['qualification']),'Finding support '+x['id'])
  for s in x.get('provision_sections',[]):need(('MJ-S3',s) in blocks and ('MJ-S4',s) in blocks,'Provision link '+x['id'])
  for aid in x.get('anchor_ids',[]):need(aid in [r['id'] for r in a['rows']],'Passage link '+x['id'])
 need(f['research_only'] and not f['sensitive_person_level_conclusions'] and not f['catalogue_coverage_changed'],'Research scope')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] for x in dec['rows']),'Acceptance coverage')
 need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 for ref in [dec['authority_ref'],dec['handover_ref']]+dec['document_refs']:verify(ref)
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[],'Holds');need(not dec['policy_adopted'] and not dec['catalogue_or_canonical_application'] and dec['canonical_ids_allocated']==[] and not dec['specific_exercise_receipt_tabling_or_compliance_accepted'],'Application limits')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 need(len(log['queries'])==3 and len(log['technical_failures'])==3 and log['new_access_denials']==[],'Search scope');need(all(log[k] is False for k in ['prior_denied_sources_requested','prior_failed_sources_retried','pending_or_uncertain_writes','outreach_upload_publication']),'Access boundaries');need(not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'],'Next-task boundary')
 links=[]
 for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in target:need(target in urls,'Unregistered citation '+target)
  else:
   p=(D/target).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+target);links.append(str(p.relative_to(R)))
 h=read(R/'power-map/handover-overnight-v4.2026-11-03/verification.json')
 for ref in h['output_files']:verify(ref)
 for target in h['local_link_targets']:need((R/target).is_file(),'Handover broken link '+target)
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Packet drift after receipt')
 for ref in base:verify(ref)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'raw_source_hashes_checked':rawcount,'derived_text_hashes_checked':rawcount,'fresh_html_derivations_checked':rawcount,'reference_only_sources':refcount,'report_raw_hash_or_visual_checks':0,'selected_statutory_blocks_checked':len(ps['rows']),'cross_edition_comparisons':len(ps['comparisons']),'reporting_period_days_covered':(hi-lo).days+1,'report_text_anchors_recorded':2,'accepted_bounded_findings':6,'local_links_checked':len(links),'handover_links_rechecked':len(h['local_link_targets']),'retained_holds':holds,'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_production_queue_or_hold_changes':False,'limits':['Scoped integrity and analyst-record consistency only; no independent human or legal-validity review.','Report and index reference-only: no local PDF bytes, fresh extraction, verified page count or visual review.','No specific review, executed appointment/delegation/direction, ministerial receipt, tabling, compliance or outcomes established.','Four temporary Register captures with current response timestamps, not governed archives.','No full-workspace/live-database or exhaustive legal history audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
