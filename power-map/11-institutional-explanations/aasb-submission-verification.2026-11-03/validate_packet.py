"""Read-only integrity and provenance checks; originals remain unmatched."""
import hashlib,json,re,subprocess
from html.parser import HTMLParser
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
  if not p.exists():warnings.append('Temporary input absent: '+str(p));return 0
  check(sha(p)==r['sha256'] and p.stat().st_size==r['bytes'],'Input drift '+str(p));return 1
 base=read(HERE/'preservation-baseline.json')['files']
 check(len(base)==len({r['path'] for r in base})==904,'Protected inventory')
 for r in base:pin(r)
 src=read(HERE/'sources.json');sources={s['id']:s for s in src['sources']};texts={};inputs=pdfs=0
 for s in sources.values():
  check(s['retrieved_at'] is None and not s['governed_archive'],'Provenance scope')
  for r in s['inputs']:inputs+=tmp(r)
  if s['kind']=='pdf':
   pdf=Path(s['pdf_path']);txt=Path(s['text_path'])
   if txt.exists():texts[s['id']]=txt.read_text().split('\f')
   if pdf.exists():
    info=subprocess.run(['/opt/homebrew/bin/pdfinfo',str(pdf)],capture_output=True,text=True,check=True).stdout
    m=re.search(r'^Pages:\s+(\d+)',info,re.M);check(m and int(m.group(1))==s['pages'],'Page count')
    if txt.exists():check(subprocess.run(['/opt/homebrew/bin/pdftotext','-layout',str(pdf),'-'],capture_output=True,text=True,check=True).stdout==txt.read_text(),'Text derivation')
    pdfs+=1
 anchors=[('SV-S2',1,['12 July 2024']),('SV-S2',2,['4.1.8','SMCs 1–8','Board only']),('SV-S3',9,['40','34','35','comment letters 1, 9, 20','comment letters 4, 20']),('SV-S3',10,['45','44','comment letters 6, 21','comment letters 6, 37'])];checks=0
 for sid,n,frag in anchors:
  if sid in texts:
   s=' '.join(texts[sid][n-1].split());check(all(x in s for x in frag),'Anchor '+sid+' '+str(n));checks+=1
 class Tables(HTMLParser):
  def __init__(self):super().__init__();self.tables=[];self.depth=0;self.buf=[]
  def handle_starttag(self,t,a):
   if t=='table':self.depth+=1
  def handle_endtag(self,t):
   if t=='table':
    self.depth-=1
    if self.depth==0:self.tables.append(' '.join(self.buf));self.buf=[]
  def handle_data(self,d):
   if self.depth:self.buf.append(d)
 idx=Path(sources['SV-S1']['inputs'][0]['path']);index_checked=False
 if idx.exists():
  parser=Tables();parser.feed(idx.read_text());rows=[t for t in parser.tables if 'Submission received from:' in t]
  check(len(rows)==1,'Submission table')
  if rows:check('ABS' in rows[0] and 'Basford Consulting' in rows[0] and 'Confidential' in rows[0] and not re.search(r'\b(?:6|20)\b',rows[0]),'Inspected table explicit-number assumption')
  index_checked=True
 visual=read(HERE/'visual-review.json');images=sum(tmp(r) for r in visual['images']);check(len(visual['images'])==3 and not visual['independent_review'],'Visual scope')
 comp=read(HERE/'comparison-status.json');check(comp['matched_originals']==comp['original_comparisons_completed']==0 and comp['support_opposition_is_not_causation'],'False completion')
 check({r['staff_letter_number'] for r in comp['checks']}=={20,6},'Target scope')
 for r in comp['checks']:
  check(r['verification_status']=='unresolved_number_to_original_mapping' and all(r[k] is None for k in ['identified_original_url','identified_author','original_document_date','original_passage']),'Unfounded attribution')
 d=read(HERE/'decisions.json')
 for r in [d['authority_ref'],d['prior_packet_ref']]+d['document_refs']:pin(r)
 check(d['approval_actor']=='assistant_acting_under_delegated_authority' and not d['individual_user_review'] and not d['independent_review'],'Delegation attribution')
 check({r['finding_id']:r['status'] for r in d['rows']}=={'SV-F1':'accepted_bounded_research','SV-C20':'unresolved_not_accepted','SV-C6':'unresolved_not_accepted'},'Decision scope')
 prior=read(HERE.parent/'aasb-anzsic-board-decision.2026-11-03/decisions.json')
 check(d['retained_holds']==prior['retained_holds'] and len(d['retained_holds'])==11 and not d['holds_released'],'Hold drift')
 check(not d['policy_adopted'] and not d['catalogue_or_canonical_application'] and not d['canonical_ids_allocated'],'Application scope')
 check(d['blocked_routes_requested']==d['uploads']==d['external_communications']==0,'External scope')
 policy=read(ROOT/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')
 check(not policy['readiness']['policy_adopted'] and len(policy['release_gates'])==7 and all(g['status']=='not_satisfied_by_this_draft' for g in policy['release_gates']),'Policy gates')
 nxt=read(HERE/'next-step.json');check(nxt['not_started'] and not nxt['application_authorized'] and not nxt['external_outreach_authorized'],'Next task scope')
 for link in re.findall(r'\]\(([^)]+)\)',(HERE/'README.md').read_text()):
  if not link.startswith('https://') and link!='verification.json':check((HERE/link).is_file(),'Broken link')
 receipt=HERE/'verification.json'
 if receipt.exists():
  pins=read(receipt)['packet_files'];check({r['path'] for r in pins}=={str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p!=receipt},'Packet inventory')
  for r in pins:pin(r)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':warnings,'protected_files_checked':len(base),'temporary_evidence_hashes_checked':inputs,'pdf_page_counts_and_derivations':pdfs,'targeted_page_checks':checks,'html_submission_table_checked':index_checked,'reviewed_image_hashes':images,'accepted_provenance_findings':1,'unresolved_original_comparisons':2,'originals_matched':0,'causal_influence_established':False,'retained_holds':d['retained_holds'],'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_production_code_queue_or_hold_changes':False,'limits':['Integrity PASS does not complete original comparison','No independent review or exhaustive public-source search','Temporary source copies are not governed archives']}
if __name__=='__main__':
 r=validate();print(json.dumps(r,indent=2));raise SystemExit(0 if r['ok'] else 1)
