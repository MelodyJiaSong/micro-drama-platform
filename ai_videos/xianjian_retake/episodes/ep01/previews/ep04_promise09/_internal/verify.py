from base import *
import requests,concurrent.futures,subprocess as sp
d=json.loads((o/'preview.json').read_text('utf8'))
def check(pair):
 path,h=pair
 r=requests.get('http://127.0.0.1:8766/api/media',params={'path':path},timeout=30)
 return None if r.status_code==200 and hashlib.sha256(r.content).hexdigest()==h else (r.status_code,path)
paths=[(g['promptPath'],g['promptSha256']) for g in d['seedance']['groups']]+[(r['path'],r['sha256']) for g in d['seedance']['groups'] for r in g['inputs']]+[(d['video'],d['sha256'])]
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
 bad=list(filter(None,pool.map(check,paths)));print(len(paths),len(bad),bad[:2])
def pcm(p):return sp.check_output(['ffmpeg','-loglevel','error','-i',p,'-vn','-f','s16le','-'])
a,b=pcm(j['audio']),pcm(v)
print('identical audio',len(a),len(b),a==b)

