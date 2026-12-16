"""Validate local integrity and scope; does not verify inaccessible source bytes."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate():
 errors=[]
 warnings=['Primary PDF bytes, extraction and visual checks unavailable after direct-download HTTP403; no retries.','Historical Act and actual review outcome not independently verified.']
 def check(ok,msg):
  if not ok:errors.append(msg)
 def pin(r):
  p=ROOT/r['path'];check(p.is_file() and sha(p)==r['sha256'],'Hash drift '+r['path'])
 base=read(HERE/'preservation-baseline.json')['files'];check(len(base)==len({r['path'] for r in base})==952,'Protected inventory')
 for r in base:pin(r)
 src=read(HERE/'sources.json');sources={s['id']:s for s in src['sources']};check(len(sources)==2,'Source inventory')
 for s in sources.values():
  check(s['local_source_copy'] is None and s['sha256'] is None and s['retrieved_at'] is None and not s['governed_archive'] and not s['visual_review_completed'] and not s['source_bytes_verified'] and s['inspection_completed_before_download_denial'],'Source limitation promotion')
 anchors={a['id']:a for a in read(HERE/'passage-anchors.json')['anchors']};check(len(anchors)==6,'Anchor inventory')
 for a in anchors.values():check(a['source_id'] in sources and 1<=a['physical_page']<=sources[a['source_id']]['pages_reported_by_web_tool'] and bool(a['locator']),'Locator metadata')
 fd=read(HERE/'findings.json');findings={f['id']:f for f in fd['findings']};check(len(findings)==3 and fd['research_only'] and not fd['canonical_review_state_assigned'] and len(fd['not_accepted_as_established'])==5,'Research scope')
 for f in findings.values():check(set(f['anchor_ids'])<=set(anchors) and bool(f['qualification']),'Finding support metadata')
 d=read(HERE/'decisions.json')
 for r in [d['authority_ref'],d['prior_packet_ref']]+d['document_refs']:pin(r)
 check(d['approval_actor']=='assistant_acting_under_delegated_authority' and not d['individual_user_review'] and not d['independent_review'],'Decision attribution')
 check({r['finding_id'] for r in d['rows']}==set(findings),'Acceptance coverage')
 for r in d['rows']:check(r['status']=='accepted_bounded_research' and r['scope']==findings[r['finding_id']]['qualification'],'Acceptance limits')
 old=read(HERE.parent/'victoria-retail-conditions.2026-11-03/decisions.json');check(d['retained_holds']==old['retained_holds'] and len(d['retained_holds'])==11 and not d['holds_released'],'Hold drift')
 check(not d['policy_adopted'] and not d['catalogue_or_canonical_application'] and not d['canonical_ids_allocated'] and d['denied_routes_retried']==d['uploads']==d['external_communications']==0,'Application/action boundary')
 policy=read(ROOT/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');check(not policy['readiness']['policy_adopted'] and len(policy['release_gates'])==7 and all(g['status']=='not_satisfied_by_this_draft' for g in policy['release_gates']),'Policy gates')
 log=read(HERE/'search-log.json');check(len(log['denied_actions'])==3 and log['previously_denied_sources_reopened']==0 and log['no_outreach_or_publication'],'Search scope')
 for a in log['denied_actions']:check(a['status']=='denied' and a['retries_after_denial']==a['alternate_routes_after_denial']==0 and bool(a['completed_before_denial']) and bool(a['outcome']),'Denied action status')
 check(set(s['url'] for s in sources.values())<=set(a['target'] for a in log['denied_actions']),'Source access record')
 nxt=read(HERE/'next-step.json');check(nxt['status']=='bounded_text_based_research_complete_with_source_verification_gaps' and not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'] and not nxt['source_denials_pending_or_uncertain'],'Stop scope')
 for l in re.findall(r'\]\(([^)]+)\)',(HERE/'README.md').read_text()):
  if not l.startswith('https://') and l!='verification.json':check((HERE/l).is_file(),'Broken report link')
 receipt=HERE/'verification.json'
 if receipt.exists():
  pins=read(receipt)['packet_files'];check({r['path'] for r in pins}=={str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p!=receipt},'Packet inventory')
  for r in pins:pin(r)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':warnings,'protected_files_checked':len(base),'primary_sources_text_reviewed_before_denial':2,'source_hashes_checked':0,'pdf_page_counts_independently_checked':0,'fresh_text_derivations_checked':0,'visual_pages_reviewed':0,'anchor_metadata_checks':len(anchors),'source_content_automatically_validated':False,'accepted_bounded_findings':3,'retained_holds':d['retained_holds'],'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_production_code_queue_or_hold_changes':False,'validation_scope':'Local integrity, metadata and declared qualifications only; not inaccessible source integrity, legal truth or a live-database audit.'}
if __name__=='__main__':
 result=validate();print(json.dumps(result,indent=2));raise SystemExit(0 if result['ok'] else 1)
