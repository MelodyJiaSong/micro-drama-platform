"""Measure frontage in PAL98 using the public street at the inn, no writes to user saves."""
from walk import *
from collections import defaultdict
home=w/'game/street';home.mkdir(exist_ok=True)
source=w.parents[2]/'0_research/game_capture/_internal/_internal/s020_s119/ch23/before370.rpg'
def survey(tmp,q,paths,gap,sign,cmd):
 def move(seq):
  q.stdin.write(('V0\n'+seq+'\n?\n').encode());q.stdin.flush()
  r=None
  while True:
   line=q.stdout.readline()
   if line.startswith(b'@'):r=list(map(int,line[1:].split()))
   if not line or line.strip()==b'.':break
  assert r
  x,y=r[2:4];return (r[1],(x+2*y)//32,(2*y-x)//32)
 pos=move('R\nG.....')
 assert pos==(5,95,17),pos
 if gap:pos=move('G'+str(cmd)*gap+'....')
 if pos[1]!=95+gap*sign:return False
 for j in range(1,15):
  prev=pos
  pos=move('G2....')
  paths[gap*sign].append(pos)
  if pos[0]!=5 or pos==prev:break
 if gap in [0,5,6,7,8,9,10,11]:shot(q,tmp,home/('edge'+str(gap*sign)+'.png'),'G.')
 return True
with tempfile.TemporaryDirectory(dir=w) as t:
 tmp=Path(t)
 for a in (p/'run').iterdir():
  if a.suffix.lower() in ('.mkf','.msg') or a.name.lower()=='word.dat':(tmp/a.name).hardlink_to(a)
 shutil.copyfile(source,tmp/'1.rpg')
 paths=defaultdict(list)
 for sign,cmd in [(-1,1),(1,3)]:
  for gap in range(0 if sign<0 else 1,18):
   with sp.Popen([p/"pal_rec.exe","1","0"],cwd=tmp,bufsize=0,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.DEVNULL) as q:
    try:
     gap_value=survey(tmp,q,paths,gap,sign,cmd)
     if not gap_value:break
    finally:
     if q.poll() is None:q.stdin.write(b"Q\n");q.stdin.flush()
 (home/'frontage.json').write_text(json.dumps(dict(source=hashlib.sha256(source.read_bytes()).hexdigest(),paths=paths),indent=2),'utf8')
 print([(k,v[-1])for k,v in sorted(paths.items())])
