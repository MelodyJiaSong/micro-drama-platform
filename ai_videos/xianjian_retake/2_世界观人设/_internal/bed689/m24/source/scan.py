from walk import *
def survey(tmp,q,out):
 def do(seq):
  q.stdin.write(('V0\n'+seq+'\n?\n').encode());q.stdin.flush()
  r=None
  while True:
   line=q.stdout.readline()
   if line.startswith(b'@'):r=list(map(int,line[1:].split()))
   if not line or line.strip()==b'.':break
  if not r or r[1]!=2:raise ValueError((r,seq))
  x,y=r[2:4];return (x+2*y)//32,(2*y-x)//32
 pos=do('R\nG.....')
 assert pos==(60,-14)
 # do not leave the room through its southern exit
 seen=set();blocked=set();trace=[]
 def visit(pos):
  seen.add(pos)
  for cmd,(dx,dy) in enumerate([(0,1),(-1,0),(0,-1),(1,0)]):
   dest=pos[0]+dx,pos[1]+dy
   if dest[1]>-14 or dest in seen or dest in blocked:continue
   v=do('G'+str(cmd)+'....');trace.append((pos,cmd,v))
   if v==pos:blocked.add(dest);continue
   if v!=dest:raise ValueError((pos,dest,v))
   visit(v)
   back=do('G'+str((cmd+2)%4)+'....');trace.append((v,(cmd+2)%4,back))
   assert back==pos,(v,back,pos)
 visit(pos)
 print(len(seen),len(blocked))
 print('     ',''.join(str(x%10) for x in range(53,72)))
 for y in range(-30,-12):
  print(f'{y:4} ',''.join('.' if (x,y) in seen else 'X' if (x,y) in blocked else ' 'for x in range(53,72)))
 (out/'grid.json').write_text(json.dumps(dict(seen=sorted(seen),blocked=sorted(blocked),trace=trace),indent=1),'utf8')
with tempfile.TemporaryDirectory(dir=w) as tmp:
 tmp=Path(tmp)
 for a in (p/'run').iterdir():
  if a.suffix.lower() in ('.mkf','.msg') or a.name.lower()=='word.dat':(tmp/a.name).hardlink_to(a)
 shutil.copyfile(g/'1.rpg',tmp/'1.rpg')
 with sp.Popen([p/'pal_rec.exe','1','0'],cwd=tmp,bufsize=0,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.DEVNULL) as q:
  try:survey(tmp,q,w/'game')
  finally:
   if q.poll() is None:q.stdin.write(b'Q\n');q.stdin.flush()
