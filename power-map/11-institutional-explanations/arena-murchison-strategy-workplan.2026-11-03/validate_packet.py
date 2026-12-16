"""Read-only verification of bounded strategy/work-plan evidence."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,subprocess,sys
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1238,'Protected inventory')
 for x in base:verify(x)
 O=D.parent/'arena-murchison-statutory-framework.2026-11-03';pr=read(O/'verification.json');need(pr['ok'] and pr['protected_files_checked']==1227,'Prior receipt')
 for x in pr['packet_files']:verify(x)
 H=R/'power-map/handover-overnight-v10.2026-11-03';hr=read(H/'verification.json');need(hr['ok'] and hr['local_links_checked']==95,'Handover receipt')
 for x in hr['output_files']:verify(x)
 for x in hr['local_link_targets']:need((R/x).is_file(),'Handover link '+x)
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'strategy','investment','corporate','listing','annual-report','act06','act07','amendment'} and len(sources)==8,'Sources');texts={}
 for s in sources:
  p=Path(s['path']);t=Path(s['text_path']);need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw '+s['id']);need(sha(t)==s['text_sha256'],'Text hash '+s['id']);fresh=extract(p);need(fresh==t.read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh;need(datetime.fromisoformat(s['response_completed_at']).tzinfo is not None and not s['governed_archive'],'Capture scope')
  if s['pdf_pages']:need(int(re.search(r'^Pages:\s+(\d+)',subprocess.check_output(['pdfinfo',str(p)]).decode(),re.M)[1])==s['pdf_pages']=={'strategy':7,'investment':18,'corporate':23,'annual-report':124}[s['id']],'PDF count')
  if s['capture']=='inherited_without_redownload':
   verify(s['inherited_manifest']);old=next(x for x in read(R/s['inherited_manifest']['path'])['sources'] if x['id']==s['id']);need(all(s[k]==old[k] for k in ['url','path','sha256','text_path','text_sha256','response_completed_at']),'Inherited provenance')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Retrieval log');logs=read(Path(lr['path']));new=[s for s in sources if s['capture']=='new_this_packet'];need(len(logs)==len(new)==4,'New capture count')
 for s,l in zip(new,logs):need(l['status']==200 and l['url']==s['url']==l['final_url'] and l['sha256']==s['sha256'] and l['completed_at']==s['response_completed_at'],'New provenance')
 listing=next(s for s in sources if s['id']=='listing')
 for sid in ['strategy','investment']:need(next(s for s in sources if s['id']==sid)['url'] in Path(listing['path']).read_text(),'Official index link '+sid)
 aa=read(D/'anchors.json');need(len(aa['pdf_rows'])==9 and len(aa['html_rows'])==4 and len(aa['visual_pages'])==7 and not aa['whole_documents_visually_reviewed'],'Review scope');blocks={}
 for a in aa['pdf_rows']:
  page=texts[a['source_id']].split('\f')[a['pdf_page']-1];need(a['printed_page']==a['pdf_page'] and hashlib.sha256(page.encode()).hexdigest()==a['page_text_sha256'],'PDF anchor '+a['id']);blocks[a['id']]=re.sub(r'\s+',' ',page)
 for a in aa['html_rows']:
  t=texts[a['source_id']];i=t.rfind(a['start_marker']);j=t.find(a['end_marker'],i);need(i==a['start_character'] and j==a['end_character'] and hashlib.sha256(t[i:j].encode()).hexdigest()==a['text_sha256'],'HTML anchor '+a['id']);blocks[a['id']]=t[i:j]
 expected={('strategy',3),('strategy',6),('corporate',4),('corporate',13),('investment',4),('investment',14),('annual-report',57)};need({(x['source_id'],x['pdf_page']) for x in aa['visual_pages']}==expected,'Visual inventory')
 for x in aa['visual_pages']:need(sha(Path(x['path']))==x['sha256'],'Render hash')
 checks=[('strategy-3','provided to the Minister'),('strategy-6','Commercialise renewable hydrogen'),('strategy-6','Hydrogen Headstart'),('corporate-4','paragraph 35(1)(b)'),('corporate-4','Chair, August 2024'),('corporate-13','production-linked'),('investment-4','as of August'),('investment-4','document will be superseded'),('investment-14','ammonia production'),('investment-17','review the current program guidelines'),('annual-report-57','During the reporting period'),('annual-report-57','approved:'),('annual-report-57','General Funding Strategy 2024–25'),('act06-workplan','must take into account the work plan'),('amendment-transition','The repeal of subsection 27(1) and section 28'),('amendment-transition','during a financial year that starts on or after'),('act07-governance','the later of the following times'),('act07-governance','for the next financial year comes into force')]
 for aid,p in checks:need(p in blocks[aid],'Key wording '+aid+': '+p)
 termcounts={sid:len(re.findall(r'\bwork[\s-]+plan\b',texts[sid],re.I)) for sid in ['strategy','corporate','investment']};need(all(n==0 for n in termcounts.values()),'Document terminology changed; review identity finding')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['AS-F'+str(i) for i in range(1,6)] and all(v is False for k,v in f.items() if k!='rows'),'Finding/limit inventory')
 for x in f['rows']:need(x['assertion_type']=='declared' and set(x['source_ids'])<=ids and set(x['anchor_ids'])<=set(blocks) and bool(x['qualification']),'Finding references')
 gaps=read(D/'evidence-gaps.json');need(len(gaps['rows'])==3 and all(x['status']=='unresolved' for x in gaps['rows']) and not gaps['negative_inferences_allowed'] and gaps['canonical_ids_allocated']==[],'Evidence limits')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision scope')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==11 and sl['successful_new_downloads']==4 and sl['failed_new_downloads']==[] and sl['new_access_denials']==[],'Search coverage');need(not sl['prior_failed_route']['requested_this_turn'] and not sl['prior_failed_route']['body_verified'],'Failed route scope');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Action limits')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['further_work_started'] and not nxt['application_authorized'],'Next step scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in sources},'Unregistered citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_links_checked':95,'official_raw_inputs_and_fresh_extractions':8,'new_official_captures':4,'inherited_captures':4,'pdf_page_counts_checked':4,'pdf_anchor_pages':9,'html_passages':4,'selected_visual_page_hashes':7,'accepted_bounded_findings':5,'unresolved_evidence_questions':3,'local_links_checked':len(links),'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'operative_strategy_interval_or_statutory_workplan_identified':False,'project_approval_agreement_payment_or_recipient_verified':False,'limits':['Published plans and reported annual approval; original approval date/instrument and variations unverified.','No statutory work-plan identity established; no nonexistence or noncompliance conclusion.','Seven selected visual pages; temporary captures are not governed archives.','Scoped file preservation, not live-database or independent human/legal review.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
