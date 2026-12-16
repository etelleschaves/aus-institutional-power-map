"""Read-only integrity and evidence checks for the bounded green-bond law packet."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,date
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1313,'Protected count')
 for x in base:verify(x)
 O=D.parent/'aofm-green-bond-issuance.2026-11-03';pr=read(O/'verification.json');need(pr['ok'] and pr['protected_files_checked']==1302,'Prior receipt')
 for x in pr['packet_files']:verify(x)
 hr=read(R/'power-map/handover-overnight-v13.2026-11-03/verification.json');need(hr['ok'] and hr['local_links_checked']==119,'Handover receipt')
 for x in hr['output_files']:verify(x)
 for x in hr['local_link_targets']:need((R/x).is_file(),'Handover link '+x)
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'act','act-versions','delegation-metadata','delegation','direction','direction-metadata'} and len(sources)==6,'Source inventory');texts={}
 for s in sources:
  p=Path(s['path']);t=Path(s['text_path']);need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw '+s['id']);need(sha(t)==s['text_sha256'],'Extract hash');fresh=extract(p);need(fresh==t.read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh
  start=datetime.fromisoformat(s['response_started_at']);end=datetime.fromisoformat(s['response_completed_at']);need(start.tzinfo is not None and end.tzinfo is not None and start<=end and not s['governed_archive'],'Capture scope')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Retrieval log');logs=read(Path(lr['path']));need(len(logs)==6,'Log count')
 for s,l in zip(sources,logs):need(l['status']==200 and l['url']==s['url']==l['final_url'] and l['sha256']==s['sha256'] and l['completed_at']==s['response_completed_at'],'Capture provenance')
 verify(ss['prior_case_packet']);need(len(ss['editions'])==3 and ss['case_dates']==['2024-06-03','2024-06-04'],'Temporal inventory')
 for e in ss['editions']:
  need(e['metadata_marker'] in texts[e['metadata_source_id']] and e['header_marker'] in re.sub(r'\s+',' ',texts[e['source_id']]),'Edition identity '+e['source_id'])
  for dt in ss['case_dates']:need(date.fromisoformat(e['from'])<=date.fromisoformat(dt) and (e['through'] is None or date.fromisoformat(dt)<=date.fromisoformat(e['through'])),'Edition date mapping')
 need('Registered: 10 November 2023' in texts['act'],'Act registration')
 aa=read(D/'anchors.json');need(len(aa['html_rows'])==15 and len(aa['pdf_rows'])==7 and len(aa['visual_review'])==5,'Anchor count');blocks={}
 for a in aa['html_rows']:
  t=texts[a['source_id']];i=t.rfind(a['start_marker']);j=t.find(a['end_marker'],i);need(i>=0 and j>i and i==a['start_character'] and j==a['end_character'] and hashlib.sha256(t[i:j].encode()).hexdigest()==a['text_sha256'],'HTML anchor '+a['id']);blocks[a['id']]=t[i:j]
 pages=texts['delegation'].split('\f');need(len(pages)==15 and not pages[-1].strip(),'14 PDF pages')
 for a in aa['pdf_rows']:
  v=pages[a['pdf_page']-1];need(hashlib.sha256(v.encode()).hexdigest()==a['page_text_sha256'],'PDF anchor '+a['id']);blocks[a['id']]=re.sub(r'\s+',' ',v)
 for v in aa['visual_review']:need(sha(Path(v['image_path']))==v['image_sha256'] and v['pdf_page'] in [5,8,9,13,14],'Visual input hash')
 checks=[('borrow','denominated in Australian currency'),('create','by writing signed'),('create','shall not be issued or sold unless'),('issue','prices at which'),('legacy','shall not be made out, issued or sold'),('GG-delegation','delegate to the Treasurer'),('GG-delegation','authorize:'),('directions','give a corresponding direction'),('Treasurer-delegation','a delegate must comply'),('Treasurer-delegation','15 sitting days of that House'),('Treasurer-delegation','disregard:'),('Treasurer-delegation','at the time it was issued'),('face-value-limit','$1,200 billion'),('debt-service','principal secured by stock'),('issue-costs','syndication fees'),('delegation-p5','The day after this instrument is registered.'),('delegation-p5','Immediately after the Commonwealth Inscribed Stock (Treasurer) Delegations 2023 commences.'),('delegation-p8','Head, Sustainable Finance, AOFM'),('delegation-p8','prudent and cost-effective'),('delegation-p9','efficient and effective operation'),('delegation-p13','subsection 3A(1)'),('delegation-p13','section 13C'),('delegation-p14','not intended to affect the interpretation')]
 for aid,phrase in checks:need(phrase in blocks[aid],'Key evidence '+aid+': '+phrase)
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['GL-F'+str(i) for i in range(1,9)] and all(v is False for k,v in fs.items() if k!='rows'),'Findings and limits')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=set(blocks) and bool(f['qualification']),'Finding references')
 m=read(D/'mechanism.json');need(len(m['stages'])==6 and m['canonical_ids_allocated']==[] and not m['original_GG_instrument_located'] and m['actual_transaction_decision_maker'] is None and m['aggregate_limit_billion_AUD']==1200 and m['actual_headroom'] is None,'Mechanism limits')
 for s in m['stages']:need(s['anchor_id'] in blocks and bool(s['case_limit']),'Stage references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in fs['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Research decisions')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Preserved holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['download_attempts']==logs and sl['successful_downloads']==6 and sl['new_access_denials']==[] and sl['failed_downloads']==[],'Coverage');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access limits')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['further_work_started'] and not nxt['application_authorized'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in sources},'Unregistered citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_links_checked':119,'official_raw_inputs_and_fresh_extractions':6,'historical_edition_mappings':3,'html_anchor_groups':15,'pdf_text_pages':7,'visually_reviewed_pages':5,'accepted_bounded_findings':8,'mechanism_stages':6,'local_links_checked':len(links),'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'full_delegation_chain_or_part2_commencement_verified':False,'transaction_compliance_allocation_payment_or_outcomes_verified':False,'limits':['Selected historical statutory framework; separate Governor-General instrument not located and Part 2 commencement unresolved.','No transaction-specific authorisation, aggregate headroom, tabling, settlement, allocation, project payment or outcomes audit.','Temporary inputs, not governed archives; five selected PDF visual pages only.','Scoped hashes and links, not live database, full workspace or independent human/legal review.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 result=check();print(json.dumps(result,indent=2));sys.exit(0 if result['ok'] else 1)
