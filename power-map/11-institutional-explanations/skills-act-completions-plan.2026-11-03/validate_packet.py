# coding: utf-8
from pathlib import Path
from datetime import datetime
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];H=R/'power-map/handover-overnight-v26.2026-11-03';P=D.parent/'era-panel-statutory-framework.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1660,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior==read(P/'verification.json') and prior['ok'],'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1657 and hv['local_links_checked']==210,'v26 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');verify(ss['retrieval_log']);logs=read(R/ss['retrieval_log']['path']);need(len(logs)==2,'Retrievals');texts={};pages={}
 for s,l in zip(ss['sources'],logs):
  for k in ['source','extracted_text']:verify(s[k])
  p=R/s['source']['path'];need(s['retrieval']==l and s['url']==l['url']==l['final_url'] and l['status']==200 and l['content_type']=='application/pdf','Capture provenance')
  need(s['url'].startswith('https://federalfinancialrelations.gov.au/') and sha(p)==l['sha256'] and p.stat().st_size==l['bytes'] and not s['governed_archive'],'Capture integrity')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture time')
  fresh=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,check=True);tx=(R/s['extracted_text']['path']).read_text();need(fresh.stdout.decode()==tx and fresh.stderr.decode()==l['extraction_stderr']=='','Fresh extraction');texts[s['id']]=tx;pages[s['id']]=tx.split('\f');need(len(pages[s['id']])-1==s['pages'],'Page count')
 aa=read(D/'anchors.json');need(len(aa['rows'])==19 and len(aa['visual_review'])==6,'Anchor/visual count');ids=set()
 for x in aa['rows']:
  ids.add(x['id']);q=pages[x['source_id']][x['pdf_page_1_based']-1];need(hashlib.sha256(q.encode()).hexdigest()==x['page_text_sha256'],'Page '+x['id'])
 for x in aa['visual_review']:verify(x['render'])
 need(pages['act-plan'][14].strip()=='15 | P a g e','Signature extraction limit')
 def page(s,n):return re.sub(r'\s+',' ',pages[s][n-1])
 for n,terms in {4:['A15.','1 January 2024','whichever is later','Australian Capital Territory'],14:['A69.','by the end of September','Secretary, or equivalent office-holder'],15:['A76.','advise the Commonwealth Treasurer'],16:['30 June 2025','unless a later date is agreed'],17:['A89.','initial payment','written agreement','unspent funds'],26:['250.00 million','7.00','matched funding'],28:['A159.','National Cabinet'],32:['13 October 2023','20 / 10 / 2023']}.items():
  for term in terms:need(term in page('agreement',n),'Agreement anchor '+str(n)+' '+term)
 for n,terms in {1:['31 March and 30 September','assessed and accepted'],6:['Phase One: Scoping','Phase Two: Implementation'],12:['overall VET budget','Final payments','does not align'],13:['ACT Deputy Director-General','31 March 2026','31 March 2027'],14:['ACT Deputy Director-General','31 March 2028','31 December 2028']}.items():
  for term in terms:need(term in page('act-plan',n),'Plan anchor '+str(n)+' '+term)
 m=read(D/'mechanism.json');need(sum(x['each_government'] for x in m['actions'])==sum(m['annual_each_government'].values())==sum(x['value_up_to'] for x in m['commonwealth_milestones'])==m['each_government_total']==7000000,'Three funding reconciliations');need(m['combined_planned_total']==2*m['each_government_total']==14000000,'Combined planned funds')
 for x in m['actions']:need(page('act-plan',x['page']).count(format(x['each_government'],','))==2,'Action pair '+x['name'])
 for v in set(m['annual_each_government'].values()):need(page('act-plan',12).count(format(v,','))==(4 if v==2191000 else 2),'Annual pair '+str(v))
 for x in m['commonwealth_milestones']:
  tx=page('act-plan',13 if x['number']<=3 else 14);need(format(x['value_up_to'],',') in tx,'Milestone amount')
 need(m['commonwealth_milestones'][0]['value_up_to']+m['commonwealth_milestones'][1]['value_up_to']==m['annual_each_government']['2025-26'],'First-year split')
 fs=read(D/'findings.json');fids=[x['id'] for x in fs['rows']];need(fids==['NSA-F'+str(i) for i in range(1,8)] and fs['research_only'] and not any(fs[k] for k in ['actual_payment_verified','implementation_or_effectiveness_verified','statutory_authority_independently_verified']),'Finding scope')
 for f in fs['rows']:need(set(f['anchor_ids'])<=ids and bool(f['qualification']),'Finding anchors')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==fids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Accepted scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 sl=read(D/'search-log.json');need(sl['successful_captures']==logs and len(sl['new_access_denials'])==1,'Search provenance');den=sl['new_access_denials'][0];need(den['target']=='https://integrity.nt.gov.au/publications' and den['saved_source_bytes']==0 and den['result']=='HTTP 403 Forbidden','New stop');need(not any(sl[k] for k in ['denied_targets_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Action limits')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['user_decision_required_now'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in [s['url'] for s in ss['sources']],'Source citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision26_links_checked':210,'official_PDF_captures_verified':2,'fresh_extractions_reproduced':2,'source_PDF_pages':[41,15],'page_anchors_verified':19,'visual_pages_reviewed':6,'funding_presentations_reconciled':3,'accepted_bounded_findings':7,'actual_payments_or_implementation_verified':False,'new_access_denials_recorded':1,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped preservation, not full workspace or live database audit.','Current temporary PDF/text/render captures, not governed archives.','Selected visual review; no forensic signature authentication or full counterpart/amendment audit.','August signatures and conditional June deadline retain unresolved earlier-agreement/extension evidence.','No payment, matched expenditure, milestone acceptance, implementation or causal effectiveness established.','No independent statutory funding/appropriation or enforceability analysis.','NT index HTTP403 stopped without report content or absence inference.','Assistant delegated acceptance; no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
