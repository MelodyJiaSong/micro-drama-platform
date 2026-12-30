# Each action is baked on its own local clock. Preserve the source timeline as cut metadata.
from pathlib import Path
import bpy as b,numpy as np,json
F=Path(__file__).parent/'oval6/flow48';sc=b.context.scene;cuts=json.loads((F/'cuts.json').read_text('utf8'));N=2016;fps=48
out=F/'shots';out.mkdir(exist_ok=True)
b.context.preferences.filepaths.save_version=0
keys=[(m.frame,m.name) for m in sc.timeline_markers]
frames=np.arange(1,N+1,dtype=np.float32);data=[]
for act in b.data.actions:
 for layer in act.layers:
  for strip in layer.strips:
   for ch in strip.channelbags:
    for curve in ch.fcurves:
     a=np.empty((len(curve.keyframe_points),2),np.float32);curve.keyframe_points.foreach_get('co',a.ravel())
     assert len(a)>0
     line=np.interp(frames,a[:,0],a[:,1])
     if len(a)>1:
      for i,h in enumerate(np.diff(a[:,0])):
       if h>1 and abs(a[i+1,1]-a[i,1])>1e-7:
        for t in range(int(a[i,0])+1,int(a[i+1,0])):
         if t>=1 and t<=N:line[t-1]=curve.evaluate(t)
     data.append((curve,line.astype(np.float32)))
print('Channels',len(data),flush=True)
def state():
 dg=b.context.evaluated_depsgraph_get()
 def mat(k):return np.asarray(b.data.objects[k].evaluated_get(dg).matrix_world).ravel()
 full=[mat(k) for k in ('Principal','Dao • grip','Left bud','Right bud','Thorn crown')]
 full.extend([np.asarray(p.matrix).ravel()for p in b.data.objects['Stunt • animation'].evaluated_get(dg).pose.bones])
 return np.concatenate(full+[np.array([sc.camera.data.lens])])
baseline=[]
for r in cuts:
 r['length']=r['end']-r['start']+1
 r['points']=[1,2,r['length']//2,r['length']-1,r['length']]
 for fr in r['points']:
  sc.frame_set(r['start']+fr-1)
  baseline.append(state())
np.save(F/'gold.npy',np.array(baseline))
for j,r in enumerate(cuts):
 a,e=r['start'],r['end'];count=r['length'];ident='SH%02d'%r['no']
 sc.frame_start=1;sc.frame_end=count;sc.render.filepath='//renders/'+ident+'_'
 sc['master_frame_start']=a;sc['master_frame_end']=e;sc['chapter']=r['title'];sc['fps']=48
 sc.timeline_markers.clear()
 for x,n in keys:
  if a<=x<=e:sc.timeline_markers.new(n,frame=x+1-a)
 sc.timeline_markers.new(ident+'  '+r['title'],frame=1)
 for fc,allvals in data:
  v=allvals[a-1:e];k=fc.keyframe_points
  if np.ptp(v)==0.0:xy=np.array([[1,v[0]],[count,v[0]]],dtype=np.float32)
  else:xy=np.column_stack((frames[:count],v))
  k.clear();k.add(len(xy));k.foreach_set('co',xy.ravel())
  for key in k:key.interpolation='LINEAR'
  fc.update()
 for ob in b.data.objects:
  if ob.animation_data:ob.update_tag()
 sc.camera.data.update_tag()
 err=0
 for ix in [4,3,2,1,0]:
  sc.frame_set(r['points'][ix]);err=max(err,np.max(abs(state()-baseline[5*j+ix])))
 print(ident,'timing',a,e,'max transform deviation',float(err),flush=True)
 assert err<.00005
 sc.frame_set(1)
 filename=ident+'.blend'
 b.ops.wm.save_as_mainfile(filepath=str(out/filename),compress=True,copy=True)
 r.update(file=filename,error=float(err))
(F/'parts.json').write_text(json.dumps(cuts,ensure_ascii=False,indent=1),'utf8')
