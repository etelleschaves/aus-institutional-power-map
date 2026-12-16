from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'defence-sa-july-grants-and-water-law-retry.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(x,s):
  if not x:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3954,'3954 scoped inventory')
 for x in base:verify(x)
 sp=importlib.util.spec_from_file_location('safe_defence_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v154.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3951 and hv['local_links_checked']==1122,'H154 receipt')
 for x in hv['output_files']:verify(x)
 verify(hv['safe_predecessor_packet_ref'])
 for x in hv['local_link_targets']:need((R/x).is_file(),'H154 link '+x)
 ss=read(D/'sources.json')['sources'];sids={x['id'] for x in ss};urls={x['url'] for x in ss};need(len(ss)==len(sids)==len(urls)==6,'Six source identities')
 readable=[x for x in ss if x['readable_primary_content']];fails=[x['failed_request'] for x in ss if x['failed_request']];need(len(readable)==4 and len(fails)==2 and all(x['substantive_content_read'] for x in readable),'Four readable publications,two denied')
 need([x['id'] for x in ss]==['Minister-July2025','GO6892','GA477972','OTA-process2025','OTA-summary2025','OTA-family'],'Exact identities')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No source archive')
 for x in fails:need(x['status']=='tool_reported_403_forbidden' and x['tool_reported_status_code']==403 and x['observed_origin_HTTP_status'] is None and x['attempts']==1 and not x['substantive_content_read'] and not x['retry_or_alternate_route_used'],'403 tool denial provenance,no origin status/body/retry')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==12 and aa['visual_review']==[],'Twelve locators,no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Reference-only anchor')
 f=read(D/'findings.json');ids=['CG1','CG2','CG3','OD1','OD2','OD3','OD4','OD5'];need(f['research_only'] and [x['id'] for x in f['rows']]==ids,'Eight bounded findings')
 for k in ['agenda_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Qualified anchored findings')
 need(not f['original_grant_instrument_verified'] and not f['applicable_2025_guideline_body_verified'] and all(x is False for x in f['stage_boundaries'].values()),'No agreement/payment/identity/legal/causal upgrades')
 c=f['grant_publication_comparison'];oldr=read(P/'findings.json')['announced_recipients'];need(len(c)==4,'Four announcement matches')
 for x,y in zip(c,oldr):need(x['state_notice_name']==y['name_as_published'] and x['announced_amount_AUD']==y['amount_AUD'] and x['same_reported_amount_and_purpose'] and not x['canonical_identity_or_alias_verified'],'Publication match,not canonical identity')
 need([x['Commonwealth_release_name'] for x in c]==['Fleet Space Technologies','Aerobond Defence','Silentium Defence Trading Pty Ltd','SOIO Pty Ltd'],'Commonwealth names retained')
 dm=f['donation_metrics'];need(dm=={'activity_year':2025,'publication_date_stated':'2026-02-25','potential_donors_approx':1670,'requests_approx':1500,'family_agreements':790,'deceased_donors':557,'consenting_not_donated':233,'reported_consent_percent':53,'organ_recipients':1438,'new_registrations':147969,'living_kidney_donors':230,'ANZKX_donors':53,'eye_donors':1677,'tissue_donors':332,'corneal_transplant_recipients':2757},'Reported2025 metrics distinct units and date')
 calc=f['calculations'];need(dm['family_agreements']-dm['deceased_donors']==calc['consent_gap']==233 and round(100*dm['family_agreements']/dm['requests_approx'])==calc['rounded_consent_percent']==53,'Gap and approximate-denominator ratio')
 need(sum(x['announced_amount_AUD'] for x in c)==calc['reported_amount_sum_AUD']==1947746,'Announcement amount match')
 st=f['state_table'];need(len(st)==8 and len({x['state'] for x in st})==8,'Eight state/territory rows')
 for key,ck,total in [('deceased_donors','sum_state_donors',557),('recipient_origin_count','sum_recipient_origin_counts',1438),('new_registrations','sum_new_registrations',147969)]:need(sum(x[key] for x in st)==calc[ck]==total,'Table subtotal '+key)
 need({x['state'] for x in st if x['living_donors'] is None}=={'ACT','NT','Tas'},'Dashes preserved,not zeros or residence claim')
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Preserved decision boundary '+k)
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'All11holds,honest attribution')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded assistant decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_patient_or_portal_accessed','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==sl['queries_count']==16 and sl['query_calls']==5 and sl['queries_by_topic']=={'DIDG':14,'DonateLife':2},'Bounded topic search coverage')
 need(sl['guarded_source_operations']==8 and sl['unique_original_targets']==6 and sl['source_open_operations']==6 and sl['source_open_calls']==3 and sl['readable_primary_publications']==sl['selected_text_publications']==4,'Exact source operations')
 need(sl['failed_source_requests']==fails and sl['new_access_denials_through_tool']==2 and sl['new_technical_failures']==sl['failed_requests_repeated']==sl['inherited_stopped_targets_requested']==sl['source_bytes_saved']==sl['visual_pages_inspected']==0 and sl['visual_pages_requested']==2 and sl['visual_request_calls']==1,'Denials and unavailable rendering distinguished')
 for k in ['excluded_RSL_artifact_accessed','private_patient_or_portal_accessed','external_action','pending_current_task_actions']:need(sl[k] is False,'No prohibited action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['inherited_stops_checked']==116 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'All inherited preflight restrictions')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};seen_denials=set();ops=pf['source_operations'];need(len(ops)==8 and {x['url'] for x in ops}==urls,'All eight operations accounted for')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and x['url'] not in seen_denials and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==116 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard before each operation,no failed request repeated')
  if x['url'] in {y['url'] for y in fails}:seen_denials.add(x['url'])
 need(len(seen_denials)==2 and ops[6]['physical_pages_requested']==[1] and ops[7]['physical_pages_requested']==[2],'Two denial stops and selected screenshot scope')
 fu=[x['url'] for x in fails];need(n['do_not_blindly_retry']==on['do_not_blindly_retry']+fu and len(n['do_not_blindly_retry'])==118 and n['new_stopped_sources']==fu and n['new_stop_details']==fails and n['new_stopped_aliases']==n['new_domain_stops']==[],'116 inherited plus two new exact stops')
 for k in ['stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Retained '+k)
 vr=sl['new_unavailable_visual_requests'];need(len(vr)==2 and n['new_unavailable_visual_requests']==aa['unavailable_visual_requests']==vr and n['unavailable_visual_requests']==on['unavailable_visual_requests']+vr and len(n['unavailable_visual_requests'])==5,'Three inherited plus two new unavailable-render records')
 need(all(x['do_not_repeat'] and not x['visual_review_completed'] and not x['retry_or_alternate_render_used'] for x in vr),'No fabricated visual review')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Completed bounded task,all inherited holds/water gaps')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen output pins')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1122,'local_links_checked':len(links),'source_identities':6,'readable_primary_publications':4,'source_operations_preflight_checked':8,'original_source_opens':6,'queries':16,'query_calls':5,'new_tool_reported403_denials':2,'failed_requests_repeated':0,'new_stopped_primary_targets':2,'total_stopped_primary_targets':118,'equivalent_aliases':4,'new_unavailable_visual_records':2,'total_unavailable_visual_records':5,'visual_pages_requested':2,'visual_pages_inspected':0,'manual_locators':12,'accepted_bounded_findings':8,'Commonwealth_publication_matches':4,'signed_award_or_historical_guideline_verified':False,'consent_gap':233,'rounded_approximate_consent_percent':53,'state_donor_sum':557,'state_recipient_origin_sum':1438,'state_new_registrations_sum':147969,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'pending_current_task_actions':False,'limits':['Scoped file/link checks and safe predecessor reproduction,not whole workspace/live database or independent legal/clinical assurance.','Commonwealth public announcement matches four entries; two denied GrantConnect originals stopped without recovery. Original grant instruments,applicable historical guideline bodies,delegation,legal identity,agreements,payments and delivery remain unverified. Search-only award fields not promoted.','DonateLife selected reference-only aggregates/guidance,not raw-data or clinical-outcome audit. Registration,family agreement,donors and recipients distinct;state recipients refer to donor origin. No statutory veto,unique-person sum,causal programme or individual-outcome inference.','2024 footer versus2025 data/publication statements unresolved. Two screenshots yielded no inspectable images;no visual review/retry or archive. Same-publisher factsheet replication is not independent corroboration.','Eight assistant mode2bounded dispositions,not individual user or independent review. All inherited holds,gates,stops,gaps and transfer uncertainty retained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
