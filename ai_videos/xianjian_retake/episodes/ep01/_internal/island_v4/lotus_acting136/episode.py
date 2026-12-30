from pathlib import Path
from collections import Counter, defaultdict
import json, subprocess as sp, sys, copy, hashlib
u=Path(__file__).resolve().parent.relative_to(Path.cwd())
i=u.parent; e=i.parents[1];d=e.parents[1];p=e/'previews';w=i/'lotus_trim134';out=i/'lotus_texture133';l=i/'lotus_retake133'
def read(f):return json.loads(Path(f).read_text('utf-8-sig'))
def write(f,z):Path(f).write_text(json.dumps(z,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
def sha(f):
 with Path(f).open('rb')as o:return hashlib.file_digest(o,'sha256').hexdigest()
def ff(*args):return sp.check_output(['ffmpeg','-v','error','-threads','4','-nostdin','-n',*map(str,args)])
def probe(f,*args):return json.loads(sp.check_output(['ffprobe','-v','error','-of','json',*args,str(f)]))
ref=p/'ep03_lotus_take134b';cur=read(ref/'preview.json');film=Path(cur['video']);clips=cur['items'];ct=[(round(x['t']*24),round(x['end']*24)) for x in clips];cgs=cur['seedance']['groups'];cgrp={q['item']:g for g in cgs for q in g['shots']};orig={j:j if j<=26 else j+6 for j in range(1,71)}
assert len(clips)==70 and ct[-1][-1]==3795 and cur['sha256']=='0cb2d40979e67736489d8d06e31c9ace17999f8b892f0acc36b1c85a374c2744'
sources={n:z for j,z in read(out/'sources.json').items()for n in orig if orig[n]==int(j)}
def label(n):return clips[n-1]['key'].replace('_',' ').upper()
def raw(n):return Path(sources[n]['video'])
def display(f):return f'{f//1440:02d}:{(f%1440)/24:05.2f}'
def location(n,preview=ref,info=cur):
 r=clips[n-1];return 'http://127.0.0.1:8766/episode-preview?path='+preview.as_posix()+'&v='+info['sha256'][:12]+'&scene='+r['chapter']+'&shot='+r['shot']
