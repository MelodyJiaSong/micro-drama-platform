from base import *
import struct,shutil,tempfile
from PIL import Image
p=Path('Pal98/_capture').resolve()
out=art/'_internal/stages/field688/main';out.mkdir(exist_ok=True,parents=True)
route=read(p/'route.json')
with tempfile.TemporaryDirectory(dir=out) as tmp:
 tmp=Path(tmp)
 for a in (p/'run').iterdir():
  if a.suffix.lower() in ('.mkf','.msg') or a.name.lower()=='word.dat':(tmp/a.name).hardlink_to(a)
 with subprocess.Popen([p/'pal_rec.exe','0','0'],cwd=tmp,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as q:
  try:
   for i,(token,cmds,expect) in enumerate(route):
    q.stdin.write(('V0\n'+'\n'.join(cmds)+'\nP\n?\n').encode());q.stdin.flush()
    while True:
     v=q.stdout.readline().strip()
     if v.startswith(b'@'):r=list(map(int,v[1:].split()))
     if v==b'.' or not v:break
    assert r[:4]+r[6:8]+r[-1:]==expect,(i,r,expect)
    b=(tmp/'screen.pal').read_bytes()
    img=Image.frombytes('P',(320,200),b[1024:]);img.putpalette(bytes(v for j,v in enumerate(b[:1024]) if j%4!=3));img.convert('RGB').save(out/(f'{r[1]:03}_{i:04}.png'))
   print('matched',len(route),r)
  finally:q.stdin.write(b'Q\n');q.stdin.flush()


