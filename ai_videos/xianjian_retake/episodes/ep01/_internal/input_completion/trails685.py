from base import *
import subprocess as sp,struct,shutil,tempfile
from PIL import Image
p=Path('Pal98/_capture').resolve()
dest=art/'_internal/stages/field685/routes';dest.mkdir(exist_ok=True)
g=d/'0_research/game_capture/_internal/_internal'
def run(job):
 f,t=job
 out=dest/f.parent.name/str(t);out.mkdir(exist_ok=True,parents=True)
 if (out/'trace.json').exists():return
 cmds=f.read_text().splitlines()
 trace=[]
 with tempfile.TemporaryDirectory(dir=dest) as tmp:
  tmp=Path(tmp)
  for a in (p/'run').iterdir():
   if a.suffix.lower() in ('.mkf','.msg') or a.name.lower()=='word.dat':(tmp/a.name).hardlink_to(a)
  shutil.copyfile(f.parent/'1.rpg',tmp/'1.rpg')
  with sp.Popen([p/'pal_rec.exe','1','0'],cwd=tmp,bufsize=0,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.DEVNULL) as q:
   try:
    batch=[]
    for i,c in enumerate(cmds):
     if not c or c[0] in '!?Q':continue
     assert c[0] in 'ABCEGHKLMRSU'
     batch.append(c)
     if i<len(cmds)-3 and (not c.startswith('G') or (i+t)%3==1):continue
     q.stdin.write(('V0\n'+'\n'.join(batch)+'\nP\n?\n').encode());q.stdin.flush();batch=[]
     r=None
     while True:
      line=q.stdout.readline()
      if not line:break
      if line.startswith(b'@'):r=list(map(int,line[1:].split()))
      if line.strip()==b'.':break
     if not r:break
     b=(tmp/'screen.pal').read_bytes()
     img=Image.frombytes('P',(320,200),b[1024:]);img.putpalette(bytes(v for j,v in enumerate(b[:1024]) if j%4!=3))
     img.convert('RGB').save(out/f'{i}.png',compress_level=1);trace.append([i,*r])
   except OSError:pass
   finally:
    try:
     if q.poll() is None:q.stdin.write(b'Q\n');q.stdin.flush()
    except OSError:pass
    save(out/'trace.json',dict(source=f.as_posix(),digest=sha(f),start=sha(f.parent/'1.rpg'),states=trace))
    print(f.parent.name,t,len(trace),trace[-1][:5] if trace else 'failed',flush=True)
jobs=[(f,t) for f in g.rglob('inputs.txt') if (f.parent/'1.rpg').exists() and f.parent.name not in ['probe','battle1','battle2'] for t in [0,1]]
with concurrent.futures.ThreadPoolExecutor(7) as ex:list(ex.map(run,jobs))

