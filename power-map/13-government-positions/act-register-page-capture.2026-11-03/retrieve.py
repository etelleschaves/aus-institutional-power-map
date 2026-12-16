import json,hashlib,urllib.request
from datetime import datetime,timezone
from pathlib import Path
out=Path('/tmp/maw-act-register-pages-20261103');out.mkdir(exist_ok=True)
if (out/'retrieval.json').exists():raise RuntimeError('Inspect existing retrieval before repeat')
urls={'ACT-S1':'https://www.legislation.act.gov.au/a/1997-57/','ACT-S5':'https://www.legislation.act.gov.au/a/1930-21/','ACT-S9':'https://www.legislation.act.gov.au/ni/2024-323/','ACT-S11':'https://www.legislation.act.gov.au/ni/2019-766/','ACT-G2-INDEX':'https://www.legislation.act.gov.au/a/2001-14/','POLICY-REGISTER':'https://www.legislation.act.gov.au/Static/Footerlinks/Copyright/copyright.html','POLICY-JACS':'https://www.justice.act.gov.au/copyright'}
rows=[]
for sid,url in urls.items():
 start=datetime.now(timezone.utc).isoformat().replace('+00:00','Z')
 with urllib.request.urlopen(url,timeout=30) as response:
  data=response.read(8*1024*1024+1)
  if len(data)>8*1024*1024:raise RuntimeError('Response limit')
  end=datetime.now(timezone.utc).isoformat().replace('+00:00','Z')
  p=out/(sid+'.html');p.write_bytes(data)
  row={'id':sid,'requested_url':url,'effective_url':response.url,'http_status':response.status,'content_type':response.headers.get('Content-Type'),'request_started_at':start,'retrieved_at':end,'temporary_path':str(p),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
 rows.append(row)
 (out/'retrieval.json').write_text(json.dumps({'rows':rows},indent=2)+'\n')
 print(json.dumps(row))
