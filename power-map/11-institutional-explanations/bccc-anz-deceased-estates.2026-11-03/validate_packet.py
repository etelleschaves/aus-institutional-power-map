"""Offline provenance, attribution-boundary and scoped preservation checks."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,subprocess,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];T=Path('/tmp/maw-bccc-anz-20261103');M=R/'power-map';P=D.parent/'mobilemuster-statutory-framework.2026-11-03';HD=M/'handover-overnight-v43.2026-11-03';H=M/'Project_handover_overnight_v43.2026-11-03.md'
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
 def need(b,msg):
  if not b:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2121,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 spec=importlib.util.spec_from_file_location('prior_bccc_anz',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior==read(P/'verification.json') and prior['ok'],'Safe prior receipts')
 hv=read(HD/'verification.json');need(hv['ok'] and hv['protected_files_checked']==2118,'Handover43 receipt')
 for x in hv['output_files']:verify(x)
 hlinks=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',H.read_text()):
  if '://' not in t:
   p=(M/t).resolve();need(p.is_file(),'Handover link '+t);hlinks.append(str(p.relative_to(R)))
 need(hlinks==hv['local_link_targets'] and len(hlinks)==301,'Handover43 link coverage')
 src=read(D/'sources.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==len(src['sources'])==5,'Sources');texts={}
 for s,l in zip(src['sources'],logs):
  need(s['retrieval']==l and s['url']==l['url']==l['final_url'] and l['status']==200 and not s['governed_archive'],'Provenance');need(s['url'].startswith(('https://www.anz.com.au/','https://www.asic.gov.au/')),'Independent primary source')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Capture timestamps')
  for k in ['source','normalized_text']:
   assert Path(s[k]['path']).parent==T;verify(s[k])
  p=Path(s['source']['path']);need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Captured bytes')
  if p.suffix=='.pdf':q=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode()
  else:
   e=Extract();e.feed(p.read_text());q=re.sub(r'\s+',' ',' '.join(e.parts)).strip()
  need(q==Path(s['normalized_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=q
 aa=read(D/'anchors.json');need(len(aa['pages'])==2 and len(aa['ranges'])==7 and len(aa['visual_review'])==1,'Anchor counts');ps=texts['anz-pdf'].split('\f');need(len(ps)==3,'PDF pages');qs={}
 for a in aa['pages']:
  q=ps[a['physical_page_1based']-1];need(hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'PDF anchor');qs[a['id']]=re.sub(r'\s+',' ',q)
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.index(a['start_marker']);j=s.index(a['end_marker'],i);q=s[i:j];need((i,j)==(a['start'],a['end_exclusive']) and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'HTML anchor');qs[a['id']]=q
 for v in aa['visual_review']:
  assert Path(v['image']['path']).parent==T;verify(v['image'])
 for row in aa['date_metadata']:
  raw=(T/(row['source_id']+'.html')).read_text();fields=dict(re.findall(r'<meta name="(dcterms.date.created|dcterms.date.modified|displayDate)" content="([^"]+)"',raw));need(fields==row['fields'] and len(fields)==3,'Date roles')
 checks={'anz-p1':['2 July 2024','16 distinct improvements','further seven changes','For most impacted customers'],'anz-p2':['ANZ Group Holdings Limited','16 659 510 791'],'anz-footer':['Australia and New Zealand Banking Group Limited','11 005 357 522'],'asic-code-body':['28 February 2025','owned and developed by the ABA','ASIC does not have a role','range of sanctions'],'asic-proposed-body':['$240 million','subject to consideration and approval','matter for the Court'],'asic-ordered-body':['$250 million','$35 million','increased the penalty','$10 million']}
 for k in ['asic-proposed-estates','asic-ordered-estates']:checks[k]=['full extent of the impact is still unknown','July 2024','18,900','$3.8m','9,000']
 for k,terms in checks.items():
  for term in terms:need(term in qs[k],'Substance '+k+' '+term)
 fs=read(D/'findings.json');ids=['BCA'+str(i) for i in range(1,6)];need(fs['research_only'] and [x['id'] for x in fs['rows']]==ids,'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=set(qs),'Finding references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 pr=read(D/'process.json');need(pr['reported_ordered_aggregate_penalty_AUD']-pr['proposed_aggregate_penalty_AUD']==10000000 and pr['reported_deceased_estates_penalty_AUD']==35000000 and pr['reported_remediation_AUD']==3800000,'Scope of amounts');need(pr['ANZ_reported_changes_completed']==16 and pr['ANZ_reported_changes_underway']==7,'Reported changes')
 need(not any(pr[k] for k in ['original_BCCC_decision_verified','original_BCCC_release_verified','original_BCCC_date_or_terms_verified','historical_code_charter_statute_verified','original_court_orders_verified','payment_verified','independent_implementation_verified','complete_remediation_verified','causal_effect_of_BCCC_sanction_verified','canonical_application']),'Non-inference')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==5 and sl['failed_captures']==sl['previously_stopped_source_requests']==sl['denied_source_retries']==0 and sl['new_access_denials']==len(sl['new_denials'])==2,'Coverage and denials');need(all(x['status']=='403 Forbidden' for x in sl['new_denials']),'Denied target status');need(not any(sl[k] for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 need(not ({s['url'] for s in src['sources']}&{x['url'] for x in sl['new_denials']}),'No denied capture')
 gates=read(M/'13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Boundary');need(nxt['primary_lead'] in (T/'asic-ordered.html').read_text(),'Observed next primary link');pl=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in src['sources']},'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');pl.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':2121,'prior_safe_receipts_reproduced':prior==read(P/'verification.json'),'handover43_links_checked':301,'captured_primary_sources':5,'fresh_extractions':5,'PDF_page_anchors':2,'HTML_ranges':7,'visual_PDF_pages':1,'accepted_bounded_findings':5,'failed_captures':0,'new_access_denials':2,'denied_source_retries':0,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(pl),'limits':['Scoped inventory, not whole workspace/live database.','Original BCCC release/investigation denied and not reconstructed; independent ANZ/ASIC accounts only.','Issuer-reported changes and regulator-reported remediation/orders; no independent payment, full-population or causal outcome verification.','Original court reasons/orders, historical Code/Charter/statute and identity reconciliation unverified.','Current temporary captures, not historical originals or governed archives; date and issuer/subject distinctions preserved.','Assistant delegated acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
