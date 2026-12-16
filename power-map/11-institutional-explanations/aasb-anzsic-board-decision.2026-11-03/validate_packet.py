"""Read-only evidence integrity checks; does not prove causal influence."""
from pathlib import Path
import hashlib,json,re,subprocess
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def read(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def validate():
 errors=[]; warnings=[]
 def check(ok,msg):
  if not ok: errors.append(msg)
 def pin(r):
  p=ROOT/r['path']; check(p.is_file() and sha(p)==r['sha256'],'Hash drift: '+r['path'])
 def temporary(r):
  p=Path(r['path'])
  if not p.exists(): warnings.append('Temporary input absent, not rechecked: '+str(p)); return False
  check(sha(p)==r['sha256'] and p.stat().st_size==r['bytes'],'Temporary input drift: '+str(p));return True
 base=read(HERE/'preservation-baseline.json')['files']
 check(len(base)==len({r['path'] for r in base})==893,'Protected inventory')
 for r in base: pin(r)
 sd=read(HERE/'sources.json'); sources={s['id']:s for s in sd['sources']}; texts={}; inputs=0; pdfs=0
 check(len(sources)==3 and sd['blocked_requests']==0,'Source/access scope')
 for s in sources.values():
  check(s['retrieved_at'] is None and not s['governed_archive'],'Invented provenance')
  for r in s['inputs']: inputs+=temporary(r)
  pdf=Path(s['pdf_path']); txt=Path(s['text_path'])
  if txt.exists(): texts[s['id']]=txt.read_text().split('\f')
  if pdf.exists():
   info=subprocess.run(['/opt/homebrew/bin/pdfinfo',str(pdf)],capture_output=True,text=True,check=True).stdout
   m=re.search(r'^Pages:\s+(\d+)',info,re.M);check(m and int(m.group(1))==s['pages'],'PDF page count')
   if txt.exists():
    deriv=subprocess.run(['/opt/homebrew/bin/pdftotext','-layout',str(pdf),'-'],capture_output=True,text=True,check=True).stdout
    check(deriv==txt.read_text(),'PDF text derivation')
   pdfs+=1
 inputs+=temporary(sd['directory']['input'])
 anchors=[('BD-S1',1,['19 July 2024','206']),('BD-S1',2,['Agenda Item 4']),('BD-S1',3,['(c)','ANZSIC','(SMC 5)','would not prevent','not requiring','separate projects']),('BD-S1',5,['26','August 2024']),('BD-S2',1,['12 July 2024','4.1.4']),('BD-S2',2,['4','recommend the Board omit']),('BD-S2',8,['SMC 5','53 comment','86 survey','SMC 4','staff applied judgement']),('BD-S2',9,['34','35','comment letters 1, 9, 20','comment letters 4, 20']),('BD-S2',10,['44','45','comment letters 6, 21','comment letters 6, 37']),('BD-S2',11,['49','50','not freely','geographical focus','classification tool','Q2.']),('BD-S2',20,['Appendix B','IFRS S2','Requirements in IFRS S1','Aus28.1','Aus32.1','Aus37.1']),('BD-S2',21,['B67.1','ANZSIC']),('BD-S3',1,['Staff Paper','13 September 2024']),('BD-S3',9,['Staff analysis','SMC 5','4.1.4','mixed','publicly available data','economic'])]
 count=0
 for sid,n,frags in anchors:
  if sid in texts:
   text=' '.join(texts[sid][n-1].split())
   check(all(f in text for f in frags),'Anchor mismatch '+sid+' p'+str(n));count+=1
 visual=read(HERE/'visual-review.json');images=0
 check(not visual['independent_review'],'Review attribution')
 for r in visual['images']:
  check(r['page'] in sources[r['source_id']]['visual_pages'],'Visual locator');images+=temporary(r)
 check(len(visual['images'])==8,'Visual scope')
 fdoc=read(HERE/'findings.json');findings={f['id']:f for f in fdoc['findings']}
 check(len(findings)==3 and fdoc['submissions_independently_reviewed']==0 and not fdoc['stakeholder_influence_established'],'Research scope')
 for f in findings.values():
  check(bool(f['qualification']),'Unqualified finding')
  for a in f['anchors']: check(a['source_id'] in sources and all(1<=p<=sources[a['source_id']]['pages'] for p in a['pages']),'Finding locator')
 cm=read(HERE/'clause-map.json')
 check(cm['mapping_actor']=='assistant' and {r['comparison_id'] for r in cm['rows']}=={'IC-C1','IC-C2','IC-C3'} and len(cm['anomalies'])==2 and not cm['complete_editorial_history'],'Mapping scope')
 d=read(HERE/'decisions.json')
 for r in [d['authority_ref'],d['prior_packet_ref']]+d['document_refs']: pin(r)
 check(d['approval_actor']=='assistant_acting_under_delegated_authority' and not d['individual_user_review'] and not d['independent_review'],'Delegation attribution')
 check({r['finding_id'] for r in d['rows']}==set(findings),'Decision coverage')
 for r in d['rows']: check(r['status']=='accepted_bounded_research' and r['scope']==findings[r['finding_id']]['qualification'],'Acceptance scope')
 prior=read(HERE.parent/'aasb-industry-comparison.2026-11-03/decisions.json')
 check(d['retained_holds']==prior['retained_holds'] and len(d['retained_holds'])==11 and not d['holds_released'],'Hold drift')
 check(not d['policy_adopted'] and not d['catalogue_or_canonical_application'] and not d['canonical_ids_allocated'],'Application scope')
 check(d['blocked_routes_requested']==d['uploads']==d['external_communications']==0,'External scope')
 policy=read(ROOT/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')
 check(not policy['readiness']['policy_adopted'] and len(policy['release_gates'])==7 and all(g['status']=='not_satisfied_by_this_draft' for g in policy['release_gates']),'Policy gate drift')
 nxt=read(HERE/'next-step.json');check(nxt['not_started'] and not nxt['application_authorized'],'Next task scope')
 check(not read(HERE/'search-log.json')['blocked_chains_reopened'],'Blocked chain scope')
 for target in re.findall(r'\]\(([^)]+)\)',(HERE/'README.md').read_text()):
  if not target.startswith('https://') and target!='verification.json': check((HERE/target).is_file(),'Broken local link')
 receipt=HERE/'verification.json'
 if receipt.exists():
  pins=read(receipt)['packet_files']
  check({r['path'] for r in pins}=={str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p!=receipt},'Packet inventory drift')
  for r in pins: pin(r)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':warnings,'protected_files_checked':len(base),'source_pdf_records':len(sources),'temporary_source_hashes_checked':inputs,'pdf_page_counts_and_text_derivations_checked':pdfs,'targeted_page_anchor_checks':count,'reviewed_image_hashes_checked':images,'accepted_findings':len(findings),'retained_holds':d['retained_holds'],'policy_adopted':False,'policy_release_gates_unsatisfied':7,'stakeholder_causal_influence_established':False,'canonical_catalogue_schema_production_code_queue_or_hold_changes':False,'limits':['No independent substantive review, complete drafting history or individual submission coding','Temporary sources/images are not governed archives; absent inputs yield warnings','Protected inventory is not a live-database or whole-disk audit']}
if __name__=='__main__':
 r=validate();print(json.dumps(r,indent=2));raise SystemExit(0 if r['ok'] else 1)
