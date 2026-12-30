from units import *
import urllib.request,re
from tools.scene_review import active
st=status();scope=read(K/'review-ready/scope.json')
assert st['accepted']==16 and st['left']==55 and set(st['stopped'])=={'M023'}
failed=read(W/'status_M023_1798204891.json')
assert failed['state']=='upload_failed' and failed['gen_status']=='fail'and failed.get('credit_count') is None
assert read(folder/'4.recovery.json')['receipt']['submit_id']==read(W/'M010/receipt.json')['receipt']['submit_id']
assert (folder/'recovery.json').is_file() and not (folder/'16.recovery.json').exists()
assert q['checklist']==sha(D/'production_checklist.json')
remaining="""M023 M024 M025 M026 M027 M028 M029 M030 M031 M032 M033 M034 M035 M036 M037 M038 M039 M040
M041 M042 M043 M044 M045 M046 M047 M048 M049 M052 M053 M054 M055 M056 M057 M058 M059 M060
M061 M062 M063 M064 M065 M066 M067 M068 M069 M070 M071 M072 M073 M074 M075 M076 M077 M078 M079 M080""".split()
assert remaining==[x['group']for x in rows[16:]]
assert set(remaining).isdisjoint(st['byid'])and set(remaining).isdisjoint(cache)
assert all(x['reason']==scope['groups'][x['group']]for x in rows)
dest=W/'remaining';dest.mkdir(exist_ok=True);brief=dest/'scope.json'
if not brief.exists():
 write(brief,dict(source=q['source'],sha256=q['source_hash'],prior=bid,priorReceipt=st,keep=sorted(cache),uploadFailedOnly=failed,groups={k:scope['groups'][k]for k in remaining}))
ref=dest/'review-link.json'
if not ref.exists():
 assert vr.current(bid,q)
 args=[sys.executable,'tools/video_review.py',scope['source']]
 for k in remaining:args.extend(['--group',k+'='+scope['groups'][k]])
 rr=sp.run(args,text=True,encoding='utf8',capture_output=True)
 if rr.returncode:raise ValueError(rr.stderr[-440:])
 url=re.search('http://127.0.0.1:8766/video-review/[a-f0-9]{32}',rr.stdout)[0];batch=url.split('/')[-1]
 rec=vr.load(batch)
 write(ref,dict(url=url,created=rec['created'],digest=vr.fingerprint(rec),source=q['source_hash'],seconds=sum(z['seconds']for z in rec['plan']['rows']),groups=len(rec['plan']['rows']),inputs=sum(len(z['inputs'])for z in rec['plan']['rows'])))
data=read(ref);batch=data['url'].split('/')[-1];rec=vr.load(batch)
assert rec['plan']==dict(q,rows=rows[16:])
assert vr.current(batch,rec['plan'])and active(batch,rec)and vr.fingerprint(rec)==data['digest']
assert not (vr.QUEUE/batch/'clicked.json').is_file()
with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(data['url'],timeout=100)as r:
 html=r.read().decode('utf8')
 assert r.status==200 and all(x in html for x in remaining)
 print(r.status,len(html),data,flush=True)
