"""第一集 · 从近景修订后的身体、衣袖、器物与面部的三维变换取每帧距离与速度。
复用经过验证的投影和光学主程序，处理可变数量的形态键。"""
from opticsO import *
import opticsO as parent
from productionJL import info
from functools import lru_cache
from pathlib import Path
import numpy as np,sys,os,time
def dest(pl,rev):
 return V/'drawing'/pl/rev/'optic'
@lru_cache(60)
def raster(pl,rev):
 if rev=='base':
  src=alternate(pl)/'cinema/raster'
  stage=scene(pl,True)
  data=get(src/'source.json');assert data['model']==stage['model']
 else:
  src=dest(pl,rev).parent/'raster'
  data=get(src/'source.json')
  home,manifest,ref=info(pl,rev)
  assert data['model']==manifest['model'] and data['origin']==sha(home/'project.json')
  assert data['camera']==manifest['binding']['camera'] and data['exporter']==sha(V/'etching.py')
  assert data['mount']==rev and data['parent']==scene(pl,True)['model']
 motion=src/'motion.npz'
 assert data['optimizer']==sha(V/'mergeH.py')
 assert sha(motion)==data['sha256']
 assert data['frames']==scene(pl,True)['cuts'][-1]['end']
 assert data['sequence']==scene(pl,True)['sequence']
 return src,data
def details(pl,rev):
 src,data=raster(pl,rev)
 return dict(master=data['model'],motion=data['sha256'],program=sha(Path(__file__)),parents=[sha(V/n)for n in ('opticsO.py','optics.py')],source=sha(src/'source.json'),w=W,h=H,channels=['z *512 m','32768 + dx*128 px/frame','32768 + dy*128 px/frame','actor'],cut='no cross-cut motion sampling, freeze local deformation for velocities, near-plane crossings omitted')
class NearLayer(parent.Layer):
 def __init__(self,pl,rev):
  src,self.data=raster(pl,rev)
  self.rev=rev;self.pl=pl
  self.meta=scene(pl,True)
  self.model=self.data['model'];self.digest=self.data['sha256']
  with np.load(src/'motion.npz',allow_pickle=False)as m:self.m={k:m[k]for k in m if k in ('points','triangles','index','weights','heads','matrices','view','lens') or k.startswith('head')}
  m=self.m
  assert int(m['index'][:,2].sum())==len(m['triangles'])
  for a,b,i,k in m['heads']:
   field='head'+str(i)
   d=m['weights'].shape[2]-m[field].shape[0]
   assert d>=0
   if d:m[field]=np.pad(m[field],((0,d),(0,0),(0,0)))
  self.points=m['points'].copy()
 def shoot(self,sids):
  pl,rev=self.pl,self.rev
  root=dest(pl,rev);root.mkdir(parents=True,exist_ok=True)
  bind=root/'binding.json';desc=details(pl,rev)
  if bind.exists():assert get(bind)==desc
  else:
   assert not any(root.glob('*.png'));dump(bind,desc)
  t0=time.perf_counter();ct=0
  for q in self.meta['cuts']:
   key=q['sid']
   if sids and key not in sids:continue
   a,b=q['start'],q['end'];report=root/(key+'.json')
   old=get(report)['frames'] if report.exists()else None
   seq=[];blanks=[]
   for f in range(a,b+1):
    path=root/f'{f:04d}.png'
    if not path.exists():
     img=self.picture(a,b,f)
     assert np.isfinite(img).all() and img.dtype==np.uint16 and img.shape==(H,W,4)
     assert (img[:,:,0]<65535).mean()>.155,(pl,key,f)
     record(path,img);ct+=1
    else:
     img=pixels(path)
     assert img.dtype==np.uint16 and img.shape==(H,W,4)
    seq.append(sha(path))
    blanks.append(round(float((img[:,:,0]==65535).mean()),5))
   if old:assert old==seq
   data=dict(sid=key,start=a,end=b,frames=seq,blank=blanks,source=sha(bind))
   if report.exists():assert get(report)==data
   else:dump(report,data)
   print(pl,rev,key,b,ct,round(time.perf_counter()-t0,2),round((time.perf_counter()-t0)/max(ct,1),3),flush=True)
if __name__=='__main__':
 for unit in sys.argv[1:]:
  pl,rev,*sids=unit.split('@')
  NearLayer(pl,rev).shoot(set(sids))
