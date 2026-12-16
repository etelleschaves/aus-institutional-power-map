"""Bounded official-text, temporal and preservation verification."""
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1119,'Protected inventory')
 for x in base:verify(x)
 src=read(D/'sources.json');ss=src['sources'];need([x['id'] for x in ss]==['c12','c17','versions'],'Source inventory');texts={}
 for s in ss:
  p=Path(s['path']);t=Path(s['text_path']);need(p.is_file() and sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Source hash '+s['id']);need(sha(t)==s['text_sha256'],'Derivative hash');fresh=extract(p);need(fresh==t.read_text(),'Fresh HTML extraction');texts[s['id']]=fresh;need(not s['governed_archive'] and not s['visual_review'],'Source scope');need(datetime.fromisoformat(s['response_completed_at']).tzinfo is not None,'Capture timezone')
 ref=src['retrieval_log'];need(sha(Path(ref['path']))==ref['sha256'],'Retrieval log');logs=read(Path(ref['path']));need(len(logs)==3,'Download inventory')
 for s,l in zip(ss,logs):need(l['url']==s['url'] and l['status']==200 and l['sha256']==s['sha256'] and l['completed_at']==s['response_completed_at'],'Download provenance')
 aa=read(D/'anchors.json');need(len(aa['versions'])==2 and len(aa['rows'])==27 and len(aa['comparisons'])==10,'Anchor inventory');blocks={}
 expected={'c12':('C2012C00697','2012-10-04','2014-06-30','2014-06-26','15'),'c17':('C2018C00036','2018-02-21','2023-10-16','2021-05-27','17')}
 for v in aa['versions']:
  need((v['compilation_id'],v['interval_start'],v['interval_end'],v['report_publication_date'],v['performance_audit_section'])==expected[v['id']],'Version mapping');need(date.fromisoformat(v['interval_start'])<=date.fromisoformat(v['report_publication_date'])<=date.fromisoformat(v['interval_end']),'Report date containment');need(v['version_phrase'] in texts['versions'],'Register interval evidence')
 for a in aa['rows']:
  t=texts[a['source_id']];start=t.rfind(a['start_marker']);end=t.find(a['end_marker'],start+len(a['start_marker']));need(start==a['start_character'] and end==a['end_character'] and end>start,'Anchor boundaries '+a['id']);block=t[start:end].strip();blocks[a['id']]=block;need(len(block)==a['characters'] and hashlib.sha256(block.encode()).hexdigest()==a['normalized_block_sha256'],'Anchor hash '+a['id'])
 for c in aa['comparisons']:need((blocks[c['c12_anchor']]==blocks[c['c17_anchor']])==c['normalized_text_equal'],'Comparison '+c['section'])
 need('performance audit of an Agency' in blocks['c12-s15'] and 'auditing annual performance statements' in blocks['c17-s15'] and 'a Commonwealth entity' in blocks['c17-s17'],'Distinct numbered powers');need('28 days' in blocks['c12-s19'] and '28 days' in blocks['c17-s19'] and '14 days' in blocks['c12-s19'] and '14 days' in blocks['c17-s19'],'Comment periods');need('subsection 19(4)' in blocks['c17-s37'] and '(7) If the recipient' in blocks['c17-s19'],'Printed cross-reference retained');need(not aa['printed_cross_reference']['silently_corrected'] and not aa['printed_cross_reference']['legal_effect_resolved'],'Interpretation boundary')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['AS-F1','AS-F2','AS-F3','AS-F4','AS-F5','AS-F6'],'Finding inventory')
 for x in f['rows']:need(set(x['source_ids'])<=set(texts) and set(x['anchor_ids'])<=set(blocks) and bool(x['qualification']),'Finding evidence')
 need(f['inherited_report_evidence_mode']=='reference_only_web_reader_no_raw_hash_or_visual_check','Inherited limits');need(not any(f[x] for x in ['implementation_proven','actual_tabling_proven','specific_audit_provision_invocation_proven','entity_classification_legal_chain_fully_verified']),'Case limits')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Hold/application boundary')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 log=read(D/'search-log.json');need(len(log['query_requests'])==5 and log['new_access_denials']==[] and log['failed_downloads']==[],'Search inventory');need(not any(log[x] for x in ['original_anao_failed_downloads_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access limits');nxt=read(D/'next-step.json');need(not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'],'Next-step boundary')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in ss},'Unregistered citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'raw_official_html_hashes_checked':3,'derived_text_hashes_and_fresh_extractions':3,'retrieval_logs_checked':1,'historical_intervals_and_report_dates_checked':2,'selected_provision_blocks_checked':27,'cross_edition_comparisons':10,'equal_comparisons':sum(c['normalized_text_equal'] for c in aa['comparisons']),'accepted_bounded_findings':6,'local_links_checked':len(links),'original_anao_report_source_hashes_or_visual_checks_added':0,'retained_holds':holds,'nsw_gates_unsatisfied':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Selected historical framework, not full audit compliance or imported entity-classification verification.','No actual invocation, service, tabling, implementation or outcome finding.','Temporary HTML sources; no governed archival, PDF or visual review.','Scoped preservation, not whole-workspace/live-database or independent human/legal audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
