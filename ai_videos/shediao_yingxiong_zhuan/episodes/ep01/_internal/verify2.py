from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import quote
import hashlib,json,subprocess as sp,concurrent.futures as cf
I=Path(__file__).resolve().parent
root=I.parent/'previews'
groups=json.loads((I/'v2/inputs.json').read_text('utf8'))
def read(x):
 p=x['path'];u='http://127.0.0.1:8766/api/media?path='+quote(p,safe='')
 with urlopen(u,timeout=60)as req:
  b=req.read();assert hashlib.sha256(b).hexdigest()==x['sha256'],p
 return len(b)
def decode(p):
 req=Request('http://127.0.0.1:8766/api/media?path='+quote(p.relative_to(I.parents[4]).as_posix(),safe=''),headers={'Range':'bytes=0-255'})
 with urlopen(req,timeout=45)as resp:assert resp.status==206 and len(resp.read())==256
 o=sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,duration,nb_frames','-of','json',str(p)])
 x=json.loads(o)['streams'];assert int(x[0]['nb_frames'])==4353;assert len(x)==(1 if p.name=='white.mp4' else 2)
 sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','5','-i',str(p),'-f','null','-'],check=True)
 print(p.name,x,flush=True);return x
with cf.ThreadPoolExecutor(5)as pool:
 info=list(pool.map(read,[x for g in groups for x in g['inputs']]+[dict(path=x['source'],sha256=x['sha256'])for x in json.loads((I/'v2/selection.json').read_text('utf8'))]))
 print('verified files',len(info),sum(info),flush=True)
with cf.ThreadPoolExecutor(2)as pool:
 files=sorted(root.glob('*_v2/*.mp4'));assert len(files)==5
 qc=dict(zip([p.name for p in files],pool.map(decode,files)))
(I/'v2/playback.json').write_text(json.dumps(dict(http=len(info),streams=qc),indent=2),'utf8')