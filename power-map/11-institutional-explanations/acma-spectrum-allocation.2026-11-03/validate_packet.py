"""Offline scoped integrity and arithmetic checks; never reads excluded RSL artifact."""
from pathlib import Path
from datetime import datetime
from urllib.parse import unquote
import json,hashlib,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2];H=R/'power-map/handover-overnight-v37.2026-11-03';P=D.parent/'acnc-rsl-statutory-framework.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1945,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R),'No external artifacts in protected inventory'
  verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1942 and hv['local_links_checked']==267 and hv['RSL_case_receipt_pinned_only'] and not hv['excluded_report_opened_hashed_or_used'],'Handover scope')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');assert ss['retrieval_log']['path']=='/tmp/maw-spectrum-20261103/retrieval-log.json';verify(ss['retrieval_log']);logs=read(Path(ss['retrieval_log']['path']));need(len(logs)==len(ss['sources'])==3,'Source count')
 urls=[]
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['url']==l['url'] and s['retrieval_attempt']==l and s['url'].startswith('https://www.acma.gov.au/'),'Provenance')
  need(l['status']=='failed; no retry' and l['error']=='The read operation timed out','Stopped capture')
  need(all(not s[k] for k in ['governed_archive','source_bytes_pinned','text_freshly_extracted','visual_review']),'Evidence limits')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Truthful time');urls.append(s['url'])
 aa=read(D/'anchors.json');need(aa['type']=='manual_web_reader_locators' and not aa['source_text_reproduced'] and aa['PDF_visual_pages']==0 and len(aa['rows'])==11,'Manual anchors');aids={x['id'] for x in aa['rows']}
 need(len(aids)==11 and all(x['source_id'] in {s['id'] for s in ss['sources']} and x['locator'] and x['observation'] for x in aa['rows']),'Anchor refs')
 c=read(D/'allocation.json');need(sum(c[k] for k in ['band37_price','band34_auction_excluding_direct_price','direct_leftover_price'])==c['reported_total']==sum(x['price'] for x in c['bidders'])==721766300,'Price reconciliation');need(c['band34_auction_excluding_direct_price']+c['direct_leftover_price']==c['band34_including_direct_price']==25856300,'Band price scope')
 n=sum(c['leftovers'].values());need(n==28 and c['leftovers']['direct']==26 and c['leftovers']['assignment_stage_WA']==2,'Leftovers')
 for field,total in [('available','reported_available'),('allocated','reported_allocated')]:
  need(c['auction37'][field]+c['auction34_excluding_leftovers'][field]+n==c[total],'Overall count '+field)
  need(c['auction34_excluding_leftovers'][field]+n==c['reported_band34_including_leftovers'][field],'Band count '+field)
 need(c['reported_allocated']==sum(x['lots'] for x in c['bidders'])==574 and c['reported_available']==588,'Bidder counts');need(c['reported_available']-c['reported_allocated']==14,'Unallocated count')
 need(c['NBN_label_discrepancy']['release']!=c['NBN_label_discrepancy']['results_PDF'] and c['canonical_edges_proposed']==[] and c['verified_licence_numbers']==[],'Identity/implementation limits')
 need(all(not c[k] for k in ['exact_licence_commencement_verified','bank_settlement_verified','network_or_consumer_outcomes_verified','historical_statutory_text_verified']),'Non-inference')
 fs=read(D/'findings.json');ids=[x['id'] for x in fs['rows']];need(fs['research_only'] and ids==['SP-F'+str(i) for i in range(1,6)],'Findings');need(all(set(x['anchor_ids'])<=aids and x['qualification'] for x in fs['rows']),'Qualified references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['capture_failures']==3 and sl['stopped_targets']==urls and sl['new_HTTP_denials']==sl['stopped_source_retries']==0,'Stops');need(not any(sl[k] for k in ['excluded_RSL_report_opened_hashed_or_used','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next boundary')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(unquote(t) in [unquote(u) for u in urls],'Source link')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet file count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision37_links_checked':267,'reference_only_primary_sources':3,'manual_anchor_locators':11,'fresh_source_extractions':0,'PDF_visual_pages':0,'local_capture_timeouts':3,'new_HTTP_denials':0,'stopped_source_retries':0,'excluded_RSL_report_accessed':False,'accepted_bounded_findings':5,'price_and_lot_reconciliations_passed':not any('count' in e or 'reconciliation' in e or 'price scope' in e for e in errors),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Reference-only reader observations, not repeatable source-byte extraction or archive.','No PDF visual review or individual licence, identity, settlement or outcomes verification.','Scoped integrity, not whole workspace/live database audit.','Assistant delegated acceptance; no individual user or independent review.','RSL case validator intentionally not rerun; excluded artifact untouched.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
