"""Offline integrity and consistency checks; does not determine legal validity."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import date,timedelta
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1046,'Protected inventory')
 for x in base:verify(x)
 ss=read(D/'sources.json')['sources'];byid={x['id']:x for x in ss};urls={x['url'] for x in ss};texts={};pdf_count=0;html_count=0
 need(len(ss)==len(byid)==len(urls)==11,'Source inventory')
 need(sum(x['origin']=='new_temporary_download' for x in ss)==6,'New source count')
 for x in ss:
  p=Path(x['local_path']);t=Path(x['text_path']);need(p.is_file() and t.is_file(),'Temporary evidence missing '+x['id'])
  if not p.is_file() or not t.is_file():continue
  need(sha(p)==x['sha256'] and p.stat().st_size==x['bytes'],'Source byte drift '+x['id']);need(sha(t)==x['text_sha256'],'Derivative drift '+x['id'])
  need(x['retrieved_at'] is None and x['governed_archive'] is False,'Provenance level '+x['id'])
  if x['format']=='pdf':
   pdf_count+=1;info=subprocess.check_output(['pdfinfo',str(p)],text=True);need(int(re.search(r'^Pages:\s+(\d+)',info,re.M).group(1))==x['pdf_pages'],'PDF pages '+x['id']);fresh=subprocess.check_output(['pdftotext','-layout',str(p),'-'],text=True)
  else:html_count+=1;fresh=html_text(p)
  need(fresh==t.read_text(),'Fresh extraction drift '+x['id']);texts[x['id']]=fresh
 need(pdf_count==3 and html_count==8,'Extraction count')
 temporal=read(D/'temporal-analysis.json');need(len(temporal['editions'])==3,'Edition count')
 for e in temporal['editions']:
  lo=date.fromisoformat(e['from']);hi=date.fromisoformat(e['through']) if e['through'] else date(2026,11,3)
  need(all(lo<=date.fromisoformat(d)<=hi for d in e['selected_dates']),'Temporal inclusion '+e['id']);need(e['id'] in texts.get(e['source_id'],''),'Edition ID '+e['id'])
 for sid,fragments in {'CT-S1':['1 July 2013 - 30 June 2014'],'CT-S3':['24 February 2019'],'CT-S5':['15 December 2023 - 13 October 2024'],'CL-S1':['20 February 2014','01 April 2024']}.items():
  for fragment in fragments:need(fragment in texts.get(sid,''),'Metadata '+sid+' '+fragment)
 provision=read(D/'provisions.json');rows=provision['rows'];need(len(rows)==len({x['id'] for x in rows})==12,'Provision count');blocks={}
 for x in rows:
  t=texts.get(x['source_id'],'');i=t.rfind(x['heading_prefix']);j=t.find(x['next_heading_prefix'],i+len(x['heading_prefix']));need(0<=i<j and i==x['start'] and j==x['end'],'Provision offsets '+x['id']);block=t[i:j];blocks[x['id']]=block;need(hashlib.sha256(block.encode()).hexdigest()==x['block_sha256'],'Provision hash '+x['id'])
 need(blocks.get('EPBC2013-373')==blocks.get('EPBC2023-373') and provision['section373_selected_editions_identical'] is True,'Selected s373 equality')
 facts=temporal['facts_from_predecessor'];reg=date.fromisoformat(facts['registration']);start=reg+timedelta(days=1);ann=start.replace(year=start.year+10);regann=reg.replace(year=reg.year+10);sunset=min(date(y,m,1) for y in range(regann.year,regann.year+2) for m in (4,10) if date(y,m,1)>=regann)
 calcs={x['id']:x for x in temporal['calculations']};need(len(calcs)==3,'Calculation count')
 for cid,expected in [('CT-C1',start),('CT-C2',ann),('CT-C3',sunset)]:
  c=calcs[cid];need(c['result']==expected.isoformat() and bool(c['assumptions']) and set(c['source_ids'])<=set(byid),'Conditional calculation '+cid)
 need(sunset.isoformat()==facts['metadata_repeal'],'Sunset metadata correspondence')
 rec=temporal['reconciliation'];need(rec['no_metadata_error_finding'] and all(rec[k] is False for k in ['definitive_plan_commencement_accepted','definitive_plan_expiry_accepted','whole_period_validity_accepted']),'Date uncertainty')
 norm=lambda t:re.sub(r'\s+',' ',t)
 need('whichever is later' in texts.get('CL-S3','') and 'beginning of the day after it is registered' in norm(texts.get('CL-S4','')),'Commencement passages')
 f=read(D/'findings.json');dec=read(D/'decisions.json');nxt=read(D/'next-step.json');log=read(D/'search-log.json')
 need([x['id'] for x in f['rows']]==['CT-F1','CT-F2','CT-F3','CT-F4'],'Findings inventory');need([x['assertion_type'] for x in f['rows']]==['declared','hypothesis','derived','hypothesis'],'Assertion types')
 need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']],'Decision coverage')
 for x in f['rows']:
  need(set(x['source_ids'])<=set(byid) and bool(x['qualification']),'Finding evidence/qualification')
  if x['assertion_type']=='hypothesis':need(all(x.get(k) for k in ['rationale','falsification_condition','alternative']),'Hypothesis controls '+x['id'])
  if x['assertion_type']=='derived':need(x['calculation_ref'] in calcs,'Derivation reference')
 need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 need(all(x['status']=='accepted_bounded_research' for x in dec['rows']) and not dec['definitive_disputed_dates_accepted'] and not f['unresolved_facts_accepted'],'Acceptance scope')
 for ref in [dec['authority_ref'],dec['predecessor_ref']]+dec['document_refs']:verify(ref)
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[],'Holds');need(not dec['policy_adopted'] and not dec['catalogue_or_canonical_application'] and dec['canonical_ids_allocated']==[],'Application boundary')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 need(len(log['web_queries'])==2 and len(log['technical_failures'])==3,'Search inventory');need(not log['failed_department_downloads_repeated'] and not log['prior_denied_sources_requested'] and log['new_denied_actions']==[] and not log['pending_or_uncertain_writes'] and not log['outreach_upload_publication'],'Access/actions');need(not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'],'Continuation boundary')
 links=0
 for url in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in url:need(url in urls,'Unregistered report citation '+url)
  else:
   p=(D/url).resolve()
   if p!=D/'verification.json':need(p.is_file(),'Broken local link '+url)
   links+=1
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Output drift after receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'raw_source_hashes_checked':len(ss),'derived_text_hashes_checked':len(ss),'reused_pdf_page_counts_and_fresh_extractions_checked':pdf_count,'fresh_html_derivations_checked':html_count,'selected_statutory_blocks_checked':len(rows),'selected_cross_edition_provision_comparisons':1,'conditional_date_calculations_checked':3,'new_visual_reviews':0,'temporary_file_hashes_checked':2*len(ss),'accepted_bounded_findings':4,'hypotheses_retained_as_hypotheses':2,'local_links_checked':links,'retained_holds':holds,'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_production_queue_or_hold_changes':False,'limits':['Scoped local integrity and analyst-record consistency; not independent legal or human review.','Selected endpoint editions/provisions, not a complete amendment, saving, exception, direction or procedural-compliance history.','Date-only retrieval provenance and temporary copies; no governed archive or new visual review.','Exact plan commencement/expiry and continuous validity remain unresolved; no implementation or outcome inference.','Protected inventory only, not a whole-workspace or live-database audit.'],'packet_files':outputs}
if __name__=='__main__':
 result=check();print(json.dumps(result,indent=2));sys.exit(0 if result['ok'] else 1)
