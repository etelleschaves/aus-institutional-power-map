"""Local archival of successfully fetched, semantically checked HTML; no network."""
import argparse,hashlib,json,sys
from datetime import datetime,timezone
from html.parser import HTMLParser
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'power-map/system/src'))
from power_map.snapshot import capture_bytes

def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(ROOT)),'sha256':sha(p)}
class SemanticHTML(HTMLParser):
    def __init__(self):super().__init__();self.skip=0;self.parts=[];self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'):self.skip+=1
        if tag=='a':self.links.extend(v for k,v in attrs if k=='href')
    def handle_endtag(self,tag):
        if tag in ('script','style'):self.skip=max(0,self.skip-1)
    def handle_data(self,data):
        if not self.skip:self.parts.append(data)

def inspect(payload,target):
    p=SemanticHTML();p.feed(payload.decode('utf-8'));text=' '.join(' '.join(p.parts).split())
    matches=[{'phrase':s,'found':s in text} for s in target['phrases']]
    link_ok='required_href' not in target or target['required_href'] in p.links
    return {'ok':all(m['found'] for m in matches) and link_ok,'locator':target['locator'],'matches':matches,'required_link_found':link_ok,'normalized_semantic_text_sha256':hashlib.sha256(text.encode()).hexdigest(),'normalized_semantic_text_characters':len(text)}

def capture():
    if (HERE/'capture-receipt.json').exists():raise RuntimeError('Inspect receipt and validate; do not repeat capture')
    log=read(HERE/'retrieval-log.json');checks=read(HERE/'semantic-checks.json')['targets'];inv=read(HERE/'source-inventory.json')['sources'][0]
    for x in read(HERE/'preservation-baseline.json')['files']:
        if sha(ROOT/x['path'])!=x['sha256']:raise RuntimeError('Protected input drift: '+x['path'])
    records=[]
    for row in log['completed_responses']:
        payload=Path(row['temporary_path']).read_bytes();digest=hashlib.sha256(payload).hexdigest()
        assert digest==row['sha256']==inv['allowed_response_hashes'][row['id']] and len(payload)==row['bytes']
        result=inspect(payload,checks[row['id']]);assert result['ok'],row['id']
        metadata={'acquisition_kind':'fresh_public_http_response','requested_url':row['requested_url'],'effective_url':row['effective_url'],'http_status':row['http_status'],'response_content_type':row['content_type'],'request_started_at':row['request_started_at'],'response_received_at':row['retrieved_at'],'archived_at':datetime.now(timezone.utc).isoformat().replace('+00:00','Z'),'retrieved_at_meaning':'Completion of this newly recorded public HTTP response; not the time of any earlier research observation.','earlier_unarchived_page_retrieved_at':None,'research_source_id':row['id'],'semantic_check':result,'retriever_ref':log['retriever_ref'],'archiver_ref':pin(Path(__file__)),'retrieval_log_ref':pin(HERE/'retrieval-log.json'),'decision_ref':pin(HERE/'decisions.json'),'inventory_ref':pin(HERE/'source-inventory.json'),'copyright_attribution':'© Australian Capital Territory','licence_url':'https://creativecommons.org/licenses/by/4.0/','changes_to_payload':'none','embedded_assets_fetched':False,'scripts_executed':False,'endorsement_claimed':False,'ontology_version':'0.3.0'}
        m=capture_bytes(payload,data_root=HERE/'archive',catalog_source_id=inv['source_id'],canonical_url=row['requested_url'],retrieved_at=row['retrieved_at'],content_type='text/html',adapter_name='maw_act_register_html_capture',adapter_version='0.1.0',metadata=metadata)
        raw=HERE/'archive'/m['storage_path'];manifest=HERE/'archive/manifests'/f"{m['snapshot_id']}.json"
        records.append({'id':row['id'],'snapshot_id':m['snapshot_id'],'raw_ref':pin(raw),'manifest_ref':pin(manifest),'retrieved_at':row['retrieved_at'],'bytes':len(payload),'semantic_check':result})
    result={'recorded_on':'2026-11-03','status':'six_local_snapshots_complete_jacs_policy_download_blocked','records':records,'bytes_archived':sum(r['bytes'] for r in records),'failed_target':log['failure'],'retrieval_log_ref':pin(HERE/'retrieval-log.json'),'archiver_ref':pin(Path(__file__)),'uploads':0,'canonical_writes':0,'catalogue_writes':0,'holds_released':[]}
    (HERE/'capture-receipt.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'snapshots':len(records),'bytes':result['bytes_archived']}))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--capture',action='store_true');args=parser.parse_args()
    if not args.capture:parser.error('--capture required; use validate_packet.py for read-only checks')
    capture()
