from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'pbs-trikafta-recommendation-utilisation.2026-11-03';H=R/'power-map/handover-overnight-v32.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1821,'Inventory')
 for x in base:verify(x)
 old=read(P/'verification.json');z=subprocess.run([sys.executable,str(P/'validate_packet.py')],capture_output=True,text=True);need(z.returncode==0 and json.loads(z.stdout)==old,'Predecessor receipt reproduction')
 hv=read(H/'verification.json');need(hv['ok'] and hv['local_links_checked']==240,'Handover receipt')
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');verify(ss['retrieval_log']);logs=read(R/ss['retrieval_log']['path']);need(len(logs)==len(ss['sources'])==15 and all(x['status']==200 for x in logs),'Capture scope');texts={};raws={};urls={}
 for s,l in zip(ss['sources'],logs):
  need(s['retrieval']==l and s['id']==l['id'] and s['url']==l['url']==l['final_url'] and not s['governed_archive'],'Provenance')
  for k in ['source','extracted_text']:verify(s[k])
  p=R/s['source']['path'];need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw bytes');e=Extract();raw=p.read_text();e.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(e.parts)).strip();need(fresh==(R/s['extracted_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=fresh;raws[s['id']]=raw;urls[s['id']]=s['url']
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture time')
 for stem in ['hsd-2022','hsd-2025','hsd-june','amend-2022','amend-2025','listing-2022','listing-amend']:need(urls[stem+'-text'] in raws[stem+'-meta'],'Observed document link '+stem)
 need(urls['listing-2022-endnotes'] in raws['listing-2022-meta'],'Observed endnotes link')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==25 and aa['PDF_visual_review'] is None,'Anchor scope');anchors={}
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.rfind(a['start_marker']) if a['last_occurrence'] else s.index(a['start_marker']);j=s.index(a['end_marker'],i+len(a['start_marker']));q=s[i:j];need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Range '+a['id']);anchors[a['id']]=q
 terms={'hsd-2022-meta':['01 April 2022 - 30 April 2022'],'hsd-june-meta':['01 June 2025 - 30 June 2025'],'hsd-2025-meta':['01 July 2025 - 31 July 2025'],'listing-2022-meta':['01 April 2022 - 30 April 2022'],'listing-amend-text-commencement':['NIKOLAI TSYGANOV','29 March 2022','1 April 2022'],'A22-commence':['1 April 2022','100(2)'],'A25-commence':['1 July 2025','100(2)'],'L22-listing':['Trikafta','D(100)'],'L22-s100':['only be supplied under special arrangements under section 100'],'A22-product':['Trikafta','C12618 C12626'],'A22-quantity':['1 pack 5'],'A22-criteria':['12 years of age or older','F508del','Database Registry','Written Authority Required'],'HJune-criteria':['aged between 6 and 11 years inclusive','at least 6 years of age','F508del'],'HJune-granule':['2 to 5 years of age','F508del'],'HJuly-products':['C16703 C16704','C16706 C16734','C16799 C16800'],'HJuly-criteria':['aged between 2 and 11 years inclusive','2 to 5 years of age','at least 6 years of age','clinical and/or in vitro assay data','do not harbour two Class I mutations'],'A25-mapping':['C13932 C13991 substitute: C16703 C16704','C15482 C15511 substitute: C16706 C16734','C13962 C13980 substitute: C16799 C16800'],'A25-criteria':['C16703','C16704','C16706','C16734','C16799','C16800'],'H-history':['31 Mar 2022 (F2022L00456)','30 June 2025 (F2025L00783)'],'L-history':['31 Mar 2022 (F2022L00454)']}
 for id,vs in terms.items():
  for v in vs:need(v in anchors[id],'Substantive anchor '+id+' '+v)
 need('Elexacaftor' not in anchors['H22-covid'],'COVID schedule absence limited to captured table')
 fw=read(D/'framework.json');need([x['id'] for x in fw['instruments']]==['F2022L00454','F2022L00456','F2025L00783'],'Original instruments');need([x['commences'] for x in fw['instruments']]==['2022-04-01','2022-04-01','2025-07-01'],'Commencements');need([x['id'] for x in fw['historical_versions']]==['F2022C00419','F2022C00449','F2025C00570','F2025C00662'],'Versions');need([(x['june_age'],x['july_age']) for x in fw['july_2025']]==[('6–11 inclusive','2–11 inclusive'),('2–5','2–5'),('6+','6+')],'Age comparison')
 ds=fw['discrepancies'];need(len(ds)==2 and ds[1]['stated_denominator_percentage']==1153/1610*100 and ds[1]['alternative_prior_cohort_percentage']==1153/1646*100,'Preserved discrepancies');need(fw['canonical_edges_proposed']==[],'No edges')
 fs=read(D/'findings.json');ids=[x['id'] for x in fs['rows']];need(ids==['PL-F'+str(i) for i in range(1,7)] and fs['research_only'] and not fs['individual_eligibility_delegation_grants_payment_adherence_or_causal_outcomes_verified'],'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=set(anchors),'Finding anchors')
 dec=read(D/'decisions.json');prev=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in prev.items() if k!='rows'},'Delegated authority/holds');verify(dec['authority_ref']);need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['new_access_denials']==sl['technical_capture_failures']==0,'Search status');need(not any(sl[k] for k in ['stopped_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next task')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls.values(),'Citation target')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':1821,'revision32_links_checked':240,'predecessor_receipt_reproduced':True,'official_HTML_captures':15,'fresh_extractions_reproduced':15,'exact_HTML_ranges':25,'accepted_bounded_findings':6,'original_instruments_verified':['F2022L00454','F2022L00456','F2025L00783'],'historical_compilations_checked':4,'source_discrepancies_preserved':2,'new_access_denials':0,'stopped_source_retries':0,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped preservation, not full workspace/live database audit.','Temporary current HTML captures, not governed archival; no new PDF or visual review.','Principal2012compilation volumes1and7only, original amendment separately verified; July companion principal-listing amendment not separately traced.','Delegation grants, full enabling-Act historical validity, historical PI catalogue and individual approvals unverified.','Report age contradiction and percentage issue preserved; source heading anomaly noted without invented correction.','No payment, adherence, clinical benefit or causation inferred from listing or administrative dispensing.','Mode2assistant research acceptance, not individual user/independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
