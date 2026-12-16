"""Offline source, historical-scope and protected-state checks; excluded artifacts are not read."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,timedelta
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'acma-spectrum-allocation.2026-11-03';H=R/'power-map/handover-overnight-v37.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class Extract(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ['style','script']:self.skip+=1
 def handle_endtag(self,t):
  if t in ['style','script']:self.skip-=1
 def handle_data(self,s):
  if not self.skip:self.parts.append(s)
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1956,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R),'External protected artifact prohibited'
  verify(x)
 need(json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]))==read(P/'verification.json'),'Predecessor receipt reproduced')
 hv=read(H/'verification.json')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');logs=[]
 for x in ss['retrieval_logs']:
  assert x['path'].startswith('/tmp/maw-spectrum-law-20261103/');verify(x);logs+=read(Path(x['path']))
 need(len(logs)==len(ss['sources'])==10 and all(x['status']==200 for x in logs),'Capture count/status')
 texts={};raws={};urls=[]
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['retrieval']==l and s['url']==l['url']==l['final_url'] and s['url'].startswith('https://www.legislation.gov.au/') and not s['governed_archive'],'Official provenance')
  for k in ['source','normalized_text']:
   assert s[k]['path'].startswith('/tmp/maw-spectrum-law-20261103/'),'Only permitted working evidence';verify(s[k])
  p=Path(s['source']['path']);need(p.stat().st_size==l['bytes'] and sha(p)==l['sha256'],'Source bytes');e=Extract();raw=p.read_text();e.feed(raw);q=re.sub(r'\s+',' ',' '.join(e.parts)).strip();need(q==Path(s['normalized_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=q;raws[s['id']]=raw;urls.append(s['url'])
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture times')
 byid={s['id']:s for s in ss['sources']}
 for id in ['act','act-september','determination','plan','declaration']:need(byid[id]['url'] in raws[id+'-meta'],'Linked official original '+id)
 aa=read(D/'anchors.json');need(len(aa['ranges'])==38 and aa['PDF_or_visual_pages']==0,'Anchor scope');qs={}
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.rfind(a['start_marker']);j=s.find(a['end_marker'],i+len(a['start_marker'])) if a['end_marker'] else len(s);q=s[i:j];need(i>=0 and j>i and i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Anchor '+a['id']);qs[a['id']]=q
 terms={'act-meta':['C2023C00370 C78','18 October 2023 - 08 April 2024'],'act-september-meta':['C2023C00161 C77','01 July 2023 - 17 October 2023'],'plan-meta':['F2023L00854 26 June 2023'],'determination-meta':['F2023L00865 26 June 2023'],'declaration-meta':['F2022L00983 15 July 2022'],'act-60':['must consult the ACCC','direct allocation','administrative character'],'act-62-65':['reaches an agreement','may defer','Failure to comply with this section does not affect','not in accordance with the conditions','up to 20 years'],'act-294':['written directions','comply with any directions'],'det-manager':['in writing','member of the ACMA staff'],'det-delegation':['Executive Level 1 or 2','SES employee'],'det-payment':['minus any eligibility payment','less than zero','at least 20 working days','spectrum licences are not allocated'],'det-publication':['paid, or to be paid','names of each bidder who is not a winning bidder'],'plan-issue-duration':['will come into force immediately','later of','8 weeks','13 December 2030','20 years and 8 weeks'],'decl-period':['5 years','day after this instrument commences'],'det-retention':['must not issue','within 1 year','does not enable the Federal Court to order'],'plan-operation':['28 dBm','harmful interference']}
 for id,vs in terms.items():
  for v in vs:need(v in qs[id],'Substantive anchor '+id+' '+v)
 f=read(D/'framework.json');need([x['id'] for x in f['Act_editions']]==['C2023C00161','C2023C00370'],'Editions');need(f['Act_editions'][0]['from']<='2023-09-12'<=f['Act_editions'][0]['through'] and f['Act_editions'][1]['from']<='2023-10-24'<'2023-11-23'<=f['Act_editions'][1]['through'],'Event coverage')
 need('Registered: 14 July 2023' in texts['act-september'] and 'Registered: 27 October 2023' in texts['act'],'Registration dates')
 need(len(f['selected_Act_comparisons'])==8,'Comparison count')
 for c in f['selected_Act_comparisons']:need((qs[c['older_anchor']]==qs[c['later_anchor']])==c['normalized_text_equal']==True,'Selected comparison '+c['provisions'])
 for ins in f['instruments']:
  d=(datetime.fromisoformat(ins['registered'])+timedelta(days=1)).date().isoformat();need(d==ins.get('commencement_derived',ins.get('commencement')),'Instrument commencement')
 need(f['instruments'][0]['reallocation_period_start_derived']=='2022-07-17' and f['NBN_label_uncertainty_preserved'] and not f['case_specific_compliance_verified'] and f['canonical_edges_proposed']==[],'Framework limits')
 need(all(not f['licence_start_rules'][k] for k in ['actual_trigger_date_verified','actual_issue_date_verified','actual_calendar_commencement_calculated']),'Commencement limit')
 fs=read(D/'findings.json');ids=[x['id'] for x in fs['rows']];need(fs['research_only'] and ids==['SPLAW-F'+str(i) for i in range(1,8)],'Findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=set(qs),'Qualified references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==10 and sl['source_capture_failures']==sl['new_HTTP_denials']==sl['stopped_source_requests']==0,'Source limits');need(not any(sl[k] for k in ['excluded_RSL_report_opened_hashed_or_used','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next boundary')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls,'Source link')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision37_links_checked':len(hv['local_link_targets']),'predecessor_receipt_reproduced':True,'official_HTML_captures':10,'fresh_extractions_reproduced':10,'exact_text_ranges':38,'historical_Act_editions':2,'selected_equal_Act_comparisons':8,'original_instruments':3,'accepted_bounded_findings':7,'PDF_visual_pages':0,'new_access_denials':0,'stopped_source_requests':0,'excluded_RSL_report_accessed':False,'actual_licence_commencement_payment_or_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Selected statutory framework, not complete technical/incorporated-instrument or instrument-making validity assessment.','No original appointment/delegation, full publication-compliance date, notices, payment or licence verified.','Predecessor reference-only status and NBN legal-name uncertainty retained.','Temporary captures, not governed archives; no PDF visual review.','Assistant delegated acceptance, not individual user or independent review.','Scoped preservation, not whole workspace/live database audit.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
