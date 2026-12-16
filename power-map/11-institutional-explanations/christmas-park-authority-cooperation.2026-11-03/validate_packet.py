"""Local integrity and metadata consistency only; no network or source replay."""
from pathlib import Path
import hashlib,json,re,sys
D=Path(__file__).resolve().parent
R=D.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file(),'Missing '+x['path'])
  if p.is_file():need(sha(p)==x['sha256'],'Hash drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files']
 need(len(base)==len({x['path'] for x in base})==1023,'Protected inventory')
 for x in base:verify(x)
 src=read(D/'sources.json');sources=src['sources'];ids={x['id'] for x in sources};urls={x['url'] for x in sources}
 need(len(sources)==len(ids)==len(urls)==3,'Sources')
 need([x['reported_pdf_pages'] for x in sources]==[176,36,None],'Reported page metadata')
 need(all(x['source_hash'] is None for x in sources) and src['governed_archive'] is False,'Evidence level')
 anchors=read(D/'passage-anchors.json')['anchors'];aids={x['id'] for x in anchors};byid={x['id']:x for x in sources}
 need(len(anchors)==len(aids)==10,'Anchor metadata')
 for a in anchors:
  need(a['source_id'] in ids,'Anchor source')
  pages=byid[a['source_id']]['reported_pdf_pages'];page=a['physical_page']
  need((page is None and pages is None) or (isinstance(page,int) and pages is not None and 1<=page<=pages),'Locator metadata range')
  need(bool(a['limit']),'Missing anchor qualification')
 findings=read(D/'findings.json');rows=findings['findings'];dec=read(D/'decisions.json');log=read(D/'search-log.json');nxt=read(D/'next-step.json');mech=read(D/'mechanism.json')
 need([x['id'] for x in rows]==['CP-F1','CP-F2','CP-F3','CP-F4'],'Findings')
 for x in rows:
  need(x['assertion_type']=='declared' and bool(x['qualification']),'Finding scope')
  need(set(x['anchor_ids'])<=aids,'Finding anchor')
 need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in rows],'Decision coverage')
 need(all(x['status']=='accepted_bounded_research' and x['scope'] for x in dec['rows']),'Decision scope')
 need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and dec['individual_user_review'] is False and dec['independent_review'] is False,'Decision attribution')
 need(findings['unresolved_claims_accepted'] is False and dec['unresolved_claims_accepted'] is False,'Unresolved claims')
 for ref in [dec['authority_ref'],dec['handover_ref']]+dec['document_refs']:verify(ref)
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4']
 need(dec['retained_holds']==holds and dec['holds_released']==[],'Holds')
 need(dec['policy_adopted'] is False and dec['catalogue_or_canonical_application'] is False and dec['canonical_ids_allocated']==[],'Application boundary')
 need(all(x['canonical_identity_decided'] is False for x in mech['actors']) and mech['research_only'] is True,'Identity boundary')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')
 need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 need(len(log['queries'])==6 and set(log['primary_opened'])==urls,'Search coverage metadata')
 need(len(log['download_attempts'])==2 and {x['target'] for x in log['download_attempts']}=={x['url'] for x in sources[:2]},'Technical failure log')
 need(all('Complete failed technical retrieval' in x['status'] for x in log['download_attempts']),'Download outcome')
 need(log['new_denied_actions']==[] and log['prior_denied_targets_requested'] is False and dec['denied_routes_retried']==0,'Access boundary')
 need(log['source_bytes_retained']==log['visual_pages_reviewed']==log['external_communications']==dec['external_communications']==0,'Evidence/action scope')
 need(nxt['further_work_started'] is False and nxt['application_authorized'] is False and nxt['holds_unchanged'] is True,'Next task scope')
 # Failure outcomes were checked at creation. No dependence on temporary paths in later reruns.
 links=0
 for url in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in url:need(url in urls,'Unregistered report source')
  else:
   p=(D/url).resolve()
   if p!=D/'verification.json':need(p.is_file(),'Broken local link '+url)
   links+=1
 hv=read(R/'power-map/handover-overnight-v3.2026-11-03/verification.json')
 for ref in hv['output_files']:verify(ref)
 for path in hv['local_link_targets']:need((R/path).is_file(),'Broken handover target '+path)
 need(hv['ok'] and len(hv['local_link_targets'])==42,'Handover receipt')
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Output drift after receipt')
 for ref in base:verify(ref)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'source_references_checked':3,'source_byte_hashes_checked':0,'pdf_page_counts_checked':0,'visual_pages_checked':0,'anchor_metadata_checked':10,'queries_logged':6,'accepted_bounded_findings':4,'local_links_checked':links,'handover_links_rechecked':42,'retained_holds':holds,'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_production_queue_or_hold_changes':False,'limits':['Local hashes and analyst-record consistency only; no source search replay or independent review.','PDF page totals and locators are web-tool metadata, not local byte or visual verification.','No original approval, registration, exact commencement, historical legislation, executed agreement or operational outcomes established.','No governed archive, live-database or legal-validity audit.'],'packet_files':outputs}
if __name__=='__main__':
 result=check();print(json.dumps(result,indent=2));sys.exit(0 if result['ok'] else 1)
