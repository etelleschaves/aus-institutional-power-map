"""Read-only verification of bounded inquiry-process evidence."""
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1277,'Protected inventory')
 for x in base:verify(x)
 O=D.parent/'ndis-valmar-statutory-framework.2026-11-03';pr=read(O/'verification.json');need(pr['ok'] and pr['protected_files_checked']==1263,'Prior receipt')
 for x in pr['packet_files']:verify(x)
 H=R/'power-map/handover-overnight-v12.2026-11-03';hr=read(H/'verification.json');need(hr['ok'] and hr['local_links_checked']==111,'Handover receipt')
 for x in hr['output_files']:verify(x)
 for x in hr['local_link_targets']:need((R/x).is_file(),'Handover link '+x)
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'volume1','volume3','errata','report','inquiry','terms','announcement'} and len(sources)==7,'Sources');texts={}
 for s in sources:
  p=Path(s['path']);t=Path(s['text_path']);need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw '+s['id']);need(sha(t)==s['text_sha256'],'Text hash '+s['id']);fresh=extract(p);need(fresh==t.read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh
  start=datetime.fromisoformat(s['response_started_at']);end=datetime.fromisoformat(s['response_completed_at']);need(start.tzinfo is not None and end.tzinfo is not None and start<=end and not s['governed_archive'],'Capture timing/scope')
  if s['pdf_pages']:need(int(re.search(r'^Pages:\s+(\d+)',subprocess.check_output(['pdfinfo',str(p)]).decode(),re.M)[1])==s['pdf_pages']=={'volume1':106,'volume3':214,'errata':1}[s['id']],'PDF count')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Retrieval log');logs=read(Path(lr['path']));need(len(logs)==7,'Capture count')
 for s,l in zip(sources,logs):need(l['status']==200 and l['url']==s['url']==l['final_url'] and l['sha256']==s['sha256'] and l['completed_at']==s['response_completed_at'],'Provenance')
 listing=next(s for s in sources if s['id']=='report')
 for sid in ['volume1','volume3','errata']:need(next(s for s in sources if s['id']==sid)['url'] in Path(listing['path']).read_text(),'Official source link '+sid)
 aa=read(D/'anchors.json');need(len(aa['pdf_rows'])==13 and len(aa['html_rows'])==7 and len(aa['visual_pages'])==7 and not aa['whole_documents_visually_reviewed'],'Review scope');blocks={}
 for a in aa['pdf_rows']:
  page=texts[a['source_id']].split('\f')[a['pdf_page']-1];need(hashlib.sha256(page.encode()).hexdigest()==a['page_text_sha256'],'PDF anchor '+a['id']);blocks[a['id']]=re.sub(r'\s+',' ',page)
  expected_label={1:'i',2:'ii',3:'iii',4:'iv',5:'v',6:'vi',10:'x'}[a['pdf_page']] if a['source_id']=='volume1' else str(a['pdf_page']);need(a['printed_page']==expected_label,'Printed page')
 for a in aa['html_rows']:
  t=texts[a['source_id']];i=t.rfind(a['start_marker']);j=t.find(a['end_marker'],i);need(i>=0 and j>i and i==a['start_character'] and j==a['end_character'] and hashlib.sha256(t[i:j].encode()).hexdigest()==a['text_sha256'],'HTML anchor '+a['id']);blocks[a['id']]=t[i:j]
 expected={('volume1',3),('volume1',5),('volume1',6),('volume1',10),('volume3',5),('volume3',18),('errata',1)};need({(x['source_id'],x['pdf_page']) for x in aa['visual_pages']}==expected,'Visual inventory')
 for x in aa['visual_pages']:need(sha(Path(x['path']))==x['sha256'],'Render hash')
 checks=[('volume1-1','Report no. 106'),('volume1-2','Creative Commons Attribution'),('volume1-3','28 June 2024'),('volume1-3','section 11'),('volume1-3','Presiding Commissioner'),('volume1-3','Associate Commissioner'),('volume1-5','Parts 2 and 3'),('volume1-5','90 per cent'),('volume1-6','[Received 9 February 2023]'),('terms-process','1 March 2023'),('terms-process','30 June 2024'),('announcement-scope','9 February 2023'),('volume3-5','329 submissions'),('volume3-5','272 brief comments'),('volume3-5','13 March 2023'),('inquiry-call','14 March 2023'),('volume3-5','23 November 2023'),('volume3-21','19 February 2024'),('volume3-23','20 March 2024'),('volume1-10','The Front Project'),('volume1-10','Griffith University'),('volume1-10','data linkage'),('report-dates','28 June 2024'),('report-dates','18 September 2024'),('report-errata','3 October 2024'),('report-errata','18 November 2024'),('errata-1','Work and Family Policy Roundtable was added'),('volume3-18','Work and Family Policy Roundtable')]
 for aid,phrase in checks:need(phrase in blocks[aid],'Key wording '+aid+': '+phrase)
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['PC-F'+str(i) for i in range(1,8)] and all(v is False for k,v in f.items() if k!='rows'),'Finding limits')
 for x in f['rows']:need(x['assertion_type']=='declared' and set(x['source_ids'])<=ids and set(x['anchor_ids'])<=set(blocks) and bool(x['qualification']),'Finding references')
 m=read(D/'mechanism.json');need(len(m['actors'])==len(m['stages'])==5 and m['canonical_ids_allocated']==[],'Mechanism scope')
 for x in m['stages']:need(x['anchor_id'] in blocks and bool(x['limit']),'Stage references')
 dates=m['dates'];need(dates['call_for_submissions_unresolved']==['2023-03-13','2023-03-14'],'Unresolved call dates')
 need(dates['terms_received']<dates['stated_commencement']<dates['draft_release_reported']<dates['transmittal_and_reported_delivery']<dates['final_deadline_in_terms']<dates['public_release_reported']<dates['appendixA_update']<dates['appendixG_later_update'],'Reported chronology; not a legal timeliness conclusion')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision scope')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['successful_downloads']==7 and sl['failed_downloads']==[] and sl['new_access_denials']==[] and sl['download_attempts']==logs,'Search scope');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Action limits')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['further_work_started'] and not nxt['application_authorized'],'Next step scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in sources},'Unregistered citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_links_checked':111,'official_raw_inputs_and_fresh_extractions':7,'pdf_page_counts_checked':3,'pdf_anchor_pages':13,'html_passages':7,'selected_visual_page_hashes':7,'accepted_bounded_findings':7,'mechanism_stages':5,'local_links_checked':len(links),'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'adoption_causal_influence_or_outcomes_verified':False,'limits':['Published referral/process/production/transmittal evidence; original instruments and historical statutory framework not independently audited.','13/14 March discrepancy unresolved; current corrected report is not an original historical snapshot.','Participation is not demonstrated influence; publication is not adoption, implementation or outcomes.','Seven selected visual pages; temporary captures are not governed archives.','Scoped file preservation, not live-database or independent legal/human review.'],'packet_files':outputs,'local_link_targets':links}

if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
