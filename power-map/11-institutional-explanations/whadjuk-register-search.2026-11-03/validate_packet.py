# coding: utf-8
"""Offline integrity and provenance checks, not independent legal/register verification."""
from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'whadjuk-ilua-novation.2026-11-03'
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
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):need((R/x['path']).is_file() and sha(R/x['path'])==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1401,'Baseline')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt reproduction')
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(len(sources)==len(ids)==5,'Sources');texts={}
 for s in sources[:3]:need(s['evidence_status'].startswith('reference_only_') and not s['raw_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'] and s['viewed_on']=='2026-11-03','Reference-only limits')
 for s in sources[3:]:
  p=Path(s['path']);tp=Path(s['text_path']);need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'] and sha(tp)==s['text_sha256'],'Inherited hashes')
  x=Text();x.feed(p.read_text());t=re.sub(r'\s+',' ',' '.join(x.parts)).strip();need(t==tp.read_text(),'Fresh HTML extraction');texts[s['id']]=t;need(s['capture_status']=='inherited_working_capture_not_new_download' and not s['governed_archive'],'Inherited capture scope')
 ex=ss['failed_extract'];lr=ex['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Failure-log hash');logs=read(Path(lr['path']));need(len(logs)==1,'One download')
 l=logs[0];need(l['url']==ex['url'] and l['error']=='HTTP Error 403: Forbidden' and 'path' not in l and not Path('/tmp/maw-whadjuk-register-20261103/register-extract.pdf').exists() and not ex['retried_or_alternate_route'],'Denied/no bytes')
 a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b,'Actual attempt times')
 aa=read(D/'anchors.json');anchors=set();need(len(aa['html_rows'])==3 and len(aa['manual_reference_locators'])==3 and aa['pdf_rows']==aa['visual_review']==[],'Anchor scope')
 for x in aa['html_rows']:
  anchors.add(x['id']);t=texts[x['source_id']];i=t.rfind(x['start_marker']);j=t.find(x['end_marker'],i);need(i==x['start_character'] and j==x['end_character'] and i>=0 and j>i and hashlib.sha256(t[i:j].encode()).hexdigest()==x['text_sha256'],'HTML anchor '+x['id'])
 for x in aa['manual_reference_locators']:anchors.add(x['id']);need(x['source_id'] in ids and not x['raw_hash_bound'] and x['locator'],'Manual locator')
 need('17 October 2018' in texts['ilua-overview'] and all(x in texts['news'] for x in ['9 December 2022 On 6 December 2022','13 December 2022','Whadjuk Aboriginal Corporation']),'Source/date distinctions')
 ob=read(D/'register-observation.json');fields=ob['displayed_fields'];need(fields['Tribunal file no.']=='WI2017/015' and fields['Date registered']=='16/10/2018' and fields['ILUA type']=='Area Agreement' and ob['search']['value']=='Whadjuk' and ob['search']['matches_displayed']==1,'Observed record');need(ob['source_url']==sources[1]['url'] and ob['detail_attachments_visible']==[{'label':'ILUARegisterExport.pdf','url':ex['url']}],'Observed link');need(not any(ob[k] for k in ['novation_entry_or_notice_visible_in_reviewed_detail','absence_proven','detail_last_updated_date_verified','historical_or_current_legal_status_adjudicated']),'Observation limits')
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['WR-F'+str(i) for i in range(1,6)] and all(v is False for k,v in fs.items() if k!='rows'),'Findings limits')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=anchors and f['qualification'],'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Mode2 attribution/holds');need([x['finding_id'] for x in dec['rows']]==[f['id'] for f in fs['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Research decisions')
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and len(sl['official_register_searches'])==1 and sl['official_register_searches'][0]['matches_displayed']==1 and sl['download_attempts']==logs and sl['successful_downloads']==0 and sl['failed_downloads']==1 and len(sl['new_access_denials'])==1 and sl['new_access_denials'][0]['url']==ex['url'],'Search coverage');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'No forbidden actions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[];md=(D/'README.md').read_text()
 for token in ['WI2017/015','16 October 2018','17 October 2018','6 December 2022','HTTP 403','1,401']:need(token in md,'Narrative consistency '+token)
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',md):
  if '://' in link:need(link in {s['url'] for s in sources}|{ex['url']},'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt output hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'handover_links_checked_via_predecessor':147,'new_reference_only_observations':3,'new_raw_source_captures':0,'inherited_HTML_hashes_and_fresh_extractions':2,'inherited_HTML_range_anchors':3,'manual_reference_locators':3,'accepted_bounded_findings':5,'discovery_queries':3,'official_name_filter_searches':1,'displayed_matches':1,'HTTP_403_download_failures':1,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Browser fields and guidance are reference-only observations without saved raw source bytes. Validation checks internal consistency, not live register truth.','One result/detail and linked extract failure; not exhaustive history or proof of no amendment/novation.','No extract contents, executed deed or performance audit; 16/17 October date discrepancy unresolved.','Inherited captures are temporary working inputs, not new downloads or governed archives.','Scoped inventory and predecessor checks, not full workspace/live database or independent human/legal audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
