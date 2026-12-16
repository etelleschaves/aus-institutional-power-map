"""Verify selected historical text, temporal mapping and scoped preservation."""
from pathlib import Path
from datetime import date,datetime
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1167,'Protected inventory')
 for x in base:verify(x)
 old=D.parent/'oaic-seven-eleven-determination.2026-11-03';oldfiles=[p for p in old.iterdir() if p.is_file()];need(len(oldfiles)==10 and {str(p.relative_to(R)) for p in oldfiles}<={x['path'] for x in base},'Prior packet protection')
 src=read(D/'sources.json');ss=src['sources'];texts={};need(len(ss)==7 and {s['id'] for s in ss}=={'c84','c86','c89','c84-metadata','c86-metadata','c89-metadata','versions'},'Source inventory')
 for s in ss:
  p=Path(s['path']);t=Path(s['text_path']);need(p.is_file() and sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw hash '+s['id']);need(sha(t)==s['text_sha256'],'Derivative hash');fresh=extract(p);need(fresh==t.read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh;need(not s['governed_archive'] and not s['visual_review'],'Capture scope');need(datetime.fromisoformat(s['response_completed_at']).tzinfo is not None,'Timestamp timezone')
 ref=src['retrieval_log'];need(sha(Path(ref['path']))==ref['sha256'],'Retrieval log hash');logs=read(Path(ref['path']));need(len(logs)==7,'Retrieval count')
 for s,l in zip(ss,logs):need(l['url']==s['url'] and l['status']==200 and l['sha256']==s['sha256'] and l['completed_at']==s['response_completed_at'],'Retrieval provenance')
 verify(src['inherited_case_source_manifest']);need(all(s['raw_sha256'] is None and not s['visual_review'] for s in read(old/'sources.json')['sources']),'Original evidence limits')
 aa=read(D/'anchors.json');need(len(aa['versions'])==3 and len(aa['rows'])==18 and len(aa['comparisons'])==6,'Anchor inventory');blocks={}
 expected={'c84':('C2020C00237','2020-07-01','2020-12-15',['2020-07-13']),'c86':('C2021C00139','2021-02-17','2021-06-16',['2021-02-21']),'c89':('C2021C00452','2021-09-04','2022-03-31',['2021-09-29','2021-10-12','2021-10-14'])}
 for v in aa['versions']:
  need((v['compilation_id'],v['start'],v['end'],[x['date'] for x in v['case_dates']])==expected[v['id']],'Version mapping');need(v['metadata_phrase'] in texts[v['id']+'-metadata'] and v['registration_phrase'] in texts[v['id']],'Historical metadata')
  for event in v['case_dates']:need(date.fromisoformat(v['start'])<=date.fromisoformat(event['date'])<=date.fromisoformat(v['end']),'Event containment')
  need(date.fromisoformat(v['registration_date'])>date.fromisoformat(v['case_dates'][0]['date']),'Registration distinct from operative date')
 for a in aa['rows']:
  t=texts[a['source_id']];start=t.rfind(a['start_marker']);end=t.find(a['end_marker'],start+len(a['start_marker']));need(start==a['start_character'] and end==a['end_character'] and end>start,'Anchor bounds '+a['id']);block=t[start:end].strip();blocks[a['id']]=block;need(len(block)==a['characters'] and hashlib.sha256(block.encode()).hexdigest()==a['text_sha256'],'Anchor hash '+a['id'])
 for c in aa['comparisons']:need((blocks[c['earlier_anchor']]==blocks[c['later_anchor']])==c['normalized_text_equal'] is True,'Cross-edition comparison')
 checks=[('c84-s42','whether to investigate'),('c86-s40','thinks it is desirable'),('c86-s43','Before commencing an investigation'),('c89-s43A','decide whether or not to hold a hearing'),('c89-s44','written notice'),('c89-s52','not binding or conclusive'),('c89-s52','reasonable and appropriate'),('c89-s55','within the specified period'),('c89-s55A','hearing de novo'),('c89-s55A','Federal Circuit and Family Court of Australia (Division 2)'),('c89-s55B','certificate is not prima facie evidence of a finding'),('c89-s96','subsection 52(1) or (1A)')]
 for aid,phrase in checks:need(phrase in blocks[aid],'Key statutory wording '+aid)
 fw=read(D/'framework.json');need([x['id'] for x in fw['rows']]==['L'+str(i) for i in range(1,7)] and not fw['case_application_proven'],'Framework scope')
 for x in fw['rows']:need(set(x['anchor_ids'])<=set(blocks) and bool(x['limit']),'Framework references')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['OL-F'+str(i) for i in range(1,6)] and [x['assertion_type'] for x in f['rows']]==['observed','declared','declared','declared','declared'],'Finding inventory')
 for x in f['rows']:need(set(x['source_ids'])<=set(texts) and set(x['anchor_ids'])<=set(blocks) and bool(x['qualification']),'Finding references')
 need(not any(f[k] for k in ['actual_compliance_verified','actual_enforcement_verified','actual_review_verified','case_procedural_compliance_verified','full_historical_merits_audit','corrigendum_deadline_effect_resolved','original_OAIC_evidence_upgraded']),'Case limits')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision scope')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 log=read(D/'search-log.json');need(log['query_requests']==5 and len(log['technical_web_failures'])==3 and all(not x['retried'] for x in log['technical_web_failures']) and log['successful_downloads']==7 and log['failed_downloads']==[] and log['new_access_denials']==[],'Access inventory');need(not any(log[k] for k in ['prior_failed_OAIC_downloads_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'],'Next-step boundary')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in ss},'Unregistered citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'original_packet_files_protected':len(oldfiles),'official_html_hashes_checked':7,'derived_text_hashes_and_fresh_extractions':7,'retrieval_logs_checked':1,'historical_intervals_checked':3,'case_dates_mapped':5,'selected_provision_blocks_checked':18,'cross_edition_comparisons':6,'equal_comparisons':sum(x['normalized_text_equal'] for x in aa['comparisons']),'framework_rows':6,'accepted_bounded_findings':5,'local_links_checked':len(links),'original_OAIC_source_hashes_or_visual_checks_added':0,'retained_holds':holds,'nsw_gates_unsatisfied':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Selected framework, not full historical merits, imported law or transition audit.','No actual compliance, enforcement, review or deadline-effect finding.','Temporary HTML inputs; no governed archival or PDF/visual review.','Scoped file preservation, not live-database or independent human/legal audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
