# coding: utf-8
"""Scoped integrity and provenance validation; not independent legal review."""
from pathlib import Path
from datetime import date,datetime
import json,hashlib,subprocess,sys,re
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'aer-sapn-annual-pricing.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x,root=R):
  p=root/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Hash drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1484,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'nel','ner6','ner9','ner11'} and len(sources)==4,'Sources')
 verify(ss['retrieval_log']);logs=read(Path(ss['retrieval_log']['path']));need(len(logs)==4 and logs[0]['error']=='HTTP Error 403: Forbidden' and 'path' not in logs[0],'NEL failed capture')
 need([s['pages'] for s in sources if s['source_bytes_saved']]==[123,57,372],'PDF counts')
 fresh={}
 for s,l in zip(sources,logs):
  need(s['url']==l['url'] and not s['governed_archive'],'Source provenance')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b,'Retrieval chronology')
  if s['source_bytes_saved']:
   verify(s['pdf']);verify(s['text']);need(l['sha256']==s['pdf']['sha256'] and l['status']==200,'Capture success')
   raw=Path(s['pdf']['path']);txt=subprocess.check_output(['pdftotext','-layout',str(raw),'-']).decode();need(txt==Path(s['text']['path']).read_text(),'Fresh extraction '+s['id']);need('VERSION 227' in txt,'Edition header');fresh[s['id']]=txt.split('\f')
  else:need(s['id']=='nel' and not s['substantive_provisions_verified'] and not Path('/tmp/maw-sapn-law-20261103/nel.pdf').exists(),'NEL source limit')
 meta={m['id']:m for m in ss['edition_metadata']};target=date(2025,5,21)
 for key in ['ner-edition','nel-index']:need(date.fromisoformat(meta[key]['start_date'])<=target<=date.fromisoformat(meta[key]['end_date']),'Temporal containment '+key)
 need(meta['ner-edition']['version']==227 and meta['ner-next-edition']['start_date']=='2025-05-22','Version boundary')
 aa=read(D/'anchors.json');need(len(aa['rows'])==15 and len(aa['visual_review'])==4,'Anchor/visual scope');anchors={a['id'] for a in aa['rows']};need(len(anchors)==15,'Anchor ids')
 for a in aa['rows']:
  need(a['source_id'] in fresh and a['locator'] and a['analyst_observation'],'Anchor source');pg=fresh[a['source_id']][a['pdf_page']-1];need(hashlib.sha256(pg.encode()).hexdigest()==a['page_text_sha256'],'Page text hash '+a['id'])
 for v in aa['visual_review']:verify(v['image']);need(any(a['source_id']==v['source_id'] and a['pdf_page']==v['pdf_page'] for a in aa['rows']),'Visual reference')
 # Independent structural checks of the key page/requirement mapping.
 for sid,pg,tokens in [('ner6',87,['6.18.2','15','business days','3 months','initial pricing proposal']),('ner6',97,['6.18.8','Chapter','reasonable','tariff structure statement']),('ner6',98,['30 business days','as soon as practicable','6.11.3(b)','5 business days']),('ner11',282,['30 June','2025','basic export level'])]:
  for token in tokens:need(token in fresh[sid][pg-1],'Text anchor '+token)
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['SAPNL-F'+str(i) for i in range(1,7)] and all(v is False for k,v in fs.items() if k!='rows'),'Finding scope')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=anchors and set(f['metadata_ids'])<=set(meta) and f['qualification'],'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds preservation');need([x['finding_id'] for x in dec['rows']]==[f['id'] for f in fs['rows']] and all(x['status']=='accepted_bounded_research' and 'NEL verification incomplete' in x['scope'] for x in dec['rows']),'Bounded acceptance')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 fw=read(D/'framework.json');verify(fw['inherited_conflicts_ref']);verify(fw['prior_packet_ref']);cc=read(P/'comparison.json');need(fw['inherited_unresolved_discrepancies']==cc['inherited_unresolved_discrepancies'] and len(fw['inherited_unresolved_discrepancies'])==3 and all(not c['resolved'] for c in fw['inherited_unresolved_discrepancies']),'Inherited conflicts');need(fw['inherited_event_rows']==cc['event_rows'],'Inherited chronology');need(fw['NER_version']==227 and fw['target_date']=='2025-05-21' and fw['pricing_year'][0]==fw['case_control_period'][0]=='2025-07-01','Case dates');need(fw['research_only'] and fw['canonical_edges_proposed']==[],'Research only')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_downloads']==3 and sl['failed_downloads']==1 and len(sl['new_access_denials'])==2,'Access accounting');need(not any(sl[k] for k in ['failed_downloads_retried','prior_AER_targets_retried','denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['full_requested_NEL_NER_verification_complete','application_authorized','research_register_changes','user_decision_required_now']),'Completion limits')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' not in link:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'handover_links_checked_via_predecessor':163,'NER_PDF_hashes_and_fresh_extractions_checked':3,'selected_page_hashes_checked':15,'visual_pages_reviewed':4,'reference_only_edition_metadata_records':3,'NEL_substantive_verification_complete':False,'new_denied_targets_stopped':2,'inherited_discrepancies_preserved_exactly':3,'accepted_bounded_findings':6,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped inventory, not full workspace/live database audit.','NER working copies in /tmp are not governed archives; edition metadata is reference-only.','NEL download403: only prior edition/contents observations, no substantive NEL verification.','Selected transitions and four visual pages only; no exhaustive law/model compliance or implementation audit.','No individual user or independent review; delegated bounded research acceptance.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
