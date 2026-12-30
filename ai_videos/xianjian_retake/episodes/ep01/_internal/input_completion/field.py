from base import *
import subprocess as sp,struct,shutil,tempfile
from PIL import Image
p=Path('Pal98/_capture').resolve()
out=art/'_internal/stages/field685';out.mkdir(exist_ok=True)
db={}
for f in (d/'0_research/game_capture/_internal').rglob('*.rpg'):
 if f.stat().st_size<10000:continue
 with f.open('rb') as fi:_,x,y,_,s=struct.unpack('<5H',fi.read(10))
 db.setdefault(s,{})[(x,y)]=f
def play(f,i,route):
 with tempfile.TemporaryDirectory(dir=out) as tmp:
  tmp=Path(tmp)
  for a in (p/'run').iterdir():
   if a.suffix.lower() in ('.mkf','.msg') or a.name.lower()=='word.dat':(tmp/a.name).hardlink_to(a)
  shutil.copyfile(f,tmp/'1.rpg')
  cmds='R\nG....\n?\nG'+route+'\nP\n?\nQ\n'
  r=sp.run([p/'pal_rec.exe','1','0'],cwd=tmp,input=cmds.encode(),capture_output=True,timeout=12)
  info=[list(map(int,x[1:].split())) for x in r.stdout.splitlines() if x.startswith(b'@')]
  b=(tmp/'screen.pal').read_bytes()
  img=Image.frombytes('P',(320,200),b[1024:]);img.putpalette(bytes(v for j,v in enumerate(b[:1024]) if j%4!=3));img.convert('RGB').save(out/(i+'.png'))
  return dict(save=f.as_posix(),route=route,states=info)
if __name__=='__main__':
 print(len(db),sorted(db))
 print(play(next(iter(db[17].values())),'trial','222222'))

