"""Read-only verification of the approved scope and the web review record."""
from core import *
from tools import video_review as vr
from tools.scene_review import active
from tools.production_checklist import STATE
import urllib.request
K=H/'conform/review-ready'
scope=read(K/'scope.json')
marker=vr.active_file({'source':scope['source']})
key=marker.read_text('ascii')
record=vr.load(key);q=record['plan']
assert vr.current(key,q)and active(key,record)
assert q['source']==scope['source']and q['source_hash']==scope['sha256']==sha(Path(q['source']))
assert q['checklist']==sha(D/STATE) and read(D/STATE)['inputs'][q['source']]==q['source_hash']
assert (q['model'],q['ratio'],q['resolution'],q['total'])==('seedance2.5','16:9','720p',80)
base={g['id']:g for g in read(U/'preview.json')['seedance']['groups']}
assert len(q['rows'])==72 and [x['group']for x in q['rows']]==list(scope['groups'])
for r in q['rows']:
 gid=r['group'];g=base[gid]
 assert gid not in scope['keep']and r['inputs']==g['inputs'] and r['prompt']==Path(g['promptPath']).read_text('utf8')
 assert r['seconds']==g['seconds'] and r['reason']==scope['groups'][gid]
 for f in r['inputs']:assert sha(Path(f['path']))==f['sha256']
assert sum(r['seconds']for r in q['rows'])==scope['seconds']==289
url='http://127.0.0.1:8766/video-review/'+key
with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url,timeout=45)as response:
 body=response.read().decode('utf8')
 assert response.status==200
print(url, '72', '289', '720p', '5780',len(body),'receipt:',(marker.parent/key/'clicked.json').exists(),flush=True)
assert all(a in body for a in ('M003','M030','M031','M044','M080','720p','289'))
write(K/'review-link.json',dict(url=url,created=record['created'],digest=vr.fingerprint(record),source=q['source_hash'],seconds=scope['seconds'],groups=len(q['rows']),inputs=sum(len(r['inputs'])for r in q['rows'])))

