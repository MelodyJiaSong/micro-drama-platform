from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.parent/"lotus_photo127"))
from base import *
U=E/"previews/ep03_lotus_lab129";shots=read(H/"track.json")["shots"];H=I/"lotus_lab129";write=dump
import requests,concurrent.futures
meta=read(U/'preview.json' if (U/'preview.json').exists() else H/'metadata.json')
def fetch(f):
 r=requests.get('http://127.0.0.1:8766/api/media',params={'path':f['path'],'v':int(f['sha256'][:12],16)},timeout=100);r.raise_for_status()
 sh=hashlib.sha256(r.content).hexdigest()
 assert sh==f['sha256'],(f['path'],len(r.content))
 return sh
with concurrent.futures.ThreadPoolExecutor(3)as pool:
 hashes=list(pool.map(fetch,[f for o in meta['seedance']['groups']for g in [o,*o.get('alternatives',[])]for f in g['inputs']]))
write(H/'served.json',hashes);print('verified local inputs',len(hashes))
