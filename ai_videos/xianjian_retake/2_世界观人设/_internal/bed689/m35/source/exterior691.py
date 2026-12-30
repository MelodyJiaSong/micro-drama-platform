"""在本机原游戏内沿四向逐格探索，换场后从原存档重走路径，不改存档或地图。"""
from walk import *
from pole import source
import sys,collections
baseline=source.parent.parent/'ch21/before167.rpg'
maps={
 'hall':(baseline,[],4,(132,51)),
 'sickbed':(baseline,['2'],3,(86,9)),
 'loft':(baseline,['0','11'],4,(121,49)),
 'middle':(baseline,['0','11','2222','333333333333','22'],2,None),
 'west':(baseline,['0','11','2222','33','22'],2,None),
}
def sweep(key,seedfile,warmup,mid,start):
 with tempfile.TemporaryDirectory(dir=w) as tmp:
  tmp=Path(tmp)
  for a in (p/'run').iterdir():
   if a.suffix.lower() in ('.mkf','.msg') or a.name.lower()=='word.dat':(tmp/a.name).hardlink_to(a)
  shutil.copyfile(seedfile,tmp/'1.rpg')
  with sp.Popen([p/'pal_rec.exe','1','0'],cwd=tmp,bufsize=0,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.DEVNULL) as q:
   def do(cmd):
    q.stdin.write(('V0\n'+cmd+'\n?\n').encode());q.stdin.flush()
    a=None
    while 1:
     r=q.stdout.readline()
     if r.startswith(b'@'):a=list(map(int,r[1:].split()))
     if not r or r.strip()==b'.':break
    if not a:raise ValueError((cmd,'game quit'))
    x,y=a[2:4]
    return a[1],((x+2*y)//32,(2*y-x)//32)
   def initial():
    m,pos=do('\n'.join(['R','G....',*('G'+i+'....'for i in warmup)]))
    if start is not None:assert pos==start,(pos,start)
    assert m==mid,(m,pos,key)
    return pos
   def reset(path,at):
    # A transition may switch out the room. Restart a fresh game process to guarantee the original slot.
    nonlocal q
    if q.poll()is None:q.stdin.write(b'Q\n');q.stdin.flush();q.wait(timeout=10)
    shutil.copyfile(seedfile,tmp/'1.rpg')
    q=sp.Popen([p/'pal_rec.exe','1','0'],cwd=tmp,bufsize=0,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.DEVNULL)
    if len(path)==0:v=initial()
    else:
     v=initial()
     a=do('G'+''.join(str(i)+'....'for i in path))
     if a!=(mid,at):raise ValueError((key,path,a,at))
     v=a[1]
    assert v==at
   try:
    start0=initial();print(key,start0,flush=True)
    seen=set();blocked=set();trace=[];exitlist=[];paths={}
    def visit(pos,path):
     assert len(seen)<1000
     seen.add(pos);paths[pos]=path
     for cmd,(dx,dy)in enumerate([(0,1),(-1,0),(0,-1),(1,0)]):
      dest=pos[0]+dx,pos[1]+dy
      if dest in seen or dest in blocked or not (82<=dest[0]<=110 and 17<=dest[1]<=32):continue
      k,v=do('G'+str(cmd)+'....')
      if v==pos and k==mid:blocked.add(dest);trace.append((pos,cmd,v));continue
      if v!=dest or k!=mid:
       exitlist.append((pos,cmd,k,v));reset(path,pos);continue
      trace.append((pos,cmd,v));visit(v,path+[cmd])
      k,back=do('G'+str((cmd+2)%4)+'....')
      if k!=mid or back!=pos:reset(path,pos)
      else:trace.append((v,(cmd+2)%4,back))
    visit(start0,[])
    f=w/'game'/f'walkable_{key}.json'
    out=dict(map=mid,checkpoint=seedfile.relative_to(w.parents[2]).as_posix(),sha=hashlib.sha256(seedfile.read_bytes()).hexdigest(),warmup=warmup,seen=sorted(seen),blocked=sorted(blocked),trace=trace,exits=exitlist)
    f.write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf-8')
    print(key,len(seen),len(blocked),exitlist,flush=True)
   finally:
    if q.poll()is None:q.stdin.write(b'Q\n');q.stdin.flush();q.wait(timeout=10)

source=w.parents[2]/'0_research/game_capture/_internal/_internal/s020_s119/ch23/before370.rpg'
if __name__=='__main__':sweep('inn',source,[],5,(95,17))
