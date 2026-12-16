"""Read-only source, temporal and protected-state validation."""
import hashlib,json,re,subprocess
from pathlib import Path
from datetime import date,timedelta
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clean(p):
 lines=[]
 for l in p.read_text().splitlines():
  if 'Compilation No.' in l or 'Authorised Version' in l:continue
  if re.match(r'^\s*(\d+\s+)?Competition and Consumer (Act|Regulations) 2010\s*\d*\s*$',l):continue
  lines.append(l)
 return '\n'.join(lines)
def block(t,start,end):
 m=re.search(start,t,re.M)
 if not m:raise ValueError('Missing start '+start)
 z=re.search(end,t[m.end():],re.M)
 if not z:raise ValueError('Missing end '+end)
 return ' '.join(t[m.start():m.end()+z.start()].split())
def validate():
 errors=[];warnings=[]
 def check(ok,msg):
  if not ok:errors.append(msg)
 def pin(r):
  p=ROOT/r['path'];check(p.is_file() and sha(p)==r['sha256'],'Hash drift '+r['path'])
 def tmp(r):
  p=Path(r['path'])
  if not p.exists():warnings.append('Temporary input missing; not checked: '+str(p));return 0
  check(sha(p)==r['sha256'] and p.stat().st_size==r['bytes'],'Temporary drift '+str(p));return 1
 base=read(HERE/'preservation-baseline.json')['files'];check(len(base)==len({r['path'] for r in base})==962,'Protected inventory')
 for r in base:pin(r)
 sources={s['id']:s for s in read(HERE/'sources.json')['sources']};check(len(sources)==8,'Source inventory');texts={};hashes=pdfs=derivations=metadata=0
 for s in sources.values():
  check(s['retrieved_at'] is None and s['observed_on']=='2026-11-03' and not s['governed_archive'],'Provenance')
  for r in s['inputs']:hashes+=tmp(r)
  if s['kind']!='official_pdf':continue
  pdf=Path(s['pdf_path']);txt=Path(s['text_path'])
  if txt.exists():texts[s['id']]=txt.read_text().split('\f')
  if pdf.exists():
   info=subprocess.run(['/opt/homebrew/bin/pdfinfo',str(pdf)],capture_output=True,text=True,check=True).stdout
   m=re.search(r'^Pages:\s+(\d+)',info,re.M);check(m and int(m.group(1))==s['pages'],'Page count '+s['id']);pdfs+=1
   if txt.exists():
    derived=subprocess.run(['/opt/homebrew/bin/pdftotext','-layout',str(pdf),'-'],capture_output=True,text=True,check=True).stdout
    check(derived==txt.read_text(),'Text derivation '+s['id']);derivations+=1
  check(s['effective_from']<=s['effective_to_inclusive'],'Version range')
  for day in (['2016-06-16'] if s['id'] in ['VS-S1','VS-S3'] else ['2016-07-07','2016-07-08']):check(s['effective_from']<=day<=s['effective_to_inclusive'],'Event outside source version')
 for s in sources.values():
  if s['kind']=='official_pdf':continue
  t=sources[s['pdf_source_id']];html=Path(s['inputs'][0]['path']);dl=Path(s['inputs'][1]['path'])
  if html.exists() and dl.exists():
   h=html.read_text();check(t['register_id'] in h and 'C'+str(t['compilation']) in h and s['effective_label_start'] in h and s['effective_label_end'] in h,'Register version label '+s['id']);check(t['url'] in dl.read_text(),'Download linkage '+s['id']);metadata+=1
 check(sources['VS-S4']['registered_on']=='2016-07-12' and sources['VS-S4']['effective_from']=='2016-07-01','Registration/effect distinction')
 anchors={a['id']:a for a in read(HERE/'passage-anchors.json')['anchors']};check(len(anchors)==16,'Anchor inventory');checks=0
 for a in anchors.values():
  check(a['source_id'] in sources and 1<=a['page']<=sources[a['source_id']]['pages'] and bool(a['limit']),'Anchor metadata')
  if a['source_id'] in texts:
   t=' '.join(texts[a['source_id']][a['page']-1].split());check(all(f in t for f in a['check_fragments']),'Anchor content '+a['id']);checks+=1
 comparison=read(HERE/'temporal-comparison.json');check({r['provision'] for r in comparison['rows']}=={'88','90','91','101','102','reg20'},'Comparison scope');comparisons=0
 for r in comparison['rows']:
  paths=[Path(sources[r[k]]['text_path']) for k in ['left_source','right_source']]
  if all(p.exists() for p in paths):
   x,y=[block(clean(p),r['start_pattern'],r['end_pattern']) for p in paths]
   check(x==y and r['normalised_text_equal'] and len(x)==r['normalised_characters'] and hashlib.sha256(x.encode()).hexdigest()==r['left_sha256'] and hashlib.sha256(y.encode()).hexdigest()==r['right_sha256'],'Comparison '+r['provision']);comparisons+=1
 visual=read(HERE/'visual-review.json');images=sum(tmp(r) for r in visual['images']);check(len(visual['images'])==11 and not visual['independent_review'],'Visual scope')
 for sid in ['VS-S1','VS-S2','VS-S3','VS-S4']:check([r['page'] for r in visual['images'] if r['source_id']==sid]==sources[sid]['visual_pages'],'Visual inventory')
 fd=read(HERE/'findings.json');findings={f['id']:f for f in fd['findings']};check(len(findings)==3 and fd['research_only'] and not fd['canonical_review_state_assigned'],'Finding scope')
 for f in findings.values():check(set(f['anchor_ids'])<=set(anchors) and bool(f['qualification']),'Finding anchors')
 d=read(HERE/'decisions.json')
 for r in [d['authority_ref'],d['prior_packet_ref']]+d['document_refs']:pin(r)
 check(d['approval_actor']=='assistant_acting_under_delegated_authority' and not d['individual_user_review'] and not d['independent_review'],'Attribution')
 check({r['finding_id'] for r in d['rows']}==set(findings),'Decision coverage')
 for r in d['rows']:check(r['status']=='accepted_bounded_research' and r['scope']==findings[r['finding_id']]['qualification'],'Acceptance scope')
 old=read(HERE.parent/'vff-collective-bargaining.2026-11-03/decisions.json');check(d['retained_holds']==old['retained_holds'] and len(d['retained_holds'])==11 and not d['holds_released'],'Holds')
 check(not d['policy_adopted'] and not d['catalogue_or_canonical_application'] and not d['canonical_ids_allocated'] and d['denied_routes_retried']==d['uploads']==d['external_communications']==0,'Action boundaries')
 policy=read(ROOT/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');check(not policy['readiness']['policy_adopted'] and len(policy['release_gates'])==7 and all(g['status']=='not_satisfied_by_this_draft' for g in policy['release_gates']),'Policy gates')
 log=read(HERE/'search-log.json');check(log['blocked_sources_requested']==log['denied_requests_this_task']==0 and log['no_outreach_upload_publication'],'Source boundary')
 n=read(HERE/'next-step.json');check(n['status']=='bounded_historical_statutory_framework_verified' and not n['further_work_started'] and not n['application_authorized'] and n['holds_unchanged'],'Completion scope')
 check(date.fromisoformat(n['determination_date'])+timedelta(days=21)==date.fromisoformat(n['ordinary_21_day_endpoint']) and date.fromisoformat(n['ordinary_21_day_endpoint'])+timedelta(days=1)==date.fromisoformat(n['following_day']),'Date arithmetic')
 for l in re.findall(r'\]\(([^)]+)\)',(HERE/'README.md').read_text()):
  if l.startswith('https://'):check(' ' not in l,'Malformed source link')
  elif l!='verification.json':check((HERE/l).is_file(),'Broken report link')
 receipt=HERE/'verification.json'
 if receipt.exists():
  pins=read(receipt)['packet_files'];check({r['path'] for r in pins}=={str(p.relative_to(ROOT)) for p in HERE.iterdir() if p.is_file() and p!=receipt},'Packet inventory')
  for r in pins:pin(r)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':warnings,'protected_files_checked':len(base),'source_hashes_checked':hashes,'pdf_page_counts_checked':pdfs,'fresh_text_derivations_checked':derivations,'register_version_linkage_checks':metadata,'targeted_page_checks':checks,'cross_edition_section_comparisons':comparisons,'reviewed_image_hashes':images,'accepted_bounded_findings':3,'retained_holds':d['retained_holds'],'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_production_code_queue_or_hold_changes':False,'limits':['Selected statutory framework, not comprehensive legal-validity audit','No actual Tribunal application/outcome, commencement or bargaining finding','ACCC source byte/visual gaps remain; no denied target retried','Temporary legislative inputs not governed archives; no independent substantive review','Protected inventory not live-database audit']}
if __name__=='__main__':
 result=validate();print(json.dumps(result,indent=2));raise SystemExit(0 if result['ok'] else 1)
