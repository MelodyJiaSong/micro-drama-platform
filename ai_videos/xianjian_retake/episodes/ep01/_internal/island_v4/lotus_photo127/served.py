from base import *
U=Z;shots=read(H/"track.json")["shots"];H=F;write=dump
import requests,concurrent.futures
meta=read(U/'preview.json' if (U/'preview.json').exists() else H/'metadata.json')
def fetch(f):
 r=requests.get('http://127.0.0.1:8766/api/media',params={'path':f['path'],'v':int(f['sha256'][:12],16)},timeout=20);r.raise_for_status()
 sh=hashlib.sha256(r.content).hexdigest()
 assert sh==f['sha256'],(f['path'],len(r.content))
 return sh
with concurrent.futures.ThreadPoolExecutor(7)as pool:
 hashes=list(pool.map(fetch,[f for g in meta['seedance']['groups']for f in g['inputs']]))
write(H/'served.json',hashes);print('verified local inputs',len(hashes))
