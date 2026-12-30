"""实机格位转换，位置均为站立脚心，独立于地面承载和头部碰撞检查。"""
from math import sqrt, hypot
from grid18 import guards
def marker(u,v):return 3.54+(u-151)*.61,-43.184-(v+58.5)*.65
def pond(pt,before=True):
 u,v=pt;x,y=marker(u,v)
 # The shoulders, raised hands and headdress of a guardian occupy a larger radius
 # than one grid step. Walk around its silhouette, without jumping over a centre.
 if before:
  for i,(w,t) in enumerate(guards):
   d=max(abs(u-w),abs(v-t))
   if d!=1:continue
   a,b=marker(w,t)
   x=a+(u-w)*1.013;y=b-(v-t)*1.047
 return x,y
def orchard(u,v):
 # The southernmost lines are the interval between the rear wall of map 21 and
 # the near edge of the graves. The north slope starts beyond the playable garden.
 x=1+(u-71.5)*.61
 if u<49:x=-12.725+(u-49)*.405
 if v<-28:y=40.925+(-28-v)*.518
 elif v>-22:y=37.025-(v+22)*.465
 else:y=38-(v+23.5)*.65
 return x,y
def transform(k,p):
 u,v=p
 if k in ('maze','island','mercy','island_robe','maze_six','maze_open'):
  return pond(p,k not in ('maze_six','maze_open'))
 if k in ('tomb','tomb_after'):return orchard(u,v)
 raise ValueError(k)
