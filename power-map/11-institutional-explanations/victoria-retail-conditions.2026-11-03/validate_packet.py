"""Read-only validation of bounded historical standard-conditions research."""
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
  p=ROOT/r['path'];check(p.is_file() and sha(p)==r['sha256'],'Hash drift '+r['path'])
 def temporary(r):
  p=Path(r['path'])
  if not p.exists():warnings.append('Temporary input missing; not checked: '+str(p));return 0
  check(sha(p)==r['sha256'] and p.stat().st_size==r['bytes'],'Temporary drift '+str(p));return 1
 base=read(HERE/'preservation-baseline.json')['files'];check(len(base)==len({r['path'] for r in base})==938,'Protected inventory')
 for r in base:pin(r)
 source_doc=read(HERE/'sources.json');sources={s['id']:s for s in source_doc['sources']};texts={};inputs=pdfs=derivations=0
 check(len(sources)==7,'Source inventory')
 old_sources={s['id']:s for s in read(HERE.parent/'victoria-retail-licence.2026-11-03/sources.json')['sources']}
 for s in sources.values():
  check(s['retrieved_at'] is None and s['observed_on']=='2026-11-03' and not s['governed_archive'],'Provenance')
  for r in s['inputs']:inputs+=temporary(r)
  if 'inherited_source_id' in s:check(s['inputs']==old_sources[s['inherited_source_id']]['inputs'],'Inherited source identity')
  if s['kind']!='official_pdf':continue
  pdf=Path(s['pdf_path']);txt=Path(s['text_path'])
  if txt.exists():texts[s['id']]=txt.read_text().split('\f')
  if pdf.exists():
   info=subprocess.run(['/opt/homebrew/bin/pdfinfo',str(pdf)],capture_output=True,text=True,check=True).stdout
   m=re.search(r'^Pages:\s+(\d+)',info,re.M);check(m and int(m.group(1))==s['pages'],'Page count '+s['id']);pdfs+=1
   if txt.exists():
    fresh=subprocess.run(['/opt/homebrew/bin/pdftotext','-layout',str(pdf),'-'],capture_output=True,text=True,check=True).stdout
    check(fresh==txt.read_text(),'Text derivation '+s['id']);derivations+=1
 anchors={a['id']:a for a in read(HERE/'passage-anchors.json')['anchors']};check(len(anchors)==17,'Anchor inventory');checks=0
 for a in anchors.values():
  check(a['source_id'] in sources and 1<=a['page']<=sources[a['source_id']]['pages'] and bool(a['limit']),'Anchor metadata')
  if a['source_id'] in texts:
   text=' '.join(texts[a['source_id']][a['page']-1].split());check(all(f in text for f in a['check_fragments']),'Anchor content '+a['id']);checks+=1
 review=Path(sources['VC-S5']['inputs'][0]['path'])
 if review.exists():
  html=review.read_text();check(all(sources[s]['url'] in html for s in ['VC-S1','VC-S2']) and '12 September 2022' in html and '22 June 2022' in html,'Official final-document linkage')
 visual=read(HERE/'visual-review.json');images=sum(temporary(r) for r in visual['images']);check(len(visual['images'])==6 and not visual['independent_review'],'Visual scope')
 for sid,s in sources.items():check([r['page'] for r in visual['images'] if r['source_id']==sid]==s.get('visual_pages',[]),'Visual inventory '+sid)
 fdoc=read(HERE/'findings.json');findings={f['id']:f for f in fdoc['findings']};check(len(findings)==3 and fdoc['research_only'] and not fdoc['canonical_review_state_assigned'],'Finding scope')
 for f in findings.values():check(set(f['anchor_ids'])<=set(anchors) and bool(f['qualification']),'Finding evidence')
 check(findings['VC-F2']['type']=='qualified_research_inference','Inference attribution')
 cm=read(HERE/'conditions-map.json');check(len(cm['rows'])==7 and cm['source_id']=='VC-S1','Conditions scope')
 for r in cm['rows']:check(set(r['anchor_ids'])<=set(anchors) and bool(r['limit']),'Conditional map anchors')
 d=read(HERE/'decisions.json')
 for r in [d['authority_ref'],d['prior_packet_ref']]+d['document_refs']:pin(r)
 check(d['approval_actor']=='assistant_acting_under_delegated_authority' and not d['individual_user_review'] and not d['independent_review'],'Decision attribution')
 check({r['finding_id'] for r in d['rows']}==set(findings),'Decision coverage')
 for r in d['rows']:check(r['status']=='accepted_bounded_research' and r['scope']==findings[r['finding_id']]['qualification'],'Acceptance scope')
 prior=read(HERE.parent/'victoria-retail-licence.2026-11-03/decisions.json')
 check(d['retained_holds']==prior['retained_holds'] and len(d['retained_holds'])==11 and not d['holds_released'],'Holds')
 check(not d['policy_adopted'] and not d['catalogue_or_canonical_application'] and not d['canonical_ids_allocated'] and d['denied_routes_retried']==d['uploads']==d['external_communications']==0,'Action boundaries')
 policy=read(ROOT/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');check(not policy['readiness']['policy_adopted'] and len(policy['release_gates'])==7 and all(g['status']=='not_satisfied_by_this_draft' for g in policy['release_gates']),'Policy gates')
 sl=read(HERE/'search-log.json');check(sl['denied_sources_requested']==0 and not sl['sa_water_403_retried'],'Denied source boundary')
 n=read(HERE/'next-step.json');check(n['status']=='bounded_historical_conditions_review_complete' and n['applicable_version_established_for_research'] and not n['formal_date_conflict_resolved'] and not n['current_compliance_established'] and not n['further_work_started'] and not n['application_authorized'] and n['holds_unchanged'],'Completion scope')
 check(n['approval_date_in_original']<'2022-07-12'<n['general_effective_date']<n['event_date'] and n['applies_to_TEVA_from_grant']==n['event_date']=='2024-04-17','Temporal distinction')
 for link in re.findall(r'\]\(([^)]+)\)',(HERE/'README.md').read_text()):
  if link.startswith('https://'):check(' ' not in link,'Malformed source link')
  elif link!='verification.json':check((HERE/link).is_file(),'Broken local link')
 receipt=HERE/'verification.json'
 if receipt.exists():
  pins=read(receipt)['packet_files'];check({r['path'] for r in pins}=={str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p!=receipt},'Packet inventory')
  for r in pins:pin(r)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':warnings,'protected_files_checked':len(base),'source_hashes_checked':inputs,'pdf_page_counts_checked':pdfs,'fresh_text_derivations_checked':derivations,'targeted_page_checks':checks,'reviewed_image_hashes':images,'accepted_bounded_findings':3,'retained_holds':d['retained_holds'],'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_production_code_queue_or_hold_changes':False,'limits':['Version conclusion qualified; formal licence approval-date discrepancy remains','No actual compliance, directions, trading or complete legal-effect finding','Temporary inputs not governed archives; selected visual review only','Protected inventory not a live-database audit; no independent substantive review']}
if __name__=='__main__':
 result=validate();print(json.dumps(result,indent=2));raise SystemExit(0 if result['ok'] else 1)
