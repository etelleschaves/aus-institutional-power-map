# coding: utf-8
from pathlib import Path
from datetime import datetime
from decimal import Decimal
from html.parser import HTMLParser
import json,hashlib,re,subprocess,sys,openpyxl
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'fofa-historical-disallowance-framework.2026-11-03';H=R/'power-map/handover-overnight-v23.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class Extract(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip-=1
 def handle_data(self,s):
  if not self.skip:self.parts.append(s)
def amounts(s):return [Decimal(x.replace(',','')) for x in re.findall(r'\$([\d,]+\.\d{2})',s)]
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1596,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1593 and hv['local_links_checked']==197 and hv['dated_case_packets_indexed']==76,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');sources=ss['sources'];need([s['id'] for s in sources]==['initial','final','report','register','determination'],'Source IDs');logs=[];texts={};pages={};source_by_id={s['id']:s for s in sources}
 for x in ss['retrieval_logs']:verify(x);logs+=read(Path(x['path']))
 need(len(logs)==5,'Capture count')
 for s,l in zip(sources,logs):
  need(s['url']==l['url'] and s['url'].startswith('https://www.aec.gov.au/') and s['retrieval']==l and l['status']==200 and not s['governed_archive'],'Source/capture status')
  verify(s['source']);p=Path(s['source']['path']);need(l['path']==str(p) and l['sha256']==sha(p) and l['bytes']==p.stat().st_size,'Capture metadata')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture chronology')
  if 'extracted_text' in s:
   verify(s['extracted_text']);tx=Path(s['extracted_text']['path']).read_text()
   if p.suffix=='.pdf':fresh=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode();pages[s['id']]=tx.split('\f')
   else:
    ex=Extract();ex.feed(p.read_text());fresh=re.sub(r'\s+',' ',' '.join(ex.parts)).strip()
   need(fresh==tx,'Fresh extraction '+s['id']);texts[s['id']]=tx
 refs=ss['reference_only_discovery_pages'];need(len(refs)==2 and all(not s['source_bytes_saved'] for s in refs),'Reference-only discovery limits')
 aa=read(D/'anchors.json');need(len(aa['HTML_rows'])==4 and len(aa['PDF_rows'])==11 and len(aa['visual_review'])==5,'Anchor/visual count');anchors={a['id'] for a in aa['HTML_rows']+aa['PDF_rows']}|{'workbook-C32','workbook-A1'}
 for a in aa['HTML_rows']:
  tx=texts[a['source_id']];start=tx.index(a['start_marker']);end=tx.index(a['end_marker'],start+len(a['start_marker']));q=tx[start:end].strip();need(start==a['start_character'] and start+len(q)==a['end_character_exclusive'] and q==a['excerpt'] and hashlib.sha256(q.encode()).hexdigest()==a['excerpt_sha256'],'HTML anchor '+a['id'])
 for a in aa['PDF_rows']:
  page=pages[a['source_id']][a['pdf_page_one_based']-1];need(hashlib.sha256(page.encode()).hexdigest()==a['extracted_page_sha256'],'PDF page '+a['id'])
 for v in aa['visual_review']:
  verify(v['render']);need((v['source_id'],v['pdf_page_one_based']) in [('report',13),('report',15),('report',16),('report',37),('determination',1)] and v['reviewer']=='assistant','Visual scope')
 verify(ss['selected_workbook_cells']);wb=read(Path(ss['selected_workbook_cells']['path']));need(wb==aa['workbook'] and len(wb['cells'])==10 and wb['sheet']=='2022 Federal Election','Workbook provenance');w=openpyxl.load_workbook(source_by_id['register']['source']['path'],data_only=True);sheet=w[wb['sheet']]
 for c in wb['cells']:
  z=sheet[c['cell']];need(c['value']==z.value and c['hyperlink']==(z.hyperlink.target if z.hyperlink else None),'Workbook cell '+c['cell'])
 need(sheet['A32'].value=='Centre Alliance' and sheet['C32'].hyperlink.target==source_by_id['determination']['url'] and sheet['C32'].value=='Centre Alliance - Accepted in Whole - 10 August 2022','Exact determination crosswalk');need('02 October 2024' in sheet['A1'].value,'Sheet date')
 det=' '.join(texts['determination'].split());need('final election funding payment of $95,705.00' in det and '10 August 2022' in det and 'section 298C' in det and '298E(2)' in det and 'accepted in whole' in det,'Determination anchors')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['AECF-F'+str(i) for i in range(1,7)] and fs['published_determination_inspected'] and fs['reported_payment_chain_reconciled'] and all(v is False for k,v in fs.items() if k not in ['rows','published_determination_inspected','reported_payment_chain_reconciled']),'Finding scope')
 for f in fs['rows']:need(set(f['anchor_ids'])<=anchors and f['qualification'],'Finding refs')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([r['finding_id'] for r in dec['rows']]==fids and all(r['status']=='accepted_bounded_research' for r in dec['rows']),'Decision scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 me=read(D/'mechanism.json')
 for x in me['selection_refs']:verify(x)
 need(me['research_only'] and me['canonical_edges_proposed']==[] and not me['current_net_payment_or_absence_of_variations_claimed'],'Mechanism scope')
 ar=me['reconciliation'];a={k:Decimal(v) for k,v in ar.items() if k not in ['interpretation','party_rows','independent_rows']};need(a['automatic_payment']+a['final_determination']==a['reported_party_total']==Decimal('106361.00'),'Selected payment arithmetic');need(a['aggregate_automatic']+a['aggregate_claims']==a['aggregate_total']==a['party_total']+a['independent_total'],'Aggregate sums');need((ar['party_rows']+ar['independent_rows'])*a['automatic_payment']==a['aggregate_automatic'],'Automatic count arithmetic')
 tx=texts['final'];start=tx.index('Political parties Political Party');split=tx.index('Independent Candidates',start);end=tx.index('Media contact',split);party=amounts(tx[start:split]);ind=amounts(tx[split:end]);need(len(party)==27 and len(ind)==42 and sum(party[:-1])==party[-1]==a['party_total'] and sum(ind[:-1])==ind[-1]==a['independent_total'],'HTML row sums')
 pp=amounts(pages['report'][15]);ii=amounts(pages['report'][16]+pages['report'][17]);need(pp==party and ii==ind,'PDF vs HTML amount sequence');need(re.search(r'Centre Alliance\s+\$106,361.00',pages['report'][15]) is not None,'PDF selected party amount')
 need('31 March 2023' in pages['report'][8] and 'June 2023' in pages['report'][2] and 'not yet commenced' in pages['report'][36],'Temporal/review limits');need('2019 federal election' in pages['report'][8] and '7 November 2023 and 31 March 2023' in pages['report'][35],'Editorial anomalies retained')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==5 and sl['new_access_denials']==0 and sl['inherited_stops_preserved'],'Source boundaries');need(not any(sl[k] for k in ['denied_targets_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions','later_cases_or_recovery_history_searched']),'Action scope')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','user_decision_required_now']),'Next scope')
 links=[];urls={s['url'] for s in sources+refs}
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in urls,'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision23_links_checked':197,'official_raw_captures_verified':5,'fresh_HTML_PDF_extractions_reproduced':4,'exact_HTML_anchors_verified':4,'PDF_source_pages_hash_verified':11,'workbook_cells_verified':10,'visual_pages_reviewed':5,'payment_table_row_counts':[26,41],'HTML_PDF_amount_sequences_match':True,'Decimal_reconciliations_passed':True,'accepted_bounded_findings':6,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped inventory, not full workspace/live database audit.','Current temporary captures, not original-publication snapshots or governed archives.','Published determination and reported payment reconcile; no bank/expenditure or original-delegation verification.','Historical statutory framework only attributed to AEC pending independent legislative verification.','No complete later review/recovery history or current net-payment conclusion.','Two report editorial anomalies remain uncorrected text observations.','Assistant delegated acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
