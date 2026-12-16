"""Read-only local verification, except optional first receipt write by caller."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import date
import hashlib,json,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class TextParser(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip-=1
 def handle_data(self,d):
  if not self.skip:self.parts.append(d)
def html_text(p):
 parser=TextParser();parser.feed(p.read_text());return re.sub(r'\s+',' ',' '.join(parser.parts))
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(ref):
  p=R/ref['path'];need(p.is_file(),'Missing '+ref['path'])
  if p.is_file():need(sha(p)==ref['sha256'],'Hash drift '+ref['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1034,'Protected inventory')
 for x in base:verify(x)
 ss=read(D/'sources.json')['sources'];byid={x['id']:x for x in ss};urls={x['url'] for x in ss};texts={};pdf_count=0
 need(len(ss)==len(byid)==len(urls)==7,'Source inventory')
 for x in ss:
  p=Path(x['local_path']);t=Path(x['text_path']);need(p.is_file() and t.is_file(),'Temporary evidence missing '+x['id'])
  if not p.is_file() or not t.is_file():continue
  need(sha(p)==x['sha256'] and p.stat().st_size==x['bytes'],'Source byte drift '+x['id']);need(sha(t)==x['text_sha256'],'Derivative drift '+x['id'])
  need(x['retrieved_at'] is None and x['governed_archive'] is False,'Provenance level')
  if x['format']=='pdf':
   pdf_count+=1;info=subprocess.check_output(['pdfinfo',str(p)],text=True);need(int(re.search(r'^Pages:\s+(\d+)',info,re.M).group(1))==x['pdf_pages'],'PDF pages '+x['id'])
   fresh=subprocess.check_output(['pdftotext','-layout',str(p),'-'],text=True)
  else:fresh=html_text(p)
  need(fresh==t.read_text(),'Fresh extraction drift '+x['id']);texts[x['id']]=fresh
 need(pdf_count==3,'PDF count')
 temporal=read(D/'temporal-scope.json');lo=date.fromisoformat(temporal['compilation_start']);hi=date.fromisoformat(temporal['effective_through'])
 need(all(lo<=date.fromisoformat(d)<=hi for d in temporal['selected_event_dates']),'Temporal inclusion')
 need(temporal['edition_id']=='C2013C00539' and 'C2013C00539' in texts.get('CL-S5','') and '29 June 2013 - 26 March 2014' in texts.get('CL-S5',''),'Historical edition metadata')
 for fragment in ['20 February 2014','01 April 2024','25 February 2014','03 March 2014']:
  need(fragment in texts.get('CL-S1',''),'Registration metadata '+fragment)
 need(temporal['plan_operation_candidate']['exact_commencement_accepted'] is False and temporal['date_reconciliation_open'] is True,'Temporal uncertainty')
 provision=read(D/'provisions.json')['rows'];need(len(provision)==len({x['section'] for x in provision})==15,'Provision count')
 for x in provision:
  t=texts.get(x['source_id'],'');i=t.rfind(x['heading_prefix']);j=t.find(x['next_heading_prefix'],i+len(x['heading_prefix']));need(i==x['normalized_start'] and j==x['normalized_end'],'Provision offsets '+x['section']);need(hashlib.sha256(t[i:j].encode()).hexdigest()==x['block_sha256'],'Provision hash '+x['section'])
 need('to contribute to the protection, conservation and management of biodiversity and heritage in areas outside Commonwealth reserves and conservation zones' in texts.get('CL-S6',''),'Off-reserve statutory function')
 need('Endnote 6—Modifications [none]' in texts.get('CL-S6',''),'Endnote screen')
 need('This Act extends to each external Territory' in texts.get('CL-S7',''),'Territorial application')
 a=read(D/'passage-anchors.json');need(len(a['pdf_anchors'])==len(a['visual_reviews'])==4,'Selected visual inventory')
 for x in a['visual_reviews']:
  p=Path(x['path']);need(p.is_file() and sha(p)==x['sha256'],'Render hash '+str(p));need(x['reviewed'] is True,'Visual review not recorded')
 for x in a['pdf_anchors']:need(x['source_id'] in byid and 1<=x['physical_page']<=byid[x['source_id']]['pdf_pages'],'PDF locator')
 norm=lambda t:re.sub(r'\s+',' ',t)
 need('6th' in norm(texts.get('CL-S2','')) and 'February' in texts.get('CL-S2','') and '2014' in texts.get('CL-S2',''),'Approval date anchor')
 need('whichever is later' in texts.get('CL-S3','') and 'beginning of the day after it is registered' in norm(texts.get('CL-S4','')),'Commencement passages')
 f=read(D/'findings.json');dec=read(D/'decisions.json');nxt=read(D/'next-step.json');log=read(D/'search-log.json')
 need([x['id'] for x in f['rows']]==['CL-F1','CL-F2','CL-F3','CL-F4'],'Finding inventory')
 need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']],'Decision coverage')
 for x in f['rows']:need(set(x['source_ids'])<=set(byid) and bool(x['qualification']),'Finding evidence/qualification')
 need(f['rows'][0]['assertion_type']=='observed' and all(x['assertion_type']=='declared' for x in f['rows'][1:]),'Assertion types')
 need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 need(all(x['status']=='accepted_bounded_research' for x in dec['rows']) and not dec['unresolved_claims_accepted'] and not f['unresolved_claims_accepted'],'Acceptance scope')
 for ref in [dec['authority_ref'],dec['predecessor_ref']]+dec['document_refs']:verify(ref)
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4']
 need(dec['retained_holds']==holds and dec['holds_released']==[],'Holds');need(not dec['policy_adopted'] and not dec['catalogue_or_canonical_application'] and dec['canonical_ids_allocated']==[],'Application boundary')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 need(len(log['queries'])==12 and log['register_ui_search']['matched_id']=='F2014L00168','Search inventory')
 need(not log['failed_department_downloads_repeated'] and not log['prior_denied_sources_requested'] and log['new_denied_actions']==[] and not log['pending_or_uncertain_writes'] and not log['outreach_upload_publication'],'Access/actions')
 need(not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'],'Continuation boundary')
 links=0
 for url in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in url:need(url in urls,'Unregistered report citation')
  else:
   p=(D/url).resolve()
   if p!=D/'verification.json':need(p.is_file(),'Broken local link '+url)
   links+=1
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Output drift after receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'raw_source_hashes_checked':7,'derived_text_hashes_checked':7,'pdf_page_counts_checked':3,'fresh_pdf_extractions_checked':3,'fresh_html_derivations_checked':4,'selected_statutory_blocks_checked':15,'selected_visual_pages_recorded_and_render_hashes_checked':4,'temporary_file_hashes_checked':18,'accepted_bounded_findings':4,'local_links_checked':links,'retained_holds':holds,'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_production_queue_or_hold_changes':False,'limits':['Scoped local integrity, analyst-record consistency and selected source checks; no independent human/legal-validity audit.','Four selected visual pages, not full PDF review; statutory HTML has no PDF visual check.','Temporary research copies, no governed archive; exact remote retrieval times not logged.','Exact plan operation period, transitional/sunset law, Parliamentary Secretary authority-to-act, procedural compliance and implementation/outcomes unresolved.','No complete edition equivalence, whole-workspace or live-database audit.'],'packet_files':outputs}
if __name__=='__main__':
 result=check();print(json.dumps(result,indent=2));sys.exit(0 if result['ok'] else 1)
