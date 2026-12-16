"""Local evidence and preservation verification; no network or canonical writes."""
from pathlib import Path
import hashlib,json,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[];warnings=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(r,temporary=False):
  p=Path(r['path']) if temporary else R/r['path']
  if not p.is_file():
   (warnings if temporary else errors).append('Missing '+str(p));return False
  need(sha(p)==r['sha256'],'Hash drift '+str(p))
  if 'bytes' in r:need(p.stat().st_size==r['bytes'],'Size drift '+str(p))
  return True
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==995,'Preservation count')
 for x in base:verify(x)
 sources=read(D/'sources.json')['sources'];source={x['id']:x for x in sources};need(len(source)==4,'Source count')
 s=source['UQ-S1'];hashes=sum(verify(x,True) for x in s['inputs'])
 pdf=Path(s['inputs'][0]['path']);txt=Path(s['inputs'][1]['path']);pdfs=derived=0;pages=[]
 if pdf.exists():
  info=subprocess.run(['pdfinfo',str(pdf)],capture_output=True,text=True,check=True).stdout
  need(re.search(r'^Pages:\s+61$',info,re.M) is not None,'PDF page count');pdfs=1
  if txt.exists():
   fresh=subprocess.run(['pdftotext','-layout',str(pdf),'-'],capture_output=True,text=True,check=True).stdout
   need(fresh==txt.read_text(),'Fresh text derivation');derived=1;pages=fresh.split('\f')
 anchors=read(D/'passage-anchors.json')['anchors'];need(len(anchors)==6,'Anchor count');anchorchecks=0
 for a in anchors:
  need(a['source_id']=='UQ-S1' and 5<=a['physical_page']<=8 and int(a['printed_page'])==a['physical_page']-4,'Anchor metadata')
  if pages:
   text=' '.join(pages[a['physical_page']-1].split());need(all(v in text for v in a['check_fragments']),'Anchor '+a['id']);anchorchecks+=1
 visual=read(D/'visual-review.json');need(visual['independent_review'] is False,'Visual attribution')
 need([x['physical_page'] for x in visual['images']]==[5,6,7,8],'Visual coverage')
 images=sum(verify(x,True) for x in visual['images']);hashes+=images
 mechanism=read(D/'mechanism.json');groups=mechanism['conditions_by_reported_deadline']
 need(groups=={'2023':[1,2,4,5,6,7],'2024':[9,10,11],'annual':[3,8]},'Condition grouping')
 need(sorted(x for vals in groups.values() for x in vals)==list(range(1,12)),'Condition IDs')
 need(mechanism['decision_date_reported']=='2022-09-15' and mechanism['stated_expiry']=='2029-03-31','Reported dates')
 need(all(mechanism[k] is False for k in ['start_date_established','current_status_established','implementation_established','registration_established','canonical_ids_allocated']),'Unproved mechanism claims')
 f=read(D/'findings.json');dec=read(D/'decisions.json');nxt=read(D/'next-step.json');log=read(D/'search-log.json')
 need([x['id'] for x in f['findings']]==['UQ-F1','UQ-F2','UQ-F3'],'Finding IDs')
 aid={x['id'] for x in anchors}
 for x in f['findings']:need(set(x['anchor_ids'])<=aid and bool(x['qualification']),'Finding references')
 need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['findings']],'Decision coverage')
 need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and dec['individual_user_review'] is False and dec['independent_review'] is False,'Attribution')
 for x in [dec['authority_ref'],dec['handover_ref']]+dec['document_refs']:verify(x)
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4']
 need(dec['retained_holds']==holds and dec['holds_released']==[],'Holds')
 need(dec['policy_adopted'] is False and dec['catalogue_or_canonical_application'] is False and dec['unresolved_claims_accepted'] is False,'Application scope')
 need(len(log['denied_actions'])==2 and all(x['pending_or_uncertain'] is False for x in log['denied_actions']),'Access outcomes')
 need(log['denied_routes_retried']==0 and log['external_communications'] is False,'Access boundary')
 need(nxt['further_work_started'] is False and nxt['application_authorized'] is False,'Stop state')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')
 need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'Policy gates')
 links=0
 for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' not in target:
   p=(D/target).resolve()
   if p!=D/'verification.json':need(p.is_file(),'Broken link '+target)
   links+=1
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Packet drift after receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'warnings':warnings,'protected_files_checked':len(base),'temporary_input_hashes_checked':hashes,'pdf_page_counts_checked':pdfs,'fresh_text_derivations_checked':derived,'anchors_checked':anchorchecks,'reviewed_image_hashes_checked':images,'condition_ids_checked':11,'local_links_checked':links,'accepted_bounded_findings':3,'new_http403_stops':2,'denied_routes_retried':0,'retained_holds':holds,'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_production_queue_hold_changes':False,'limits':['Only four selected PDF pages visually inspected by preparing assistant.','Temporary inputs are not governed archives; missing temporary files on later runs are reported as warnings and not counted as checked.','Board approval, historical legal/designation basis and condition discharge unresolved.','No independent human review, whole-report/legal audit or live-database inspection.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
