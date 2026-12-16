"""Read-only verification of a bounded named-source comparison."""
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
 def tmp(r):
  p=Path(r['path'])
  if not p.exists():warnings.append('Temporary input absent, not checked: '+str(p));return 0
  check(sha(p)==r['sha256'] and p.stat().st_size==r['bytes'],'Temporary drift '+str(p));return 1
 base=read(HERE/'preservation-baseline.json')['files'];check(len(base)==len({r['path'] for r in base})==914,'Protected inventory')
 for r in base:pin(r)
 src=read(HERE/'sources.json');sources={s['id']:s for s in src['sources']};texts={};inputs=pdfs=derivations=0
 for s in sources.values():
  check(s['retrieved_at'] is None and not s['governed_archive'],'Provenance promotion')
  for r in s['inputs']:inputs+=tmp(r)
  pdf=Path(s['pdf_path']);txt=Path(s['text_path'])
  if txt.exists():texts[s['id']]=txt.read_text().split('\f')
  if pdf.exists():
   info=subprocess.run(['/opt/homebrew/bin/pdfinfo',str(pdf)],capture_output=True,text=True,check=True).stdout
   m=re.search(r'^Pages:\s+(\d+)',info,re.M);check(m and int(m.group(1))==s['pages'],'Page count');pdfs+=1
   if txt.exists() and s['id']!='NB-S1':
    derived=subprocess.run(['/opt/homebrew/bin/pdftotext','-layout',str(pdf),'-'],capture_output=True,text=True,check=True).stdout
    check(derived==txt.read_text(),'Text derivation');derivations+=1
 inputs+=tmp(src['identity_index']['inputs'][0])
 old=read(HERE.parent/'aasb-submission-verification.2026-11-03/search-log.json')['incidental_sources_not_used_to_match'][0]['inputs']
 check(sources['NB-S1']['inputs']==old,'ABS prior input identity')
 check(sources['NB-S1']['document_date'] is None and sources['NB-S2']['document_date']=='2024-03-01','Date qualification')
 for sid in ['NB-S1','NB-S2']:check(sources[sid]['staff_letter_number'] is None and sources[sid]['receipt_date'] is None,'Number/date inference')
 pagechecks=[('NB-S1',1,['ABS response','blue text']),('NB-S1',3,['Yes. ABS','US-centric','ANZSIC','ABS will always support']),('NB-S1',4,['already report to the ABS based on ANZSIC','do not obscure or conﬂict','provider burden']),('NB-S2',1,['1 March 2024','Basford Consulting Pty Ltd']),('NB-S2',3,['Wayne Basford','Managing Director']),('NB-S2',5,['Question 5','We disagree','SASB Standards','ANZSIC']),('NB-S2',6,['if not why-not','Question 6','Yes. Noting']),('NB-S3',3,['ANZSIC','would not prevent','not requiring']),('NB-S4',8,['mixed support','SMC 5']),('NB-S5',9,['Staff analysis','mixed','publicly available data'])];checks=0
 for sid,n,frags in pagechecks:
  if sid in texts:
   text=' '.join(texts[sid][n-1].split());check(all(f in text for f in frags),'Anchor '+sid+' p'+str(n));checks+=1
 idx=Path(src['identity_index']['inputs'][0]['path'])
 if idx.exists():
  html=idx.read_text();check('/media/yvkj1hku/edsr1_abs.pdf' in html and '>ABS<' in html and '/media/2thi4j1y/edsr1_basfordconsulting.pdf' in html and 'Basford Consulting' in html,'Official identity links')
 ad=read(HERE/'passage-anchors.json');anchors={a['id']:a for a in ad['anchors']};check(len(anchors)==8,'Anchor inventory')
 for a in anchors.values():check(a['source_id'] in sources and all(1<=p<=sources[a['source_id']]['pages'] for p in a['pages']) and bool(a['limit']),'Locator/qualification')
 visual=read(HERE/'visual-review.json');images=sum(tmp(r) for r in visual['images']);check(len(visual['images'])==8 and not visual['independent_review'],'Visual scope')
 for sid in ['NB-S1','NB-S2']:check([r['page'] for r in visual['images'] if r['source_id']==sid]==sources[sid]['visual_pages'],'Visual page inventory')
 fd=read(HERE/'findings.json');findings={f['id']:f for f in fd['findings']};check(len(findings)==3 and fd['named_originals_reviewed']==2 and not fd['numbered_letters_20_and_6_resolved'] and not fd['causal_influence_established'],'Finding scope')
 for f in findings.values():check(set(f['anchor_ids'])<=set(anchors) and bool(f['qualification']),'Finding anchors')
 d=read(HERE/'decisions.json')
 for r in [d['authority_ref'],d['prior_packet_ref']]+d['document_refs']:pin(r)
 check(d['approval_actor']=='assistant_acting_under_delegated_authority' and not d['individual_user_review'] and not d['independent_review'],'Attribution')
 check({r['finding_id'] for r in d['rows']}==set(findings),'Decision coverage')
 for r in d['rows']:check(r['status']=='accepted_bounded_research' and r['scope']==findings[r['finding_id']]['qualification'],'Acceptance scope')
 prior=read(HERE.parent/'aasb-submission-verification.2026-11-03/decisions.json');check(d['retained_holds']==prior['retained_holds'] and len(d['retained_holds'])==11 and not d['holds_released'],'Hold drift')
 check([r['status'] for r in prior['rows'] if r['finding_id'] in ['SV-C20','SV-C6']]==['unresolved_not_accepted']*2,'Numbered task drift')
 check(not d['policy_adopted'] and not d['catalogue_or_canonical_application'] and not d['canonical_ids_allocated'] and d['blocked_routes_requested']==d['uploads']==d['external_communications']==0,'Application/external scope')
 policy=read(ROOT/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');check(not policy['readiness']['policy_adopted'] and len(policy['release_gates'])==7 and all(g['status']=='not_satisfied_by_this_draft' for g in policy['release_gates']),'Policy gates')
 c=read(HERE/'completion.json');check(c['status']=='bounded_named_comparison_complete_stop' and not c['further_work_started'] and not c['application_authorized'],'Completion scope')
 for link in re.findall(r'\]\(([^)]+)\)',(HERE/'README.md').read_text()):
  if not link.startswith('https://') and link!='verification.json':check((HERE/link).is_file(),'Broken local link')
 receipt=HERE/'verification.json'
 if receipt.exists():
  pins=read(receipt)['packet_files'];check({r['path'] for r in pins}=={str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p!=receipt},'Packet inventory')
  for r in pins:pin(r)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':warnings,'protected_files_checked':len(base),'source_hashes_checked':inputs,'pdf_page_counts_checked':pdfs,'fresh_text_derivations_checked':derivations,'abs_existing_text_prior_hash_verified':True,'targeted_page_checks':checks,'reviewed_image_hashes':images,'accepted_findings':3,'named_originals_reviewed':2,'numbered_originals_resolved':0,'causal_influence_established':False,'retained_holds':d['retained_holds'],'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_production_code_queue_or_hold_changes':False,'limits':['ABS date unestablished and extraction has glyph loss; selected visuals used','ABS existing extraction verified against prior hash; no fresh extraction attempted','No independent substantive review, causal attribution or aggregate-consensus verification','Temporary inputs are not governed archives; protected inventory not a live-database audit']}
if __name__=='__main__':
 r=validate();print(json.dumps(r,indent=2));raise SystemExit(0 if r['ok'] else 1)
