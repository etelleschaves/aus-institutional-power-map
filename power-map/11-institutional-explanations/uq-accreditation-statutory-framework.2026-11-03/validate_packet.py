"""Read-only selected statutory evidence and preservation checks."""
from pathlib import Path
import hashlib,json,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def cleaned(t):
 lines=[]
 for l in '\f'.join(t.split('\f')[90:]).splitlines():
  s=l.strip()
  if not s or s=='Schedule' or s=='Health Practitioner Regulation National Law Act 2009' or s=='Authorised by the Parliamentary Counsel' or s.startswith('Current as at ') or re.match(r'^Page \d+\s+Current as at ',s):continue
  lines.append(l)
 return '\n'.join(lines)
def block(t,n):
 pattern=rf'^{n}\s+(?:Accreditation authority to be decided|National Agency may enter|Accreditation processes|Development of accreditation|Approval of accreditation|Accreditation of programs|Approval of accredited|Accreditation authority to monitor|Changes to approval|Eligibility for general|Qualifications for general|Eligibility for provisional)'
 start=re.search(pattern,t,re.M);assert start,n
 end=re.search(rf'^{n+1}\s+\S',t[start.end():],re.M);assert end,n
 return ' '.join(t[start.start():start.end()+end.start()].split())
def check():
 errors=[];warnings=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x,temp=False):
  p=Path(x['path']) if temp else R/x['path']
  if not p.is_file():(warnings if temp else errors).append('Missing '+str(p));return False
  need(sha(p)==x['sha256'],'Hash drift '+str(p))
  if 'bytes' in x:need(p.stat().st_size==x['bytes'],'Size drift '+str(p))
  return True
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1007,'Baseline count')
 for x in base:verify(x)
 sources=read(D/'sources.json')['sources'];source={s['id']:s for s in sources};need(len(source)==3,'Source count');texts={};hashes=pdfs=derivations=0
 for s in sources:
  need(s['retrieved_at'] is None and s['governed_archive'] is False,'Provenance')
  hashes+=sum(verify(x,True) for x in s['inputs'])
  if s['kind']!='official_historical_pdf':continue
  pdf,txt=[Path(x['path']) for x in s['inputs']]
  if pdf.exists():
   info=subprocess.run(['pdfinfo',str(pdf)],capture_output=True,text=True,check=True).stdout
   need(re.search(r'^Pages:\s+'+str(s['pages'])+'$',info,re.M) is not None,'Page count '+s['id']);pdfs+=1
   if txt.exists():
    fresh=subprocess.run(['pdftotext','-layout',str(pdf),'-'],capture_output=True,text=True,check=True).stdout
    need(fresh==txt.read_text(),'Text derivation '+s['id']);texts[s['id']]=fresh;derivations+=1
 need(source['UL-S1']['effective_from']<='2022-09-15'<=source['UL-S1']['effective_to_inclusive'],'September interval')
 need(source['UL-S2']['effective_from']<='2022-10-26'<=source['UL-S2']['effective_to_inclusive'],'Conditional October interval')
 history=Path(source['UL-S3']['inputs'][0]['path']);histcheck=0
 if history.exists():
  h=history.read_text();patterns=['/view/html/2021-12-06/act-2009-045','/view/html/2022-10-21/act-2009-045','/view/html/2023-03-01/act-2009-045']
  positions=[h.find(x) for x in patterns];need(all(x>=0 for x in positions) and positions==sorted(positions),'Reprint links/order');histcheck=1
 anchors=read(D/'passage-anchors.json')['anchors'];need(len(anchors)==13,'Anchor count');ac=0
 for a in anchors:
  need(a['source_id'] in source and bool(a['limit']),'Anchor metadata')
  if a['source_id'] in texts:
   p=' '.join(texts[a['source_id']].split('\f')[a['physical_page']-1].split());need(all(x in p for x in a['check_fragments']),'Anchor '+a['id']);ac+=1
 comparison=read(D/'temporal-comparison.json');need(comparison['sections']==[str(x) for x in list(range(43,54))+[62]],'Comparison scope');cc=0
 if len(texts)==2:
  left,right=[cleaned(texts[sid]) for sid in ['UL-S1','UL-S2']]
  for x in comparison['rows']:
   a,b=block(left,int(x['section'])),block(right,int(x['section']))
   need(a==b and x['equal'] is True,'Section equality '+x['section'])
   need(hashlib.sha256(a.encode()).hexdigest()==x['left_sha256'] and hashlib.sha256(b.encode()).hexdigest()==x['right_sha256'] and len(a)==x['left_characters'] and len(b)==x['right_characters'],'Section digest '+x['section']);cc+=1
 screen=read(D/'jurisdiction-screen.json');sc=0
 for row in screen['rows']:
  sid='UL-S1' if row['edition']=='2021' else 'UL-S2'
  if sid in texts:
   lo,hi=row['physical_page_span'];t='\n'.join(texts[sid].split('\f')[lo-1:hi]);targets=sorted(set(re.findall(r'National\s+Law\s+provisions,\s+section\s+(\d+[A-Z]?)',t)))
   need(hashlib.sha256(t.encode()).hexdigest()==row['text_sha256'] and targets==row['direct_section_targets_found'],'Modification screen')
   need(row['selected_direct_targets_found']==[] and not(set(targets)&set(comparison['sections'])),'Direct selected modification');sc+=1
 visual=read(D/'visual-review.json');need(visual['independent_review'] is False and len(visual['images'])==9,'Visual review scope');ic=sum(verify(x,True) for x in visual['images']);hashes+=ic
 dec=read(D/'decisions.json');findings=read(D/'findings.json')['findings'];ids={a['id'] for a in anchors}
 need([x['id'] for x in findings]==['UL-F1','UL-F2','UL-F3','UL-F4'],'Finding count')
 for f in findings:need(set(f['anchor_ids'])<=ids and bool(f['qualification']),'Finding scope')
 need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in findings],'Decision coverage')
 need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and dec['individual_user_review'] is False and dec['independent_review'] is False,'Attribution')
 for x in [dec['authority_ref'],dec['prior_packet_ref']]+dec['document_refs']:verify(x)
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[],'Holds')
 need(not any(dec[k] for k in ['policy_adopted','catalogue_or_canonical_application','unresolved_claims_accepted']),'Application scope')
 log=read(D/'search-log.json');need(log['board_requests']==log['denied_routes_retried']==0 and log['new_denied_actions']==[],'Access scope')
 nxt=read(D/'next-step.json');need(nxt['further_work_started'] is False and nxt['application_authorized'] is False,'Stop state')
 pol=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(pol['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in pol['release_gates']),'NSW gates')
 links=0
 for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' not in target:
   p=(D/target).resolve()
   if p!=D/'verification.json':need(p.is_file(),'Broken link '+target)
   links+=1
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Output drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':warnings,'protected_files_checked':len(base),'temporary_hashes_checked':hashes,'pdf_page_counts_checked':pdfs,'fresh_text_derivations_checked':derivations,'history_linkage_checks':histcheck,'page_anchor_checks':ac,'section_comparisons':cc,'direct_modification_screens':sc,'reviewed_image_hashes':ic,'local_links_checked':links,'accepted_bounded_findings':4,'retained_holds':holds,'policy_gates_unsatisfied':7,'canonical_catalogue_schema_production_queue_hold_changes':False,'limits':['Selected Queensland framework only; not whole-law, all-jurisdiction or complete legal-validity audit.','No AMC-specific designation, standards approval, UQ Board approval/list inclusion or condition performance established.','Nine selected pages visually inspected by preparing assistant; not independent human review.','Temporary inputs not governed archives; missing future inputs produce warnings, not claimed checks.','No live-database inspection or denied-source request.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
