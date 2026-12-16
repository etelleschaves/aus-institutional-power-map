"""Offline integrity and defined-metric checks for bounded Census assurance research."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2];H=R/'power-map/handover-overnight-v38.2026-11-03';P=D.parent/'acma-spectrum-statutory-framework.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1970,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R),'External artifacts prohibited in protected inventory'
  verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1967 and hv['local_links_checked']==272 and hv['both_spectrum_receipts_reproduced'],'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');assert ss['retrieval_log']['path']=='/tmp/maw-census-assurance-20261103/retrieval-log.json';verify(ss['retrieval_log']);logs=read(Path(ss['retrieval_log']['path']));need(len(logs)==len(ss['sources'])==6 and all(x['status']==200 for x in logs),'Capture scope')
 texts={};raws={};urls=[]
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['retrieval']==l and s['url']==l['url']==l['final_url'] and s['url'].startswith('https://www.abs.gov.au/') and not s['governed_archive'],'Official provenance')
  for k in ['source','normalized_text']:
   assert s[k]['path'].startswith('/tmp/maw-census-assurance-20261103/'),'Only permitted current evidence';verify(s[k])
  p=Path(s['source']['path']);need(p.stat().st_size==l['bytes'] and sha(p)==l['sha256'],'Bytes');e=Extract();raw=p.read_text();e.feed(raw);q=re.sub(r'\s+',' ',' '.join(e.parts)).strip();need(q==Path(s['normalized_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=q;raws[s['id']]=raw;urls.append(s['url']);need('28/06/2022' in q and '10:00am AEST' in q,'Published date')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Truthful retrieval time')
 for target,src in [('transmission','index'),('acceptance','index'),('terms','introduction')]:
  url=next(s['url'] for s in ss['sources'] if s['id']==target);need(url.replace('https://www.abs.gov.au','') in raws[src],'Observed primary link')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==14 and aa['PDF_visual_pages']==0,'Anchor scope');qs={}
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.rfind(a['start_marker']) if a['occurrence']=='last' else s.find(a['start_marker']);j=s.find(a['end_marker'],i+len(a['start_marker']));q=s[i:j];need(i>=0 and j>i and i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Anchor '+a['id']);qs[a['id']]=q
 terms={'intro-establishment':['late 2020'],'intro-scope':['independent of the Australian Statistician','does not provide detailed quality reports','Secretariat support'],'terms-role':['selected statistical outputs','by the end of June 2022'],'terms-tenure':['October 2021 until the end of June 2022'],'terms-practices':['consistent with relevant legislation','Secretariat'],'transmission':['17 June 2022','provide you with','Section 5'],'acceptance':['formally accept the report','active consideration','matter for the Australian Statistician at that time','28 June 2022'],'response-caveat':['occupancy determination'],'person-enumeration':['Australia 96.3 94.8 95.8','Includes overseas visitors'],'person-residence':['Australia 96.4 94.9 95.8','Excludes overseas visitors'],'dwelling':['Australia 96.5 95.1 96.1','Other Territories'],'online':['2021 78.9','Only includes occupied private dwellings that responded','excludes special form types'],'item-response':['imputed','not stated']}
 for id,values in terms.items():
  for value in values:need(value in qs[id],'Substantive anchor '+id+' '+value)
 proc=read(D/'process.json');need(proc['canonical_edges_proposed']==[] and not proc['implementation_or_causal_effect_verified'],'Process limits');acc=proc['acceptance_scope'];need(acc['report_accepted'] and not any(acc[k] for k in ['all_observations_adopted','implementation_verified','2026_panel_established_by_this_letter']),'Acceptance scope')
 need([x['value'] for x in proc['dates']]==['late 2020','October 2021 to end June 2022','2022-06-17','2022-06-28','2022-06-28T10:00:00+10:00'],'Dates')
 expected={'occupied_private_dwelling_response':[96.5,95.1,96.1],'person_response_enumeration':[96.3,94.8,95.8],'person_response_residence':[96.4,94.9,95.8],'online_uptake':[34.3,58.8,78.9]};need(len(proc['metrics'])==4,'Metric count')
 for m in proc['metrics']:
  need([m['values_by_year'][y] for y in ['2011','2016','2021']]==expected[m['id']] and m['unit']=='percent' and m['population'] and m['anchor'] in qs,'Metric scope '+m['id'])
 fs=read(D/'findings.json');ids=[x['id'] for x in fs['rows']];need(fs['research_only'] and ids==['CEN-F'+str(i) for i in range(1,6)],'Finding scope')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=set(qs),'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==6 and sl['failed_captures']==sl['new_access_denials']==sl['stopped_source_requests']==0,'Search/capture scope');need(not any(sl[k] for k in ['excluded_RSL_report_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next boundary')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls,'Source citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet file count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision38_links_checked':272,'official_HTML_captures':6,'fresh_extractions_reproduced':6,'exact_text_ranges':14,'distinct_metric_series':4,'accepted_bounded_findings':5,'PDF_visual_pages':0,'new_source_denials_or_failures':0,'stopped_source_requests':0,'excluded_RSL_artifact_accessed':False,'implementation_or_causal_effect_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Public HTML letters, not original signature/delivery authentication.','High-level selected review, not whole-report/microdata replication or independent practical-independence assessment.','Acceptance of report is not adoption/implementation of every observation.','Temporary captures, not governed archives.','Assistant delegated research decision, not individual user or independent review.','Scoped preservation, not whole workspace/live database audit.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
