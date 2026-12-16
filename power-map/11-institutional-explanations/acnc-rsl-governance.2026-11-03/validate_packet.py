"""Scoped preservation and reference-only evidence checks; no source refetches."""
from pathlib import Path
import json,hashlib,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2];H=R/'power-map/handover-overnight-v36.2026-11-03';P=D.parent/'aec-agreement-statutory-framework.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1920,'Inventory')
 for x in base:verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1917 and hv['local_links_checked']==262 and hv['all_three_AEC_agreement_receipts_reproduced'],'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');need(len(ss['sources'])==2 and not ss['source_bytes_used'] and ss['source_hashes_fresh_extractions_or_visual_pages_used']==0,'Reference-only sources')
 need([x['id'] for x in ss['sources']]==['acnc-release','annual2019'] and all('reference_only' in x['status'] for x in ss['sources']),'Source status')
 logs=[]
 for x in ss['capture_logs']:verify(x);logs+=read(R/x['path'])
 ex=ss['excluded_capture'];verify(ex['artifact']);need((R/ex['artifact']['path']).stat().st_size==ex['bytes'] and 'Excluded from findings' in ex['status'],'Excluded artifact metadata')
 need(len(logs)==3 and logs[0]['error']=='The read operation timed out' and logs[1]['status']==200 and logs[2]['error']=='HTTP Error 403: Forbidden','Capture outcomes')
 need(logs[1]['url']==ex['url'] and logs[1]['sha256']==ex['artifact']['sha256'] and logs[1]['bytes']==ex['bytes'],'Excluded successful download')
 aa=read(D/'anchors.json');need(aa['reference_only'] and aa['source_byte_hashes_or_verified_visual_pages']==0 and len(aa['manual_locators'])==6,'Manual scope')
 aids=[x['id'] for x in aa['manual_locators']];need(aids==['RSL-A'+str(i) for i in range(1,7)] and all(x['source_id'] in ['acnc-release','annual2019'] and x['locator'] for x in aa['manual_locators']),'Anchor references')
 m=read(D/'mechanism.json');need(len(m['actors'])==4 and m['actors'][1]['reported_ABN']=='78368138161','Actor distinctions')
 need([x['date'] for x in m['stages']]==['2018-05-15','2018-12','2019-10'] and m['stages'][-1]['classification']=='reported_future_proposal','Dates/proposal distinction')
 for x in m['stages']:need(set(x['anchor_ids'])<=set(aids) and x['limit'],'Stage reference')
 u=m['undertaking_report'];need(u=={'NSW_measures':15,'LifeCare_measures':4,'duration_years':3,'first_year_reporting':'quarterly','following_two_years_reporting':'annual','original_instrument_verified':False,'completion_verified':False},'Attributed undertaking scope')
 need(m['canonical_edges_proposed']==[] and len(m['gaps'])==5,'No application/gaps')
 fs=read(D/'findings.json');ids=[x['id'] for x in fs['rows']];need(ids==['RSL-F'+str(i) for i in range(1,5)] and fs['research_only'] and fs['original_undertaking_historical_law_or_completed_compliance_verified'] is False,'Findings scope')
 for x in fs['rows']:need(set(x['anchor_ids'])<=set(aids) and x['qualification'],'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['local_capture_attempts']==logs and len(sl['queries'])==7 and sl['new_HTTP403_targets']==2 and sl['technical_read_timeouts']==1,'Search coverage')
 need(sl['reader_denial']['url']==ex['url'] and sl['reader_denial']['reason']=='HTTP403 Forbidden' and sl['source_bytes_used_for_findings']==0 and sl['local_successful_downloads']==sl['excluded_downloads']==1 and sl['same_batch_post_denial_request'] is True,'Sequencing disclosure')
 need(not any(sl[k] for k in ['further_requests_after_combined_results_reviewed','prior_stopped_sources_requested','alternate_route_or_mirror_requests','outreach_upload_publication','pending_or_uncertain_actions']),'Subsequent restrictions')
 need(set(x['url'] for x in sl['source_stops'])==set(x['url'] for x in logs),'Exact stopped targets')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and nxt['original_undertaking_and_completion_chain_paused'] and not nxt['application_authorized'],'Next scope')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in [x['url'] for x in ss['sources']],'Source citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet file count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision36_links_checked':262,'reference_only_sources':2,'manual_anchors':6,'source_hashes_extractions_visual_pages_used_for_findings':0,'excluded_download_hash_checked':True,'accepted_bounded_findings':4,'new_HTTP403_targets':2,'technical_read_timeouts':1,'same_batch_post_denial_request_disclosed':True,'subsequent_source_requests':0,'original_instrument_historical_law_or_completion_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Reference consistency and scoped preservation, not independent reproduction of unavailable source passages.','2021capture excluded following disclosed same-batch sequencing error; hash check only.','Original instrument, exact terms, dates, delegation, completion and historical law unverified.','Attribution to institutions; no new adverse personal findings or causal outcome claims.','Assistant delegated research acceptance, not individual user or independent review.','Not a whole-workspace/live-database audit.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
