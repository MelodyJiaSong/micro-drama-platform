from pathlib import Path
import json, hashlib, tempfile, shutil, subprocess as sp
from PIL import Image
w=Path(__file__).resolve().parent
p=Path('Pal98/_capture').resolve()
g=w.parents[4]/'0_research/game_capture/_internal/G001/r01/raw'
def shot(q,tmp,f,seq):
 q.stdin.write(('V0\n'+seq+'\nP\n?\n').encode());q.stdin.flush()
 info=None
 while True:
  v=q.stdout.readline()
  if not v:raise ValueError('recorder ended')
  if v.startswith(b'@'):info=list(map(int,v[1:].split()))
  if v.strip()==b'.':break
 if info is None:raise ValueError('no state')
 b=(tmp/'screen.pal').read_bytes()
 img=Image.frombytes('P',(320,200),b[1024:]);img.putpalette(bytes(v for j,v in enumerate(b[:1024]) if j%4!=3))
 img.convert('RGB').save(f)
 return dict(frame=f.name,seq=seq,map=info[1],x=info[2],y=info[3],u=(info[2]+2*info[3])/32,v=(2*info[3]-info[2])/32,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
def run(name,actions,slot=1,checkpoint=None,maps=(2,),warmup=()):
 out=w/'game'/name;out.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=w) as tmp:
  tmp=Path(tmp)
  for a in (p/'run').iterdir():
   if a.suffix.lower() in ('.mkf','.msg') or a.name.lower()=='word.dat':(tmp/a.name).hardlink_to(a)
  if slot:shutil.copyfile(checkpoint or g/'1.rpg',tmp/'1.rpg')
  with sp.Popen([p/'pal_rec.exe',str(slot),'0'],cwd=tmp,bufsize=0,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.DEVNULL) as q:
   data=[]
   try:
    if slot:actions=['\n'.join(['R','G....',*('G'+i+'....' for i in warmup)])]+['G'+a+'....' for a in actions]
    for i,a in enumerate(actions):
     r=shot(q,tmp,out/f'{i:02}.png',a);data.append(r)
     if slot and r['map'] not in maps:break
   finally:
    if q.poll() is None:q.stdin.write(b'Q\n');q.stdin.flush()
   (out/'walk.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
   print(name,[(r['frame'][:2],r['u'],r['v'])for r in data],flush=True)
if __name__=='__main__':
 inp=(g/'inputs.txt').read_text().splitlines()
 run('fresh',['\n'.join(inp[:26]),*inp[26:-2]],0)
 run('west',['222','11111','22222','22222','22','3333','3333','000','000','000','000'])
 run('east',['222','33333','2222','2222','2222','2222','1111','000','333','0000','0000'])
