"""Scoped preservation and reference consistency; no source-byte reproduction."""
from pathlib import Path
from datetime import datetime
import json,hashlib,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2];H=R/'power-map/handover-overnight-v31.2026-11-03';P=D.parent/'fsanz-quail-statutory-framework.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1785,'Inventory')
 for x in base:verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1782 and hv['local_links_checked']==235 and hv['both_FSANZ_receipts_reproduced'],'v31 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'gazette','release','news'} and len(sources)==3,'Source inventory')
 for s in sources:
  need(s['evidence_mode']==('discovery_search_result_only' if s['id']=='news' else 'reference_only_primary_web_reader_text') and all(s[k] is None for k in ['path','sha256','text_path','text_sha256']) and not s['governed_archive'] and not s['visual_review'],'Reference scope')
 verify(ss['retrieval_log']);logs=read(R/ss['retrieval_log']['path']);need(len(logs)==3,'Attempts')
 for s,l in zip(sources,logs):
  need(s['id']==l['id'] and s['url']==l['url'] and l['status']=='failed; no retry' and l['error']=='The read operation timed out' and 'path' not in l,'Capture failure')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Attempt time')
 aa=read(D/'anchors.json')['rows'];aids={a['id'] for a in aa};need(len(aa)==10 and aids=={'APC-A'+str(i) for i in range(1,11)},'Anchors')
 for a in aa:need(a['source_id'] in {'gazette','release'} and a['locator'] and a['observation'] and a['mode']=='manual_reference_to_web_reader_text' and not a['source_byte_bound'] and not a['page_visual_checked'],'Manual reference limits')
 m=read(D/'mechanism.json');need([s['date'] for s in m['stages']]==['2024-08-06','2024-08-30','2024-09-30','2024-10-09','2024-10-10'],'Stage dates')
 for s in m['stages']:need(s['anchor_id'] in aids and bool(s['limit']),'Stage references')
 nums=['59137','65212','67445','68349','69085','69626','69680','81334','83116','85327','88705','93154'];need([x['registration_number'] for x in m['products']]==nums and len(set(nums))==12,'Product set')
 for x in m['products']:need(x['cancellation_date']=='2024-10-09' and x['canonical_id'] is None and x['name'] and x['holder_as_published'],'Product scope')
 rp=m['residual_permission'];need(rp['stated_one_year_endpoint']=='2025-10-09' and rp['prohibited']==['use in any circumstances','supply or causing supply'] and len(rp['other_endpoints'])==2 and not rp['current_validity_verified'],'Historical permit scope');need(m['canonical_edges_proposed']==[],'No edges')
 f=read(D/'findings.json');fids=[x['id'] for x in f['rows']];need(fids==['APC-F'+str(i) for i in range(1,7)] and f['research_only'] and all(v is False for k,v in f.items() if k not in ['rows','research_only']),'Research scope')
 for x in f['rows']:need(x['assertion_type']=='declared' and set(x['source_ids'])<={'gazette','release'} and set(x['anchor_ids'])<=aids and bool(x['qualification']),'Qualified findings')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==fids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'NSW gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==0 and sl['technical_capture_timeouts']==3 and sl['new_access_denials']==0,'Search counts');need([a['PDF_page'] for a in sl['visual_attempts']]==[4,5,10],'Visual attempt scope');need(not any(sl[k] for k in ['stopped_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']) and sl['inherited_source_stops_preserved'],'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next scope')
 links=[]
 for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in target:need(target in {s['url'] for s in sources},'Citation')
  else:
   p=(D/target).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision31_links_checked':235,'prior_FSANZ_validation':'Pinned v31 receipt confirms both receipts reproduced; no redundant rerun for this distinct case','reference_only_primary_sources':2,'discovery_only_sources':1,'raw_source_hashes_checked':0,'fresh_source_extractions':0,'visual_pages_reviewed':0,'manual_locators_checked_for_consistency':10,'products_manually_crosschecked':12,'accepted_bounded_findings':6,'technical_capture_timeouts':3,'new_access_denials':0,'stopped_source_retries':0,'original_delegation_historical_law_current_status_or_performance_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Reference-only primary web text, no original source bytes, reproducible extraction or completed visual review.','Manual locators/product tables checked for internal consistency; tests do not verify source truth.','Historical decision and instructions, not current permission, original delegation, full legislative validation or actual disposal/compliance.','Three direct capture timeouts and one screenshot timeout stopped; no download retries.','Scoped preservation, not full workspace/live database audit or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
