from pathlib import Path
from collections import Counter
import json, hashlib, sys, copy, subprocess as sp, re
import numpy as np
import soundfile as sf
w=Path(__file__).resolve().parent.relative_to(Path.cwd())
i=w.parent
e=i.parent.parent
p=e/'previews'
out=i/'lotus_texture133'
old=p/'ep03_lotus_take133'
def read(f):return json.loads(Path(f).read_text(encoding='utf-8-sig'))
def write(f,d):f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
def sha(f):
 with Path(f).open('rb') as a:return hashlib.file_digest(a,'sha256').hexdigest()
def run(*args):return sp.check_output(['ffmpeg','-threads','4','-nostdin','-v','error','-n',*map(str,args)])
def probe(f,*args):return json.loads(sp.check_output(['ffprobe','-v','error','-of','json',*args,str(f)]))
s=read(old/'preview.json')
mov=Path(s['video'])
assert sha(mov)==s['sha256']=='fd515dc10c7d00e6e491bbfb91afc2f15a01d4480bf12f21e1fe2184175028b0'
items=s['items']
ords={r['item']:g for g in s['seedance']['groups'] for r in g['shots']}
slots=[(round(r['t']*24),round(r['end']*24)) for r in items]
assert len(slots)==76 and slots[25][1]==1380 and slots[30][0]==1622 and slots[32][0]==1755 and slots[-1][1]==4170
assert [t['key'] for t in items[26:32]]==['s34_st30','s34_st33','s34_st34','s34_st35','s35_st2','s35_st8']
a=1380
opts={'A':(1622,31,'ep03_lotus_take134','仅删莲子支线'),'B':(1755,33,'ep03_lotus_take134b','水花直切第二尊')}
flags=[14,15,23,24,25,30,31,32,40,41,43,47,48,52,53,55,62]
light=[20,29,34,35,49,64]
def kept(m):return [n for n in range(1,77) if not 27<=n<opts[m][1]]
def budget(m):
 remain=[n for n in flags if n in kept(m)];others=[n for n in light if n in kept(m)]
 assert (items[46]['key'],items[47]['key'])==('s36_st17','s36_st18')
 req=[dict(shotKeys=[items[q-1]['key'] for q in ([47,48] if n==47 else [n])],seconds=4,estimatedCredits=80) for n in remain if n!=48]
 return dict(flaggedShots=len(remain),editSeconds=sum(slots[n-1][1]-slots[n-1][0] for n in remain)/24,requests=len(req),generatedSeconds=4*len(req),estimatedCredits=80*len(req),savedVs133=1280-80*len(req),secondaryOnly=[items[n-1]['key']for n in others],proposed=req,submitted=False,charged=0)
