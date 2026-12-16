# coding: utf-8
"""Offline scoped verification, not a determination of legal compliance or exercise."""
from pathlib import Path
from datetime import datetime,date
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'rba-inaugural-policy-decision.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):need((R/x['path']).is_file() and sha(R/x['path'])==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1437,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(len(sources)==len(ids)==4,'Sources');lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Retrieval log');logs=read(Path(lr['path']));need(len(logs)==2,'Downloads');texts={}
 for s,l in zip(sources[:2],logs):
  p=Path(s['path']);tp=Path(s['text_path']);need(sha(p)==s['sha256']==l['sha256'] and p.stat().st_size==s['bytes']==l['bytes'] and sha(tp)==s['text_sha256'],'Raw/text hashes '+s['id']);need(l['status']==200 and l['url']==l['final_url']==s['url'] and l['path']==s['path'] and not s['governed_archive'],'Provenance')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and s['response_started_at']==l['started_at'] and s['response_completed_at']==l['completed_at'],'Capture times')
  t=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode();need(t==tp.read_text(),'Fresh extraction '+s['id']);need(t.count('\f')==s['pdf_pages']=={'act32':97,'reform':48}[s['id']],'Page count');texts[s['id']]=t
 for s in sources[2:]:need(s['evidence_status']=='reference_only_browser_metadata' and not s['raw_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Metadata scope')
 aa=read(D/'anchors.json');need(len(aa['pdf_rows'])==22 and len(aa['visual_review'])==4,'Anchor scope');anchors=set()
 for x in aa['pdf_rows']:
  anchors.add(x['id']);need(digest(texts[x['source_id']].split('\f')[x['pdf_page']-1])==x['page_text_sha256'],'Page text '+x['id']);need(x['printed_page']==(None if x['pdf_page']==1 else x['pdf_page']-(8 if x['source_id']=='act32' else 4)),'Printed locator')
 for x in aa['visual_review']:need(sha(Path(x['image_path']))==x['image_sha256'],'Visual hash')
 need([(x['source_id'],x['pdf_page']) for x in aa['visual_review']]==[('reform',6),('reform',47),('act32',22),('act32',25)],'Visual scope')
 phrases=[('act32',1,'Compilation No. 32'),('act32',1,'C2025C00204 registered 13/03/2025'),('act32',11,'Secretary means the Secretary of the Department.'),('act32',13,'Governance Board is the accountable authority'),('act32',21,'Governor is to resolve any disagreements'),('act32',22,'having regard to the duties of the Governance Board'),('act32',25,'consult the Monetary Policy Board before doing anything'),('act32',25,'give rise to an action or other proceeding for damages'),('act32',28,'Governor is responsible for the day-to-day management'),('act32',31,'Governor is the Chair'),('act32',36,'constituted by 5 members'),('act32',47,'Treasurer must, by written instrument, appoint'),('act32',48,'at least one of the members'),('act32',54,'constituted by 7 members'),('act32',54,'remaining members of the Board at the meeting constitute a quorum'),('reform',5,'Assented to 29 November 2024'),('reform',6,'1 March 2025'),('reform',6,'Any information in column 3 of the table is not part of this Act.'),('reform',46,'transition time means the commencement of this Schedule.'),('reform',47,'in force immediately before the transition time'),('reform',47,'otherwise—as if the policy had been determined by the Governance Board'),('reform',48,'Treasurer may, by legislative instrument, make rules')]
 for sid,n,phrase in phrases:need(phrase in re.sub(r'\s+',' ',texts[sid].split('\f')[n-1]),'Provision '+sid+':'+str(n)+' '+phrase)
 fw=read(D/'framework.json');need(len(fw['version_rows'])==1 and len(fw['duty_rows'])==2 and fw['research_only'] and fw['no_case_compliance_determination'] and fw['canonical_edges_proposed']==[],'Framework scope')
 v=fw['version_rows'][0];need(v['identifier']=='C2025C00204' and v['compilation']==32 and v['target_dates']==['2025-03-31','2025-04-01'],'Version identity');need(all(date.fromisoformat(v['effective_from'])<=date.fromisoformat(d)<=date.fromisoformat(v['effective_to']) for d in v['target_dates']),'Temporal containment')
 reform=fw['reform'];need([reform[k] for k in ['assent','registration','commencement']]==['2024-11-29','2024-12-05','2025-03-01'] and reform['whole_act'] and not reform['proclamation_required_by_s2'] and reform['editorial_column3_not_part_of_Act'],'Commencement distinctions')
 need([x['section'] for x in fw['duty_rows']]==['9B(3)','10D(4)'] and [x['savings'] for x in fw['duty_rows']]==['9B(4)','10D(5)'],'Duty distinctions')
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['RBL-F'+str(i) for i in range(1,7)] and all(v is False for k,v in fs.items() if k!='rows'),'Finding limits')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=anchors and f['qualification'],'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Mode2 and holds');need([x['finding_id'] for x in dec['rows']]==[f['id'] for f in fs['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Acceptance rows')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['download_attempts']==logs and sl['successful_downloads']==2 and sl['failed_downloads']==0 and sl['new_access_denials']==[],'Coverage');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'No prohibited actions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[];md=(D/'README.md').read_text()
 for token in ['1,437','C2025C00204','1 March 2025','s9B(3)','s10D(4)','s25NC','December2023','22 text-page','four visual']:need(token in md,'Narrative '+token)
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',md):
  if '://' in link:need(link in {s['url'] for s in sources},'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Output inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Output receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'handover_links_checked_via_predecessor':156,'raw_source_hashes_and_fresh_extractions':2,'reference_only_metadata_pages':2,'selected_PDF_page_anchors':22,'selected_visual_page_hashes':4,'target_dates_checked_for_temporal_containment':2,'accepted_bounded_findings':6,'successful_downloads':2,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Scoped hash/link inventory, not full workspace/live database or legal audit.','Current temporary PDF working copies, not historical captures or governed archives; metadata reference-only.','Four selected visual pages, not whole-document audit.','No actual appointment, meeting compliance, consultation, policy-transition or implementation determination; transitional rules and PGPA instruments not exhaustively inventoried.','Assistant delegated acceptance, no individual user or independent review.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
