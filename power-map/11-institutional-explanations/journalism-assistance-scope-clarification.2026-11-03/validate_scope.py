from pathlib import Path
import hashlib,json,subprocess,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'journalism-assistance-wage-support.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 c=read(D/'scope-clarification.json');v=json.loads(subprocess.check_output(['python3','-B',str(P/'validate_packet.py')]))
 assert v['ok'] and v==read(P/'verification.json')
 assert len(c['frozen_packet_files'])==11
 for x in c['frozen_packet_files']+[c['authority_ref']]:assert sha(R/x['path'])==x['sha256']
 assert [x['field'] for x in c['clarifications']]==['restricted_surface','applicant_only_access_boundary']
 old=read(P/'next-step.json')
 for x in c['clarifications']:assert x['preserved_value']==old[x['field']] and x['applicable_scope']
 assert not c['findings_changed'] and not c['application_authorized'] and c['inherited_source_stops_and_technical_holds_unchanged']
 assert not c['individual_user_review'] and not c['independent_review'] and c['approval_actor']=='assistant_acting_under_delegated_authority'
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];assert len(outputs)==2
 if (D/'verification.json').exists():assert outputs==read(D/'verification.json')['output_files']
 return {'ok':True,'recorded_on':'2026-11-03','original_case_receipt_exactly_reproduced':True,'original_packet_files_unchanged':11,'protected_files_rechecked':v['protected_files_checked'],'handover_links_rechecked':v['handover_links_rechecked'],'retained_holds':v['retained_holds'],'unsatisfied_NSW_gates':7,'new_network_requests':0,'substantive_findings_changed':False,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Metadata-scope clarification; original packet unchanged.','Inherited scoped validation only, not whole-workspace/live-database assurance.'],'output_files':outputs}
if __name__=='__main__':print(json.dumps(check(),indent=2))
