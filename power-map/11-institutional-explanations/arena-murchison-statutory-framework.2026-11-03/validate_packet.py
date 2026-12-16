"""Read-only verification of scoped statutory research and preservation."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,date
import json,hashlib,re,sys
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
 x=Text();x.feed(p.read_text());return re.sub(r'\s+',' ',' '.join(x.parts)).strip()
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file(),'Missing '+x['path'])
  if p.is_file():need(sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1227,'Protected inventory')
 for x in base:verify(x)
 O=D.parent/'arena-murchison-conditional-funding.2026-11-03';prior=read(O/'verification.json');need(prior['ok'] and prior['protected_files_checked']==1216,'Prior receipt')
 for x in prior['packet_files']:verify(x)
 H=R/'power-map/handover-overnight-v10.2026-11-03';hr=read(H/'verification.json');need(hr['ok'] and hr['local_links_checked']==95,'Handover receipt')
 for x in hr['output_files']:verify(x)
 for x in hr['local_link_targets']:need((R/x).is_file(),'Handover link '+x)
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'act06','act07','versions','amendment'} and len(sources)==4,'Sources');texts={}
 for s in sources:
  p=Path(s['path']);t=Path(s['text_path']);need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw input '+s['id']);need(sha(t)==s['text_sha256'],'Text hash '+s['id']);fresh=extract(p);need(fresh==t.read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh;need(datetime.fromisoformat(s['response_completed_at']).tzinfo is not None and not s['governed_archive'],'Capture limits')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Log hash');logs=read(Path(lr['path']));need(len(logs)==4,'Log count')
 for s,l in zip(sources,logs):need(l['status']==200 and l['url']==s['url']==l['final_url'] and l['sha256']==s['sha256'] and l['completed_at']==s['response_completed_at'],'Retrieval provenance')
 verify(ss['prior_case_packet'])
 need('14 Sep 2022 - 10 Dec 2024 C06 C2022C00242' in texts['versions'] and '11 Dec 2024 C07 C2024C00821' in texts['versions'],'Version metadata')
 for e in ss['editions']:
  event=date.fromisoformat(e['event_date']);need(date.fromisoformat(e['from'])<=event<=date.fromisoformat(e.get('through') or e['observed_on']),'Date interval '+e['id'])
 need('Compilation No. 6 Compilation date: 14 September 2022' in texts['act06'] and 'Compilation No. 7 Compilation date: 11 December 2024' in texts['act07'],'Compilation headers')
 aa=read(D/'anchors.json');need(len(aa['html_rows'])==15 and not aa['visual_review_performed'],'Anchors scope');blocks={}
 for a in aa['html_rows']:
  t=texts[a['source_id']];i=t.rfind(a['start_marker']);j=t.find(a['end_marker'],i);need(i>=0 and j>i and i==a['start_character'] and j==a['end_character'] and hashlib.sha256(t[i:j].encode()).hexdigest()==a['text_sha256'],'Anchor '+a['id']);blocks[a['id']]=t[i:j]
 checks=[('amendment-commencement','11 December 2024'),('amendment-transition','during a financial year that starts on or after'),('amendment-transition','The repeal of subsection 27(1) and section 28'),('amendment-transition','continue to apply to the variation of a work plan'),('amendment-transition','paragraph 6(b)'),('act06-workplan','must take into account the work plan'),('act07-agency','decisions about the provision of financial assistance are based on merit'),('act07-agency','at the time when the agreement is entered into'),('act07-agency','without the written approval of the Minister'),('act07-governance','unless the variation is of a minor nature'),('act07-governance','must inform the Minister'),('act07-governance','published on ARENA’s website'),('act07-delegation','delegate to another Minister'),('act07-delegation','in writing under its seal'),('act07-delegation','other than Subdivision A'),('act07-delegation','senior member of the staff referred to in section 61'),('act06-delegation','Executive Level 2'),('act06-delegation','Chief Financial Officer'),('act07-finance','Commonwealth must, as soon as practicable, pay ARENA'),('act07-reporting','provided, or committed, under an agreement')]
 for aid,phrase in checks:need(phrase in blocks[aid],'Key wording '+aid+': '+phrase)
 need('70A Delegation by the Minister' not in texts['act06'] and '70A Delegation by the Minister' in texts['act07'],'Minister delegation temporal distinction')
 def section(t,a,b):
  i=t.rfind(a);return t[i:t.find(b,i)].strip()
 same=[('12 Ministerial approval','13 Minister'),('24 Guidelines','25 Approval'),('25 Approval','26 Guidelines'),('71 Delegation by ARENA','72 Delegation'),('72 Delegation by Board','73 Subdelegation')]
 for a,b in same:need(section(texts['act06'],a,b)==section(texts['act07'],a,b),'Unchanged selected section '+a)
 need(section(texts['act06'],'26 Guidelines','Subdivision C')==section(texts['act07'],'26 Guidelines','Division 3'),'Unchanged section26')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['AL-F'+str(i) for i in range(1,8)],'Finding inventory');need(all(v is False for k,v in f.items() if k!='rows'),'Case limits')
 for x in f['rows']:need(x['assertion_type']=='declared' and set(x['source_ids'])<=ids and set(x['anchor_ids'])<=set(blocks) and bool(x['qualification']),'Finding references')
 m=read(D/'mechanism.json');need(len(m['stages'])==6 and m['canonical_ids_allocated']==[],'Mechanism scope')
 for x in m['stages']:need(x['anchor_id'] in blocks and bool(x['case_limit']),'Mechanism reference')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Acceptance scope')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and sl['successful_downloads']==4 and sl['failed_downloads']==[] and sl['new_access_denials']==[],'Coverage')
 need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access limits')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['further_work_started'] and not nxt['application_authorized'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in sources},'Unregistered citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_links_checked':95,'official_raw_inputs_and_fresh_extractions':4,'historical_edition_mappings':2,'html_anchor_groups':15,'unchanged_section_comparisons':6,'accepted_bounded_findings':7,'mechanism_stages':6,'local_links_checked':len(links),'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'actual_recipient_approval_agreement_payment_or_performance_established':False,'limits':['Selected Act and transition research, not complete operative instruments or whole-of-law audit.','No actual Murchison decision, recipient, agreement, approval, payment or performance verified.','HTML text review; temporary captures are not governed archives.','Scoped preservation checks, not live-database or independent human/legal review.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 result=check();print(json.dumps(result,indent=2));sys.exit(0 if result['ok'] else 1)
