from survey import *
def flood(name,ch,j,limit):
 save=source/f's020_s119/ch{ch}/before{j}.rpg'
 dest=root/'game'/name
 p=Play(save,dest)
 try:
  mid,start=p.act('R\nG....',True)
  paths={start:''};blocked=set();portals=[];stack=[start];failed=set()
  def restore(pos):
   nonlocal p
   path=paths[pos];idx=len(portals)+len(failed)
   p.close()
   p=Play(save,dest/f'restart{idx}')
   mm,v=p.act('R\nG....',True)
   for start_at in range(0,len(path),32):mm,v=p.act('G'+''.join(k+'....'for k in path[start_at:start_at+32]),start_at+32>=len(path))
   if (mm,v)!=(mid,pos):raise ValueError((mm,v,pos))
  complete=False
  while stack:
   pos=stack[-1]
   for k,(dx,dy) in enumerate(dirs):
    target=(pos[0]+dx,pos[1]+dy)
    if target in paths or target in blocked or (pos,k) in failed or not limit(*target):continue
    m,at=p.act('G'+str(k)+'....',len(paths)%11==0 and len(p.log)%2==0)
    if at==pos and m==mid:blocked.add(target);continue
    if (m,at)!=(mid,target):
     portals.append((pos,k,m,at));failed.add((pos,k));restore(pos);continue
    paths[target]=paths[pos]+str(k);stack.append(target);break
   else:
    stack.pop()
    if stack:
     m,at=p.act('G'+str((int(paths[pos][-1])+2)%4)+'....')
     if (m,at)!=(mid,stack[-1]):failed.add((pos,-1));restore(stack[-1])
  complete=True
  print(name,len(paths),len(blocked),portals[:6],flush=True)
 finally:
  p.close()
  dump(dest/'grid.json',dict(complete=complete,map=mid,save=sha(save),reachable=sorted(paths),blocked=sorted(blocked),changes=portals))
if __name__=='__main__':
 for name,ch,j,limit in [('grove',22,275,lambda u,v:v<=9 and 53<u<90 and v>=-38),('grove_after',23,389,lambda u,v:v<=9 and 53<u<90 and v>=-38),('span',22,265,lambda u,v:23<=v<=67 and 64<u<90),('other_bank',22,258,lambda u,v:5<=v<=28 and 110<=u<=136)]:
  try:flood(name,ch,j,limit)
  except Exception as e:print(name,repr(e))