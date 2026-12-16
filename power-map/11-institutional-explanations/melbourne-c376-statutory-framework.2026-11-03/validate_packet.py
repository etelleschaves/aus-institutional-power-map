"""Reproduce research-input checks and scoped preservation; no network or mutations."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import date,datetime,timedelta
import hashlib,json,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class Text(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip-=1
 def handle_data(self,d):
  if not self.skip:self.parts.append(d)
def extract(p):
 if p.suffix=='.pdf':return subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode()
 x=Text();x.feed(p.read_text());return re.sub(r'\s+',' ',' '.join(x.parts)).strip()
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file(),'Missing '+x['path'])
  if p.is_file():need(sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1191,'Protected inventory')
 for x in base:verify(x)
 old=D.parent/'melbourne-c376-planning-stages.2026-11-03';oldfiles=[p for p in old.iterdir() if p.is_file()];need(len(oldfiles)==10 and {str(p.relative_to(R)) for p in oldfiles}<={x['path'] for x in base},'Original packet protection')
 ss=read(D/'sources.json');sources=ss['sources'];texts={};byid={s['id']:s for s in sources};need(len(sources)==8 and set(byid)=={'act156','act158','reg007','reg009','act156-metadata','act158-metadata','reg007-metadata','reg009-metadata'},'Source inventory')
 for s in sources:
  p=Path(s['path']);t=Path(s['text_path']);need(p.is_file() and sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw bytes '+s['id']);need(t.is_file() and sha(t)==s['text_sha256'],'Derivative hash '+s['id']);fresh=extract(p);need(fresh==t.read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh;need(datetime.fromisoformat(s['response_completed_at']).tzinfo is not None and not s['governed_archive'],'Capture scope')
  if s['pdf_pages']:
   count=int(re.search(r'^Pages:\s+(\d+)',subprocess.check_output(['pdfinfo',str(p)]).decode(),re.M)[1]);need(count==s['pdf_pages'] and len(fresh.split('\f'))-1==count,'PDF count '+s['id'])
   meta=Path(byid[s['id']+'-metadata']['path']).read_text();need(s['url'] in meta,'Metadata PDF link '+s['id'])
 logref=ss['retrieval_log'];need(sha(Path(logref['path']))==logref['sha256'],'Retrieval log hash');logs=read(Path(logref['path']));need(len(logs)==8,'Retrieval count')
 for s,l in zip(sources,logs):need(s['url']==l['url']==l['final_url'] and l['status']==200 and s['sha256']==l['sha256'] and s['response_completed_at']==l['completed_at'],'Retrieval provenance')
 verify(ss['inherited_case_source_manifest']);need(not ss['original_case_evidence_upgraded'],'Original source boundary')
 aa=read(D/'anchors.json');need(len(aa['versions'])==4 and len(aa['rows'])==13 and len(aa['visual_pages'])==8,'Anchor inventory')
 expected={'act156':('2024-06-05','2025-03-25','2024-10-18'),'act158':('2025-07-01','2025-08-05','2025-07-29'),'reg007':('2024-10-08','2024-11-30','2024-10-18'),'reg009':('2025-05-06','2026-02-16','2025-07-29')}
 for v in aa['versions']:
  need((v['start'],v['end_inclusive'],v['case_date'])==expected[v['id']],'Historical interval');need(v['metadata_phrase'] in texts[v['id']+'-metadata'],'Version history phrase');need(date.fromisoformat(v['start'])<=date.fromisoformat(v['case_date'])<=date.fromisoformat(v['end_inclusive']),'Case date mapping');need(date.fromisoformat(v['end_inclusive'])+timedelta(days=1)==date.fromisoformat(v['next_version_start']),'End-date derivation')
 blocks={}
 for a in aa['rows']:
  pages=texts[a['source_id']].split('\f');block=''
  for n,h in zip(a['pdf_pages'],a['page_text_sha256']):need(hashlib.sha256(pages[n-1].encode()).hexdigest()==h,'Page anchor '+a['id']);block+=pages[n-1]
  offset=24 if a['source_id']=='act156' else 26 if a['source_id']=='act158' else 4;need(a['printed_pages']==[n-offset for n in a['pdf_pages']],'Printed page locator');blocks[a['id']]=re.sub(r'\s+',' ',block)
 expectedvisual={('act156',92),('act156',100),('act158',96),('act158',99),('act158',104),('act158',105),('reg007',13),('reg009',13)}
 need({(x['source_id'],x['pdf_page']) for x in aa['visual_pages']}==expectedvisual,'Visual scope')
 for x in aa['visual_pages']:need(sha(Path(x['path']))==x['sha256'],'Selected render hash')
 r9=[]
 for sid in ['reg007','reg009']:
  t=re.sub(r'\s+',' ',texts[sid].split('\f')[12]);r9.append(t[t.index('9 Information to be submitted'):t.index('10 Consent to approval')].strip())
 need(r9[0]==r9[1] and hashlib.sha256(r9[0].encode()).hexdigest()==aa['r9_comparison']['text_sha256'] and aa['r9_comparison']['normalized_text_equal'],'Regulation 9 comparison');need(not aa['whole_acts_or_all_provisions_compared'],'Comparison limit')
 phrases=[('act156-panel','panel must consider all submissions'),('act158-panel','panel must report its findings'),('act158-consideration','report before deciding whether or not to adopt'),('act158-consideration','whichever is earlier'),('act158-adoption-submission','After complying with Divisions 1 and 2'),('act158-adoption-submission','the Minister allows a longer period'),('act158-adoption-submission','together with the prescribed information'),('reg009-r9','recommendations of a panel appointed under Part 8'),('act158-further-notice','give more notice of the amendment'),('act158-approval','subject to any conditions the Minister'),('act158-commencement','on any later day or days specified in the notice')]
 for aid,phrase in phrases:need(phrase in blocks[aid],'Key wording '+aid+': '+phrase)
 fw=read(D/'framework.json');need(len(fw['rows'])==5 and not fw['case_application_proven'],'Framework scope')
 for x in fw['rows']:need(set(x['anchor_ids'])<=set(blocks) and bool(x['limit']),'Framework references')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['CL-F'+str(i) for i in range(1,7)],'Finding inventory');need(all(v is False for k,v in f.items() if k!='rows'),'Case limitations')
 for x in f['rows']:need(set(x['source_ids'])<=set(texts) and set(x['anchor_ids'])<=set(blocks) and bool(x['qualification']),'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Decision attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision scope')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 sl=read(D/'search-log.json');verify(sl['inherited_denial_log']);need(len(sl['queries'])==2 and len(sl['technical_web_failures'])==2 and sl['successful_downloads']==8 and sl['failed_downloads']==[] and sl['new_access_denials']==[],'Search coverage');need(not any(sl[k] for k in ['denied_council_or_panel_targets_accessed','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'] and nxt['denied_targets_remain_stopped'],'Next-step limits')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in sources},'Unregistered citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'original_packet_files_protected':len(oldfiles),'official_raw_inputs':8,'fresh_extractions_and_hashes':8,'pdf_page_counts_checked':4,'historical_intervals_and_case_mappings':4,'page_anchor_groups':13,'selected_visual_page_hashes':8,'equal_regulation_9_comparisons':1,'accepted_bounded_findings':6,'framework_rows':5,'local_links_checked':len(links),'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'original_case_evidence_upgraded':False,'limits':['Selected historical framework, not complete case, delegation, savings or transition audit.','No case approval, commencement, lapse, compliance or implementation established.','Eight selected visual pages only; source inputs in temporary storage, not governed archival.','Scoped file hashes, not live-database or independent human/legal audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
