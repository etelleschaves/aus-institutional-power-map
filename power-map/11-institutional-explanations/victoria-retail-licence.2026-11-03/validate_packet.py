"""Read-only integrity checks for bounded Victorian licensing research."""
import hashlib,json,re,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate():
 errors=[];warnings=[]
 def check(ok,msg):
  if not ok:errors.append(msg)
 def pin(r):
  p=ROOT/r['path'];check(p.is_file() and sha(p)==r['sha256'],'Hash drift: '+r['path'])
 def temporary(r):
  p=Path(r['path'])
  if not p.exists():warnings.append('Temporary input missing; not checked: '+str(p));return 0
  check(sha(p)==r['sha256'] and p.stat().st_size==r['bytes'],'Temporary input drift: '+str(p));return 1
 base=read(HERE/'preservation-baseline.json')['files']
 check(len(base)==len({r['path'] for r in base})==927,'Protected inventory')
 for r in base:pin(r)
 source_doc=read(HERE/'sources.json');sources={s['id']:s for s in source_doc['sources']};texts={};inputs=pdfs=derivations=0
 check(len(sources)==6,'Source inventory')
 for s in sources.values():
  check(s['retrieved_at'] is None and s['observed_on']=='2026-11-03' and not s['governed_archive'],'Source provenance')
  for r in s['inputs']:inputs+=temporary(r)
  if s['kind']!='official_pdf':continue
  pdf=Path(s['pdf_path']);txt=Path(s['text_path'])
  if txt.exists():texts[s['id']]=txt.read_text().split('\f')
  if pdf.exists():
   info=subprocess.run(['/opt/homebrew/bin/pdfinfo',str(pdf)],capture_output=True,text=True,check=True).stdout
   m=re.search(r'^Pages:\s+(\d+)',info,re.M);check(m and int(m.group(1))==s['pages'],'Page count '+s['id']);pdfs+=1
   if txt.exists():
    derived=subprocess.run(['/opt/homebrew/bin/pdftotext','-layout',str(pdf),'-'],capture_output=True,text=True,check=True).stdout
    check(derived==txt.read_text(),'Text derivation '+s['id']);derivations+=1
 selection=source_doc['historical_act_selection']
 check(selection['effective_from']<=selection['event_date']<selection['next_version_from'] and selection['version']=='096' and selection['next_version']=='097','Historical version selection')
 idx=Path(sources['VL-S4']['inputs'][0]['path'])
 if idx.exists():
  html=idx.read_text();check('"2023-06-07","096"' in html and '"2024-07-01","097"' in html and sources['VL-S1']['url'] in html,'Historical index linkage')
 webpage=Path(sources['VL-S5']['inputs'][0]['path'])
 if webpage.exists():
  html=webpage.read_text();check(all(x in html for x in ['Application date','1 March 2024','17 April 2024','2024-02-26']),'Webpage date discrepancy')
 ad=read(HERE/'passage-anchors.json');anchors={a['id']:a for a in ad['anchors']};check(len(anchors)==13,'Anchor inventory');pagechecks=0
 for a in anchors.values():
  check(a['source_id'] in sources and 1<=a['page']<=sources[a['source_id']]['pages'] and bool(a['limit']),'Anchor metadata')
  if a['source_id'] in texts:
   text=' '.join(texts[a['source_id']][a['page']-1].split())
   check(all(f in text for f in a['check_fragments']),'Anchor content '+a['id']);pagechecks+=1
 visual=read(HERE/'visual-review.json');images=sum(temporary(r) for r in visual['images'])
 check(len(visual['images'])==11 and not visual['independent_review'],'Visual scope')
 for sid in ['VL-S1','VL-S2','VL-S3']:check([r['page'] for r in visual['images'] if r['source_id']==sid]==sources[sid]['visual_pages'],'Visual inventory '+sid)
 fdoc=read(HERE/'findings.json');findings={f['id']:f for f in fdoc['findings']}
 check(len(findings)==4 and fdoc['research_only'] and not fdoc['canonical_review_state_assigned'],'Finding scope')
 for f in findings.values():check(set(f['anchor_ids'])<=set(anchors) and bool(f['qualification']) and f['assertion_type'] in ['declared','observed'],'Finding evidence')
 d=read(HERE/'decisions.json')
 for r in [d['authority_ref'],d['prior_packet_ref']]+d['document_refs']:pin(r)
 check(d['approval_actor']=='assistant_acting_under_delegated_authority' and not d['individual_user_review'] and not d['independent_review'],'Decision attribution')
 check({r['finding_id'] for r in d['rows']}==set(findings),'Acceptance coverage')
 for r in d['rows']:check(r['status']=='accepted_bounded_research' and r['scope']==findings[r['finding_id']]['qualification'],'Acceptance scope')
 prior=read(HERE.parent/'aasb-abs-basford-comparison.2026-11-03/decisions.json')
 check(d['retained_holds']==prior['retained_holds'] and len(d['retained_holds'])==11 and not d['holds_released'],'Hold preservation')
 check(not d['policy_adopted'] and not d['catalogue_or_canonical_application'] and not d['canonical_ids_allocated'] and d['denied_routes_retried']==d['uploads']==d['external_communications']==0,'Application/external boundaries')
 policy=read(ROOT/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')
 check(not policy['readiness']['policy_adopted'] and len(policy['release_gates'])==7 and all(g['status']=='not_satisfied_by_this_draft' for g in policy['release_gates']),'Policy gates')
 sl=read(HERE/'search-log.json');check(sl['access_events'][0]['outcome']=='HTTP403 denied' and sl['access_events'][0]['retries']==sl['access_events'][0]['alternate_routes']==0,'Denied candidate boundary')
 n=read(HERE/'next-step.json');check(n['status']=='bounded_research_complete' and n['not_started'] and not n['application_authorized'] and n['holds_unchanged'],'Next-step scope')
 for link in re.findall(r'\]\(([^)]+)\)',(HERE/'README.md').read_text()):
  if not link.startswith('https://') and link!='verification.json':check((HERE/link).is_file(),'Broken report link')
 receipt=HERE/'verification.json'
 if receipt.exists():
  pins=read(receipt)['packet_files'];check({r['path'] for r in pins}=={str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p!=receipt},'Packet inventory')
  for r in pins:pin(r)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':warnings,'protected_files_checked':len(base),'source_hashes_checked':inputs,'pdf_page_counts_checked':pdfs,'fresh_text_derivations_checked':derivations,'targeted_page_checks':pagechecks,'reviewed_image_hashes':images,'accepted_bounded_findings':4,'retained_holds':d['retained_holds'],'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_production_code_queue_or_hold_changes':False,'limits':['Temporary source inputs are not governed archives','Selected visual review only; no signature authentication or independent substantive review','No full validity, compliance, present-status or actual-trading finding','Protected inventory is not a live-database audit']}
if __name__=='__main__':
 result=validate();print(json.dumps(result,indent=2));raise SystemExit(0 if result['ok'] else 1)
