"""Read-only local integrity checks; no source request or historical search replay."""
from pathlib import Path
import hashlib,json,re,sys
from urllib.parse import urlparse
D=Path(__file__).resolve().parent
R=D.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(ref):
  p=R/ref['path'];need(p.is_file(),'Missing '+ref['path'])
  if p.is_file():need(sha(p)==ref['sha256'],'Hash drift '+ref['path'])
 base=read(D/'preservation-baseline.json')['files']
 need(len(base)==len({x['path'] for x in base})==982,'Protected inventory count')
 for x in base:verify(x)
 source=read(D/'sources.json')['rows'];ids={x['id'] for x in source};urls={x['url'] for x in source}
 need(len(source)==len(ids)==len(urls)==12,'Source coverage')
 need(sum(x['role']=='substantive' for x in source)==6,'Substantive source count')
 allowed={'www.competitiontribunal.gov.au','www.fedcourt.gov.au'}
 for x in source:
  need(urlparse(x['url']).hostname in allowed,'Unexpected source host')
  need(x['source_sha256'] is None and x['local_source_path'] is None,'Reference-only status')
 cov=read(D/'coverage.json');entries=cov['decision_indexes']
 need([(x['year'],x['displayed_entries']) for x in entries]==[(2016,11),(2017,5)],'Decision index coverage')
 for x in entries:
  need(x['source_id'] in ids,'Index source missing')
  need(len(x['entries'])==x['displayed_entries'],'Index entry count')
  need(len({e['citation'] for e in x['entries']})==x['displayed_entries'],'Duplicate indexed citation')
  need(x['identified_target_match'] is False and x['full_judgments_read'] is False,'Search scope overstatement')
 reports=cov['annual_report_observations']
 need([(x['opening_matters'],x['commenced_matters'],x['finalised_matters']) for x in reports]==[(8,12,11),(9,3,4)],'Reported activity observation changed')
 for x in reports:need(x['source_id'] in ids,'Report source missing')
 log=read(D/'search-log.json')
 need(len(log['queries'])==6,'Query count')
 need(set(log['source_urls_opened'])==urls,'Navigation source coverage')
 need(log['direct_accc_requests']==log['denied_routes_retried']==0,'Access boundary')
 need(log['new_denied_actions']==[] and log['outreach'] is False,'Unexpected action status')
 need(len(log['transient_failures'])==1,'Transient failure log')
 finding=read(D/'findings.json');dec=read(D/'decisions.json');nxt=read(D/'next-step.json')
 need([x['id'] for x in finding['rows']]==['VT-F1','VT-F2','VT-F3'],'Finding inventory')
 for x in finding['rows']:need(set(x['source_ids'])<=ids,'Unknown finding source')
 need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in finding['rows']],'Decision coverage')
 need(all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Disposition scope')
 need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and dec['individual_user_review'] is False and dec['independent_review'] is False,'Attribution')
 need(dec['unresolved_claims_accepted'] is False and len(finding['unresolved_propositions'])==5,'Unresolved claims')
 for x in [dec['authority_ref'],dec['prior_packet_ref'],dec['handover_ref']]+dec['document_refs']:verify(x)
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4']
 need(dec['retained_holds']==holds and dec['holds_released']==[],'Holds')
 need(dec['policy_adopted'] is False and dec['catalogue_or_canonical_application'] is False and dec['canonical_ids_allocated']==[],'Application boundary')
 need(nxt['further_work_started'] is False and nxt['application_authorized'] is False and nxt['holds_unchanged'] is True,'Continuation scope')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')
 need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 links=0
 for url in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in url:need(url in urls,'Report remote link not in source register')
  else:
   p=(D/url).resolve()
   if p!=D/'verification.json':need(p.is_file(),'Broken local link '+url)
   links+=1
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Output drift after receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'public_html_references_checked':len(source),'source_byte_hashes_checked':0,'pdf_or_visual_checks':0,'queries_logged':6,'decision_index_entries_checked':sum(len(x['entries']) for x in entries),'annual_reporting_periods':2,'local_links_checked':links,'accepted_bounded_findings':3,'review_history_resolved':False,'retained_holds':holds,'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_production_queue_or_hold_changes':False,'limits':['Local integrity and analyst-record consistency, not a replay or independent verification of the public search.','No raw source-byte hashes, governed archival, PDF or visual verification.','No complete historical filing register or full judgment search; no negative factual conclusion from silence.','No actual commencement or bargaining finding; no live-database or legal-validity audit.','Initial off-domain search snippets excluded; no direct denied-source requests.'],'packet_files':outputs}
if __name__=='__main__':
 result=check();print(json.dumps(result,indent=2));sys.exit(0 if result['ok'] else 1)
