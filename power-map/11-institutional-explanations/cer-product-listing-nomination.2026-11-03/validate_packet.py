"""Bounded source, anchor, attribution and protected-state checks."""
from pathlib import Path
from datetime import datetime,date
from html.parser import HTMLParser
import json,hashlib,re,sys,subprocess
D=Path(__file__).resolve().parent;R=D.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class Text(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip-=1
 def handle_data(self,d):
  if not self.skip:self.parts.append(d)
def extract(p):
 x=Text();x.feed(p.read_text());return re.sub(r'\s+',' ',' '.join(x.parts)).strip()
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file(),'Missing '+x['path'])
  if p.is_file():need(sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1132,'Protected inventory')
 for x in base:verify(x)
 src=read(D/'sources.json');ss=src['sources'];need([s['id'] for s in ss]==['proposal','decision','consultation','report'],'Source inventory');texts={}
 for s in ss:
  p=Path(s['path']);t=Path(s['text_path']);need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw source hash');need(sha(t)==s['text_sha256'],'Derivative hash')
  fresh=subprocess.check_output(['pdftotext','-layout',str(p),'-'],text=True) if s['format']=='pdf' else extract(p);need(fresh==t.read_text(),'Fresh extraction');texts[s['id']]=fresh;need(datetime.fromisoformat(s['response_completed_at']).tzinfo is not None and not s['governed_archive'],'Capture/archive limit')
  if s['format']=='pdf':need(p.read_bytes().startswith(b'%PDF') and re.search(r'^Pages:\s+4$',subprocess.check_output(['pdfinfo',str(p)],text=True),re.M) is not None,'Valid four-page PDF')
 ref=src['retrieval_log'];need(sha(Path(ref['path']))==ref['sha256'],'Retrieval log hash');logs=read(Path(ref['path']));need(len(logs)==4,'Retrieval inventory')
 for s,l in zip(ss,logs):need(s['url']==l['url'] and s['sha256']==l['sha256'] and s['response_completed_at']==l['completed_at'] and l['status']==200,'Capture provenance')
 aa=read(D/'anchors.json');need(len(aa['rows'])==8 and len(aa['visual_reviews'])==aa['pdf_pages']==4,'Anchor/visual inventory');pages=texts['report'].split('\f');blocks={}
 for a in aa['rows']:
  if a['source_id']=='report':block=pages[a['physical_page']-1];need(a['physical_page']==a['printed_page'],'Page numbering')
  else:
   t=texts[a['source_id']];start=t.find(a['start_marker']);end=t.find(a['end_marker'],start);need(start==a['start_character'] and end==a['end_character'] and end>start,'HTML anchor boundaries');block=t[start:end]
  need(hashlib.sha256(block.encode()).hexdigest()==a['text_sha256'],'Anchor hash');blocks[a['id']]=block
 for v in aa['visual_reviews']:need(v['reviewed'] and sha(Path(v['path']))==v['sha256'],'Reviewed render hash')
 need('Published 15 July 2024' in texts['proposal'] and '5 pm AEST 11 August 2024' in texts['proposal'],'Proposal dates');need('Published 31 October 2024' in texts['decision'] and 'On 31 October 2024, we confirmed' in texts['consultation'],'Outcome dates');need('We received 2 submissions' in texts['decision'] and 'We received 175 submissions' in texts['decision'],'Distinct reported counts');need('A total of 175 submissions' in pages[0] and 'Conclusion' in pages[3],'PDF count/conclusion');need('While not all themes' in pages[0],'Coverage qualification')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['PLB-F1','PLB-F2','PLB-F3','PLB-F4','PLB-F5'],'Findings inventory');need([x['assertion_type'] for x in f['rows']]==['observed','observed','declared','declared','declared'],'Statement types')
 for x in f['rows']:need(set(x['source_ids'])<=set(texts) and set(x['anchor_ids'])<=set(blocks) and bool(x['qualification']),'Finding evidence')
 dt=f['dates'];need(dt['proposal_publication']=='2024-07-15' and dt['nomination_confirmation_as_reported']==dt['decision_announcement_publication']=='2024-10-31','Date roles');need(dt['consultation_announced_close']=='2024-08-11T17:00:00+10:00' and all(dt[k] is None for k in ['executed_nomination_date','service_commencement','report_publication']),'Unknown dates retained');need(f['counts']=={'application_round_responses_as_reported':2,'affected_person_feedback_as_reported':175,'independently_recounted_original_submissions':False},'Count units');need(not any(f[x] for x in ['legal_delegation_classification_adjudicated','product_approval_or_certificate_event_verified','implementation_effectiveness_verified','stakeholder_causal_influence_verified']),'No inferred exercise/outcomes')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision coverage')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Holds/application boundary')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 log=read(D/'search-log.json');need(len(log['query_requests'])==5 and log['successful_downloads']==4 and log['new_access_denials']==[] and log['failed_downloads']==[],'Search inventory');need(not any(log[x] for x in ['prior_blocked_or_failed_targets_requested','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access bounds');nxt=read(D/'next-step.json');need(not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'],'Continuation boundary')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in ss},'Unregistered citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 h=read(R/'power-map/handover-overnight-v7.2026-11-03/verification.json')
 for x in h['output_files']:verify(x)
 for link in h['local_link_targets']:need((R/link).is_file(),'Broken handover link')
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'raw_primary_sources_hashed':4,'derived_text_hashes_and_fresh_extractions':4,'pdf_pages_and_reviewed_render_hashes':4,'claim_anchors_checked':8,'retrieval_log_hashes_checked':1,'accepted_bounded_findings':5,'local_links_checked':len(links),'handover_links_rechecked':len(h['local_link_targets']),'retained_holds':holds,'nsw_gates_unsatisfied':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Temporary source copies, not governed archives or whole-workspace/live-database assurance.','Reported nomination; no executed instrument or historical regulation verification.','No original-submission recount, individual product/certificate decision or performance outcome verification.','Visual review covers report pages, not original application/submission files or independent human review.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
