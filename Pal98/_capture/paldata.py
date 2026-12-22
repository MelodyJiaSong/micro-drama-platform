from pathlib import Path
import ctypes as c, os, sys, re, struct, csv, json, subprocess, shutil, hashlib, time, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
here=Path(__file__).resolve().parent
game=here.parent
lib=game/'仙剑98_取材库'
def mkdir(p):
    p.mkdir(parents=True,exist_ok=True)
    return p
A,B,C,D,E=[mkdir(lib/x)for x in ['01_场景与建筑','02_配乐与音效','03_动画与实录','04_对白与剧情','05_通关记录']]
pre=mkdir(lib/'_浏览')
def rel(p):return str(p.relative_to(lib)).replace('\\','/')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def table(p,heads,rows):
    mkdir(p.parent)
    with p.open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(heads.split() if isinstance(heads,str) else heads);w.writerows(rows)
def jsonw(p,data):
    mkdir(p.parent)
    p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def txt(p,s):
    mkdir(p.parent)
    p.write_text(s,encoding='utf-8-sig')
def mkf(raw):
    if isinstance(raw,str):raw=(game/(raw+'.mkf')).read_bytes()
    off=struct.unpack_from('<%dI'%(struct.unpack_from('<I',raw)[0]//4),raw)
    return [raw[a:b] for a,b in zip(off,off[1:])]
codec=c.CDLL(str(here/'codec.dll'))
def yj(raw):
    if not raw:return b''
    n=struct.unpack_from('<I',raw)[0]
    assert n<=10000000,n
    dest=c.create_string_buffer(n+64)
    m=codec.YJ2_Decompress(raw+b'\0'*128,dest,n)
    if m!=n:raise ValueError((m,n,raw[:8]))
    return dest.raw[:n]
def ptr(a):
    if a is None:return None
    return c.c_void_p(a.ctypes.data)
pats=mkf('pat')
def pal(p=0,night=False):
    data=pats[p]
    start=768 if night and len(data)>768 else 0
    return (np.frombuffer(data[start:start+768],np.uint8)*4).tobytes()
def im(a,p=0,nt=False,alpha=None):
    z=Image.frombytes('P',(a.shape[1],a.shape[0]),a.tobytes())
    z.putpalette(pal(p,nt))
    if alpha is not None:
        z=z.convert('RGBA');z.putalpha(Image.fromarray(alpha))
    return z
def rle(d,idx=0):
    if not d:return
    if d[:4]==b'\x02\0\0\0':d=d[4:]
    if len(d)<4:return
    w,h=struct.unpack_from('<HH',d)
    if not (1<=w<=2048 and 1<=h<=2048):return
    a=np.zeros((h,w),dtype=np.uint8);b=np.zeros_like(a)
    k=codec.bitmap(d,len(d),ptr(a),ptr(b),w,h,0,0)
    if k<0:return
    return a,b
def sprites(d):
    if not d:return []
    n=struct.unpack_from('<H',d)[0]
    if 2*n>len(d) or n>4096:return []
    offsets=[x*2 if x*2!=0x18444 else 0x8444 for x in struct.unpack_from('<%dH'%n,d)]
    offsets.append(len(d))
    return [d[a:b] for a,b in zip(offsets,offsets[1:])if a<len(d) and b>a]
sss=mkf('sss');data=mkf('data')
scenes=[(0,0,0,0),*struct.iter_unpack('<4H',sss[1])]
ev=[(0,)*16,*struct.iter_unpack('<hHHhHHh9H',sss[0])]
obj=list(struct.iter_unpack('<7H',sss[2]))
scr=list(struct.iter_unpack('<4H',sss[4]))
offs=list(np.frombuffer(sss[3],'<u4'))
msgdata=(game/'M.msg').read_bytes()
msgs=[msgdata[i:j].decode('gbk','replace').strip('\0') for i,j in zip(offs,offs[1:])]
wd=(game/'Word.dat').read_bytes()
words=[wd[i:i+10].decode('gbk','replace').rstrip('\0 ') for i in range(0,len(wd),10)]
def events(s):
    return range(scenes[s][3]+1,scenes[s+1][3]+1)
def probe(p):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)],encoding='utf8'))
def ff(args):
    subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)
def metrics():
    print('scene,ev,obj,scr,txt',len(scenes),len(ev),len(obj),len(scr),len(msgs),sum(bool(x)for x in msgs),offs[-1],len(msgdata))
    print('gbk errors',[(i,m)for i,m in enumerate(msgs)if '�' in m][:10])
    print('scenes',scenes[:8],scenes[-7:]);print('msgs',list(enumerate(msgs[:24])))
    print('ids',[(i,x)for i,x in enumerate(words) if re.search('剑|酒|包|钓|水灵|符|主角|宝|香蕉|莲|钥匙|药|逍遥|月如|灵儿',x)])
    for name in ['map','gop','fbp','rgm','fire','f','abc','mgo','ball','mus','sounds','rng']:
        ar=mkf(name);print(name,len(ar),sum(bool(t)for t in ar),[i for i,x in enumerate(ar) if not x][:30])
    print(len(yj(mkf('map')[1])))
    print('missing MIDI',set(range(1,88))-{int(p.stem) for p in (game/'Musics').glob('*.mid')})
if __name__=='__main__':metrics()
