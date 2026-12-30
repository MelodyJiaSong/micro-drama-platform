from pathlib import Path
import sys,json,base64,hashlib,subprocess as sp,copy
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];a=d/'_internal/input_completion';q=d/'previews/local_ep03_s8_five104';old=d/'previews/local_ep03_s8'
sys.path.insert(0,str(Path.cwd()))
def read(f):return json.loads(f.read_bytes())
def save(f,data):f.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
q.mkdir(exist_ok=True)
z=read(old/'audio_preview.json')
assert sha(old/'audio_preview.json')=='b691ee82e95d77754c9e0dae6e00af6ff83ab65f5670078cdb04623fae35fc26'
import urllib.request,urllib.parse
from tools import shot_take
url='http://127.0.0.1:8766/api/media?path='
z=read(d/'previews/local_ep03_s8_five104c/audio_preview.json')
refs={r['path']:r for g in z['seedance']['groups']for r in g['inputs']}
for path,r in refs.items():
 with urllib.request.urlopen(url+urllib.parse.quote(path,safe=''),timeout=8) as res:
  assert hashlib.sha256(res.read()).hexdigest()==r['sha256'],path
print('served bytes verified',len(refs))
print('filming',shot_take.filming_checks(d.resolve(),['ep1_s8_st'+str(i) for i in range(1,6)]))
print('review gate',shot_take.shot_pack.es.settings(d.parents[1].resolve()).get('review_gate'))

