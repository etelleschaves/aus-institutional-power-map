"""Offline structural/evidence/preservation checks; no live status certification."""
from pathlib import Path
from datetime import datetime
import hashlib,json,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file(),'Missing '+x['path'])
  if p.is_file():need(sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1202,'Protected inventory')
 for x in base:verify(x)
 old=D.parent/'melbourne-c376-statutory-framework.2026-11-03';oldfiles=[p for p in old.iterdir() if p.is_file()];need(len(oldfiles)==11 and {str(p.relative_to(R)) for p in oldfiles}<={x['path'] for x in base},'Prior packet protection')
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'register','gazette-search','G9','S548','S514'} and len(sources)==5,'Source inventory');g=next(s for s in sources if s['id']=='G9');p=Path(g['path']);t=Path(g['text_path']);need(sha(p)==g['raw_sha256'] and p.stat().st_size==g['bytes'],'Gazette raw bytes');need(sha(t)==g['text_sha256'],'Extraction hash');fresh=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode();need(fresh==t.read_text(),'Fresh PDF extraction');need(int(re.search(r'^Pages:\s+(\d+)',subprocess.check_output(['pdfinfo',str(p)]).decode(),re.M)[1])==g['pdf_pages']==44,'Page count');need(not g['governed_archive'] and all(s['raw_sha256'] is None for s in sources if s['id']!='G9'),'Storage/evidence scope');need(datetime.fromisoformat(g['response_completed_at']).tzinfo is not None,'Capture timestamp')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Retrieval log');logs=read(Path(lr['path']));need(len(logs)==1 and logs[0]['status']==200 and logs[0]['url']==g['url'] and logs[0]['sha256']==g['raw_sha256'] and logs[0]['completed_at']==g['response_completed_at'],'Provenance')
 for x in ss['inherited_research']:verify(x)
 need(not ss['original_case_sources_retried_or_upgraded'],'Inherited evidence boundary')
 a=read(D/'anchors.json');need([x['pdf_page'] for x in a['pdf_rows']]==[1,12,13],'Anchor inventory');pages=fresh.split('\f')
 for x in a['pdf_rows']:need(hashlib.sha256(pages[x['pdf_page']-1].encode()).hexdigest()==x['page_text_sha256'] and sha(Path(x['render_path']))==x['render_sha256'] and x['visual_review'],'Anchor/render hash')
 norm=lambda t:re.sub(r'\s+',' ',t)
 need('No. G 9 Thursday 2 March 2023' in norm(pages[0]),'Cover date');need('Amendment C376melb' in pages[11] and 'MELBOURNE PLANNING SCHEME' in pages[11],'Case identity');need('Monday 17 April 2023' in norm(pages[12]),'Deadline');need(not a['cause_of_date_differences_established'] and all(not x['resolved'] for x in a['date_discrepancies']),'Date discrepancy scope')
 b=read(D/'browser-observations.json');obs=b['observations'];need(len(obs)==3,'Browser observation inventory')
 for x in obs:need(datetime.fromisoformat(x['observed_at'].replace('Z','+00:00')).tzinfo is not None and bool(x['limitation']),'Observation provenance/limit')
 fields=obs[0]['fields'];need(fields['amendment']=='C376melb' and fields['scheme']=='Melbourne' and fields['status']=='Approval Under Consideration' and fields['outcome']=='Pending' and fields['last_updated']=='Friday 15 August 2025','Recorded register status');need(fields['decision_date']=='Monday 28 July 2025' and fields['submissions_due']=='Sunday 16 April 2023','Recorded display conflicts')
 need(obs[1]['query']=='C376melb' and obs[1]['result_count']==1 and obs[1]['displayed_range']==[1,1] and obs[1]['results'][0]['url']==g['url']+'#page=12','Exact query coverage');need(obs[2]['query']=='C376' and obs[2]['result_count']==74 and obs[2]['displayed_range']==[1,50] and not obs[2]['second_page_read'] and len(obs[2]['first_six_results'])==6,'Broad query coverage');need(b['register_search']['results_reported']==75 and b['register_search']['range_read']==[1,20],'Register search limits')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['CR-F'+str(i) for i in range(1,5)],'Finding inventory');need(f['approval_date'] is None and f['operative_date'] is None and not any(f[k] for k in ['nonapproval_proven','noncommencement_proven','lapse_or_invalidity_found','actual_implementation_verified','date_conflicts_resolved']),'Outcome limits')
 for x in f['rows']:need(set(x['source_ids'])<=ids and bool(x['qualification']),'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Decision attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Research acceptance')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 s=read(D/'search-log.json');verify(s['inherited_denial_log']);need(len(s['web_queries'])==5 and len(s['public_browser_searches'])==3 and len(s['pdf_targets_opened'])==4 and len(s['technical_limits'])==2 and s['successful_downloads']==1 and s['failed_downloads']==[] and s['new_access_denials']==[],'Search inventory');need(not any(s[k] for k in ['denied_council_or_panel_targets_accessed','bypass_attempted','outreach_upload_publication','saved_search_or_alert_created','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['denied_targets_remain_stopped'] and nxt['holds_unchanged'] and not nxt['further_work_started'] and not nxt['application_authorized'],'Next-step boundary')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in sources},'Unregistered citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'prior_packet_files_protected':len(oldfiles),'official_pdf_raw_hashes_and_fresh_extractions':1,'selected_pdf_page_anchors_and_visual_render_hashes':3,'transcribed_browser_observations_structurally_checked':3,'web_reader_only_sources':2,'accepted_bounded_findings':4,'local_links_checked':len(links),'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'approval_or_operative_date_established':False,'nonapproval_or_noncommencement_proven':False,'limits':['Browser transcriptions checked for local consistency only, not live re-verification or raw server capture.','Broad Gazette page two and most PDFs unread; G22 timeout remains. Search does not prove absence.','Only cover and two notice pages visually checked; temporary source inputs are not governed archival.','Scoped file preservation, not live-database or independent human/legal audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
