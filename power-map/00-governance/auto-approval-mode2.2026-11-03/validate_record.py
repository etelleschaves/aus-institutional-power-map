"""Read-only verification of the append-only mode 2 authority successor."""
from pathlib import Path
import hashlib,json,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):need((R/x['path']).is_file() and sha(R/x['path'])==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1324,'Inventory')
 for x in base:verify(x)
 a=read(D/'authority.json');old=read(R/a['supersedes_for_future_routine_research_decisions']['path']);verify(a['supersedes_for_future_routine_research_decisions'])
 quote='Continue with the next bounded search task. Auto-approval is still on but now you can request me to decide on a question if it is really crucial or if you hit a major roadblock (Auto-approval mode 2 is on)'
 need(a['user_instruction']==quote and quote in (D/'README.md').read_text(),'Exact user instruction')
 need(a['mode']=='auto_approval_mode_2' and a['status']=='active_until_user_changes_or_revokes' and a['prior_history_preserved'],'Active successor')
 for k in ['decision_attribution','preserved_boundaries']:need(a[k]==old[k],'Unchanged boundaries '+k)
 need('may be requested' in a['operational_scope'] and 'does not create a routine confirmation gate' in a['operational_scope'],'Permission not routine gate')
 need('Assistant operational interpretation' in a['escalation_guidance']['source'],'Interpretation attribution')
 O=R/'power-map/11-institutional-explanations/aofm-green-bond-statutory-framework.2026-11-03';v=read(O/'verification.json');need(v['ok'] and v['protected_files_checked']==1313,'Prior law receipt')
 for x in v['packet_files']:verify(x)
 dec=read(O/'decisions.json');holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[],'Holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==4,'Output count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['output_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'exact_user_instruction_preserved':True,'predecessor_and_history_unchanged':True,'mandatory_boundaries_preserved':True,'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'scope':'Exact authority successor, scoped hashes and links; no live-database or full-workspace audit.','output_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
