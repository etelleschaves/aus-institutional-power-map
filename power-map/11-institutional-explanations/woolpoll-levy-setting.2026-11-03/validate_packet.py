"""Scoped integrity and reference-only evidence-boundary checks; no network."""
from pathlib import Path
from datetime import datetime
import json,hashlib,re,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];M=R/'power-map';P=D.parent/'anz-deceased-estates-judgment.2026-11-03';T=Path('/tmp/maw-woolpoll-20261103');HD=M/'handover-overnight-v44.2026-11-03';H=M/'Project_handover_overnight_v44.2026-11-03.md'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2147,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 spec=importlib.util.spec_from_file_location('safe_woolpoll_predecessor',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe prior chain')
 hv=read(HD/'verification.json');need(hv['ok'] and hv['protected_files_checked']==2144,'Handover44 receipt')
 for x in hv['output_files']:verify(x)
 hl=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',H.read_text()):
  if '://' not in t:
   p=(M/t).resolve();need(p.is_file(),'Handover link '+t);hl.append(str(p.relative_to(R)))
 need(hl==hv['local_link_targets'] and len(hl)==307,'Handover links')
 src=read(D/'sources.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==7,'Attempt coverage');need(set(p.name for p in T.iterdir())=={'retrieval-log.json'},'No saved source bytes')
 for l in logs:
  need(l['status']=='failed; no retry' and 'Errno 8' in l['error'] and 'path' not in l and 'sha256' not in l,'DNS outcome')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Truthful attempt timestamps')
 sources=src['sources'];ids={s['id'] for s in sources};need(ids=={'result','vim','poll','ceo','rates','transition'},'Primary references')
 for s in sources:
  need(s['url']==next(l['url'] for l in logs if l['id']==s['id']) and s['url'].startswith(('https://www.wool.com/','https://www.agriculture.gov.au/')),'Source identity')
  need(s['evidence_status']=='reference_only_primary_web_reader' and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Evidence level')
 need(src['excluded_from_findings'][0]['url']==logs[-1]['url'] and logs[-1]['id']=='graphic','Excluded graphic')
 aa=read(D/'anchors.json');need(len(aa['manual_rows'])==12 and not aa['visual_review'],'Manual scope');an={a['id'] for a in aa['manual_rows']};pdfpages=set()
 for a in aa['manual_rows']:
  need(a['source_id'] in ids and a['locator'] and a['analyst_observation'] and not a['source_hash_bound'],'Manual locator')
  if a['source_id']=='vim':pdfpages.update(a['pdf_pages'])
 need(pdfpages=={2,4,5,6,8},'Five reference-only PDF pages')
 fs=read(D/'findings.json');fids=['WLP'+str(i) for i in range(1,7)];need(fs['research_only'] and [f['id'] for f in fs['rows']]==fids,'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=an,'Finding references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority holds')
 need([x['finding_id'] for x in dec['rows']]==fids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Delegated decisions')
 gates=read(M/'13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 pr=read(D/'process.json');need(pr['research_only'],'Research boundary');rp=pr['reported_poll'];need(rp['prior_rate_percent']==rp['winning_rate_percent']==1.5 and rp['after_preferences_percent_as_prose']==56 and rp['eligible_growers']==39762,'Reported values')
 need(rp['turnout_percent'] is None and rp['individual_voters_cast'] is None and rp['weighted_vote_unit_AUD']==100,'Voting units')
 for k in ['original_returning_officer_certificate_verified','result_graphic_visually_verified','statutory_process_independently_verified','original_rate_instrument_or_decision_verified','current_guidance_treated_as_historical_law','funding_agreement_verified','actual_levy_collection_or_AWI_receipt_verified','actual_matching_payment_verified','planned_cuts_or_consultation_completed_verified','causal_or_independent_industry_outcomes_verified','canonical_application']:need(pr[k] is False,'Non-inference '+k)
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==0 and sl['failed_captures']==7 and sl['PDF_screenshot_requests']==2 and sl['inspectable_screenshot_images']==0,'Attempt facts')
 need(all(sl[k]==0 for k in ['new_access_denials','previously_stopped_source_requests','denied_source_retries']),'No denial bypass')
 need(not any(sl[k] for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and nxt['do_not_blindly_retry']==[l['url'] for l in logs],'Next scope')
 pl=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in sources},'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+t);pl.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':2147,'prior_safe_receipts_reproduced':prior==read(P/'verification.json'),'handover44_links_checked':307,'reference_only_primary_texts':6,'manual_locators':12,'distinct_PDF_text_pages':5,'captured_primary_sources':0,'fresh_extractions':0,'visual_PDF_pages':0,'failed_captures':7,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':6,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(pl),'limits':['Scoped inventory, not whole workspace/live database.','Reference-only source text; no retained source bytes, source hashes, fresh extraction or visual review. Offline validation cannot reproduce source observations.','Seven DNS failures, no retries; two screenshot references lacked inspectable images.','Reported weighted poll, issuer forecasts and current administrative guidance; original legal implementation, tally/certificate, actual receipts, expenditure and outcomes unverified.','Assistant mode2 acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
