"""Verify scoped files and reference consistency; not source-text reproduction."""
from pathlib import Path
from datetime import datetime
import json,hashlib,re,sys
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1252,'Protected inventory')
 for x in base:verify(x)
 H=R/'power-map/handover-overnight-v11.2026-11-03';hr=read(H/'verification.json');need(hr['ok'] and hr['protected_files_checked']==1249 and hr['local_links_checked']==104,'Handover receipt')
 for x in hr['output_files']:verify(x)
 for x in hr['local_link_targets']:need((R/x).is_file(),'Handover link '+x)
 s=read(D/'sources.json');sources=s['sources'];ids={x['id'] for x in sources};need(ids=={'judgment','commencement','penalty-release','explainer'} and len(sources)==4,'Source inventory')
 for x in sources:need(x['evidence_mode']=='reference_only_primary_html_web_text' and all(x[k] is None for k in ['path','sha256','text_path','text_sha256']) and not x['governed_archive'] and not x['visual_review'],'Source scope')
 lr=s['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Failure log');logs=read(Path(lr['path']));need(len(logs)==4 and all('error' in x and 'path' not in x for x in logs),'No captured bytes')
 for x,l in zip(sources,logs):
  need(x['url']==l['url'],'Source log link');need(datetime.fromisoformat(l['started_at'])<=datetime.fromisoformat(l['completed_at']) and datetime.fromisoformat(l['completed_at']).tzinfo is not None,'Failure timestamps')
 need(logs[0]['error']=='HTTP Error 403: Forbidden' and all(x['error']=='The read operation timed out' for x in logs[1:]),'Access classifications')
 aa=read(D/'anchors.json')['rows'];aids={x['id'] for x in aa};need(aids=={'NV-A'+str(i) for i in range(1,9)} and len(aa)==8,'Manual anchors')
 for x in aa:need(x['source_id'] in ids and bool(x['locator']) and bool(x['observation']) and x['mode']=='manual_reference_to_web_reader_text' and not x['source_byte_bound'] and not x['page_visual_checked'],'Anchor scope')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['NV-F'+str(i) for i in range(1,7)] and all(v is False for k,v in f.items() if k!='rows'),'Findings/limits')
 for x in f['rows']:need(x['assertion_type']=='declared' and set(x['source_ids'])<=ids and set(x['anchor_ids'])<=aids and bool(x['qualification']),'Finding references')
 m=read(D/'mechanism.json');need(len(m['actors'])==4 and len(m['stages'])==4 and m['canonical_ids_allocated']==[],'Mechanism scope');need(m['money']['penalty_amount']==1916250 and m['money']['currency']=='AUD' and m['money']['payee']=='Commonwealth' and m['money']['paid'] is None,'Money distinctions')
 for x in m['stages']:need(x['anchor_id'] in aids and bool(x['limit']),'Stage reference')
 need('14 May 2024' in f['rows'][4]['statement'] and '14 May 2020' in f['rows'][4]['statement'],'Temporal discrepancy retained')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Acceptance scope')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and len(sl['queries'])==2 and sl['successful_downloads']==0 and len(sl['technical_download_failures'])==3 and len(sl['new_access_denials'])==1,'Coverage/status')
 need(sl['new_access_denials'][0]['url']==sources[0]['url'] and not any(sl[k] for k in ['denied_operation_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access stop')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['further_work_started'] and not nxt['application_authorized'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {x['url'] for x in sources},'Unregistered citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_links_checked':104,'reference_only_primary_sources':4,'raw_source_hashes_checked':0,'fresh_source_extractions':0,'visual_pages_reviewed':0,'manual_locators_checked_for_consistency':8,'accepted_bounded_findings':6,'mechanism_stages':4,'local_links_checked':len(links),'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'payment_outcomes_current_status_or_appeal_verified':False,'limits':['Reference-only web readings; no source bytes, reproducible source extraction or visual review.','Court reading limited to header/orders and opening reasons; later reasons/annexures unreviewed.','Direct Court403 stop; three Commission download timeouts; no further access attempts.','Scoped file preservation and internal consistency, not independent legal review or live-database audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
