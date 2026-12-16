"""Reproduce bounded research-input and preservation checks; no network or writes."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1216,'Protected inventory')
 for x in base:verify(x)
 H=R/'power-map/handover-overnight-v10.2026-11-03';hr=read(H/'verification.json');need(hr['ok'] and hr['protected_files_checked']==1213 and hr['local_links_checked']==95,'Handover receipt')
 for x in hr['output_files']:verify(x)
 for x in hr['local_link_targets']:need((R/x).is_file(),'Handover link '+x)
 ss=read(D/'sources.json');sources=ss['sources'];texts={};ids={s['id'] for s in sources};need(ids=={'annual-report','guidelines','announcement','program'} and len(sources)==4,'Source inventory')
 for s in sources:
  p=Path(s['path']);t=Path(s['text_path']);need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw bytes '+s['id']);need(sha(t)==s['text_sha256'],'Derivative hash '+s['id']);fresh=extract(p);need(fresh==t.read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh;need(datetime.fromisoformat(s['response_completed_at']).tzinfo is not None and not s['governed_archive'],'Capture scope')
  if s['pdf_pages']:need(int(re.search(r'^Pages:\s+(\d+)',subprocess.check_output(['pdfinfo',str(p)]).decode(),re.M)[1])==s['pdf_pages']=={'annual-report':124,'guidelines':36}[s['id']],'PDF count')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Retrieval log');logs=read(Path(lr['path']));need(len(logs)==4,'Retrieval count')
 for s,l in zip(sources,logs):need(l['status']==200 and l['url']==s['url']==l['final_url'] and l['sha256']==s['sha256'] and l['completed_at']==s['response_completed_at'],'Retrieval provenance')
 prog=next(s for s in sources if s['id']=='program');guide=next(s for s in sources if s['id']=='guidelines');need(guide['url'] in Path(prog['path']).read_text(),'Current Round1 guideline link');need('20 March 2025' in texts['announcement'] and '31 March 2026' in texts['announcement'],'Announcement/update distinction')
 aa=read(D/'anchors.json');need(len(aa['pdf_rows'])==11 and len(aa['html_rows'])==2 and len(aa['visual_pages'])==7,'Anchor inventory');blocks={}
 for a in aa['pdf_rows']:
  pages=texts[a['source_id']].split('\f');need(a['printed_pages']==a['pdf_pages'],'Printed locator');chunks=[]
  for n,h in zip(a['pdf_pages'],a['page_text_sha256']):need(hashlib.sha256(pages[n-1].encode()).hexdigest()==h,'Page hash '+a['id']);chunks.append(pages[n-1])
  blocks[a['id']]=re.sub(r'\s+',' ',' '.join(chunks))
 for a in aa['html_rows']:
  t=texts[a['source_id']];i=t.index(a['start_marker']);j=t.index(a['end_marker'],i);need(i==a['start_character'] and j==a['end_character'] and hashlib.sha256(t[i:j].encode()).hexdigest()==a['text_sha256'],'HTML anchor');blocks[a['id']]=t[i:j]
 expectedvisual={('annual-report',12),('guidelines',3),('guidelines',4),('guidelines',17),('guidelines',19),('guidelines',20),('guidelines',27)};need({(x['source_id'],x['pdf_page']) for x in aa['visual_pages']}==expectedvisual,'Visual scope')
 for x in aa['visual_pages']:need(sha(Path(x['path']))==x['sha256'],'Render hash')
 need(not aa['whole_documents_visually_reviewed'] and not aa['complete_historical_guideline_version_chain_verified'],'Review limits')
 checks=[('announcement-passage','$814 million'),('announcement-passage','commercial operations before the funding is released'),('annual-report-commitment','conditional'),('annual-report-commitment','Murchison Green Hydrogen Project'),('annual-report-merit-change','expanded the program merit criteria'),('guidelines-authority','10 October 2023'),('guidelines-authority','greater than $50 million requires Ministerial approval'),('guidelines-offer','binding offer to negotiate'),('guidelines-agreement','conditional upon the execution'),('guidelines-rebate','are not eligible to receive'),('guidelines-production','audited and certified actual production volume'),('annual-report-financial-distinction','contracts have yet to be executed'),('annual-report-agreements','53 new')]
 for aid,p in checks:need(p in blocks[aid],'Key wording '+aid+': '+p)
 m=read(D/'mechanism.json');need(len(m['actors'])==5 and len(m['stages'])==5 and m['canonical_ids_allocated']==[],'Mechanism scope');need(m['quantity_controls']['reported_conditional_commitment']['amount']==814000000 and m['quantity_controls']['reported_conditional_commitment']['currency']=='AUD' and m['quantity_controls']['reported_project_scale']['value']==1500 and m['quantity_controls']['reported_project_scale']['unit']=='MW','Units')
 for x in m['stages']:need(x['anchor_id'] in blocks and bool(x['case_limit']),'Mechanism reference')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['AM-F'+str(i) for i in range(1,6)] and all(x['assertion_type']=='declared' for x in f['rows']),'Finding inventory');need(all(v is False for k,v in f.items() if k!='rows'),'Case limits')
 for x in f['rows']:need(set(x['source_ids'])<=ids and set(x['anchor_ids'])<=set(blocks) and bool(x['qualification']),'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Decision attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision scope')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['successful_downloads']==4 and sl['failed_downloads']==[] and sl['new_access_denials']==[],'Search coverage');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['further_work_started'] and not nxt['application_authorized'],'Next-step boundary')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in sources},'Unregistered citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_links_checked':95,'official_raw_inputs_and_fresh_extractions':4,'pdf_page_counts_checked':2,'pdf_page_anchor_groups':11,'html_passages':2,'selected_visual_page_hashes':7,'mechanism_stages':5,'accepted_bounded_findings':5,'local_links_checked':len(links),'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'actual_agreement_payment_or_performance_established':False,'limits':['Selected programme baseline, not complete historical variations or statutory/project authority audit.','No executed agreement, case-specific payment, production or realised benefits established.','Seven selected visual pages only; temporary research inputs are not governed archives.','Scoped hashes and links, not live-database or independent human/legal audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
