from pathlib import Path
import sys, json, hashlib, tempfile, subprocess, shutil
from PIL import Image
from collections import deque
root=Path(__file__).resolve().parent
drama=root.parents[2]
game=Path('Pal98/_capture').resolve()
source=drama/'0_research/game_capture/_internal/_internal'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def dump(f,a):f.write_text(json.dumps(a,ensure_ascii=False,indent=1),'utf8')
class Play:
 def __init__(self,save,out):
  self.out=out;out.mkdir(exist_ok=True,parents=True)
  temp=game.parents[1]/'.audit'/'island_pal98';temp.mkdir(parents=True,exist_ok=True)
  self.dir=tempfile.TemporaryDirectory(dir=temp)
  self.tmp=Path(self.dir.name)
  self.save=save
  for f in (game/'run').iterdir():
   if f.suffix.lower() in ('.mkf','.msg') or f.name.lower()=='word.dat':(self.tmp/f.name).hardlink_to(f)
  shutil.copyfile(save,self.tmp/'1.rpg')
  self.q=subprocess.Popen([game/'pal_rec.exe','1','0'],cwd=self.tmp,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=0)
  self.log=[]
 def act(self,cmd,photo=False):
  q=self.q
  q.stdin.write(('V0\n'+cmd+'\n'+('P\n' if photo else '')+'?\n').encode());q.stdin.flush()
  state=None
  while True:
   line=q.stdout.readline()
   if not line:raise RuntimeError('游戏进程已退出')
   if line.startswith(b'@'):state=list(map(int,line[1:].split()))
   if line.strip()==b'.':break
  _,m,x,y=state[:4];uv=((x+2*y)/32,(2*y-x)/32)
  item=dict(cmd=cmd,map=m,uv=uv,xy=(x,y),tick=state[0])
  if photo:
   f=self.out/f'{len(self.log):05}.png'
   buf=(self.tmp/'screen.pal').read_bytes()
   im=Image.frombytes('P',(320,200),buf[1024:]);im.putpalette(bytes(i for j,i in enumerate(buf[:1024]) if j%4!=3))
   im.convert('RGB').save(f);item.update(frame=f.name,sha256=sha(f))
  self.log.append(item)
  return m,uv
 def close(self):
  if self.q.poll() is None:self.q.stdin.write(b'Q\n');self.q.stdin.flush();self.q.wait(timeout=10)
  dump(self.out/'play.json',dict(engine=sha(game/'pal_rec.exe'),save=self.save.relative_to(drama).as_posix(),sha=sha(self.save),actions=self.log))
  self.dir.cleanup()
dirs=((0,1),(-1,0),(0,-1),(1,0))
def tour(area,r):
 data=json.loads((root.parent/'bed689/game'/f'walkable_{area}.json').read_bytes())
 save=drama/data['checkpoint'];assert sha(save)==data['sha']
 vertices=set(map(tuple,data['seen']))
 p=Play(save,root/'game'/area/str(r))
 try:
  m,start=p.act('\n'.join(['R','G....',*['G'+i+'....' for i in data['warmup']]]),True)
  assert m==data['map'] and start in vertices
  edges={(tuple(s),k) for s,k,t in data['trace'] if s!=t}
  visited={start};stack=[(start,None)];i=0
  while stack:
   pos,back=stack[-1]
   for k in ([2,1,0,3] if r==1 else [3,0,1,2]):
    dx,dy=dirs[k];target=pos[0]+dx,pos[1]+dy
    if target in vertices-visited and (pos,k) in edges and (target,(k+2)%4) in edges:
     m2,v=p.act('G'+str(k)+'....',i%24==0)
     if m2!=m:raise ValueError((pos,k,v))
     if v==pos:continue
     assert v==target,(pos,k,v)
     stack.append((v,(k+2)%4));visited.add(v);i+=1;break
   else:
    stack.pop()
    if back is not None:
     m2,v=p.act('G'+str(back)+'....',len(stack)%50==0)
     assert (m2,v)==(m,stack[-1][0]),(pos,back,v)
  print(area,r,len(visited),len(vertices),flush=True)
  p.act('G'+('22' if m==20 else '0')+'....',True)
 finally:p.close()
if __name__=='__main__':
 for a in ('shuiyue',):
  for r in (3,4):
   try:tour(a,r)
   except Exception as e:print(a,r,repr(e),flush=True)