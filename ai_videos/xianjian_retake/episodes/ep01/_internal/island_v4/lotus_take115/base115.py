import sys, json, hashlib, shutil, time, datetime, os, uuid, subprocess as sp
from pathlib import Path
W=Path(__file__).resolve().parent
I=W.parent
E=I.parent.parent
D=E.parent.parent
R=D.parent.parent
sys.path.insert(0,str(R))
os.chdir(R)
V=I/'film109'
L=I/'lotus110'
J=I/'double110'
old=E/'previews/ep03_lotus110'
out=E/'previews/ep03_lotus112'
src=E/'previews/ep03_grove_final109/preview.json'
def rel(p):return Path(p).resolve().relative_to(R).as_posix()
def rd(p):return Path(p).read_text(encoding='utf8')
def read(p):return json.loads(rd(p))
def save(p,obj):
 p=Path(p);tmp=p.with_suffix('.part'+str(os.getpid()))
 tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8'); tmp.replace(p)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now():return datetime.datetime.now().astimezone().isoformat()
def probe(p):return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,duration,r_frame_rate:format=duration','-of','json',str(p)]))
def joined(g):return '\n'.join([g['prefix'],*[s['text']for s in g['shots']],g['suffix']])
Q=I/'ferry112'
N=I/'wind111'
prev=E/'previews/ep03_lotus112'
src=prev/'preview.json'
route=E/'previews/ep03_route112'
T=I/'lotusfilm113'
out=E/'previews/ep03_lotus114'
atlas=E/'previews/ep03_route114'
keys=[g['id']for g in read(src)['seedance']['groups']]

H=I/'half114'
F=D/'production_checklist.json'
