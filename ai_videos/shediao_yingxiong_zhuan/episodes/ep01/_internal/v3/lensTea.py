"""给双掌加上托碗时指腹受力的形变，保留郭家底层对白与相机。"""
from pathlib import Path
import bpy,numpy as np,json,hashlib
V=Path(__file__).resolve().parent
def device():
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.get_devices()
 assert any(d.type=='OPTIX' for d in prefs.devices)
 for d in prefs.devices:d.use=d.type=='OPTIX'
def makeup(obj,k):
 assert obj.data.shape_keys
def animateSpeech(s,a,players):
 assert '按词内分字' in s['口形']
 return {int(o['portrait']):o for o in s.objects if o.get('portrait')}
def stage_hero(s,pl):
 assert pl=='guo'
 s.frame_set(1)
 bowl=s.objects['护碗 · 热茶']
 # Distance to the actual lathed glaze. The 0.07mm relief rounds off skin before the edge.
 c=np.asarray(bowl.matrix_world.inverted_safe())
 count=0
 for name in ['接触掌_06_递茶·左','接触掌_06_递茶·右']:
  hand=s.objects[name]
  for obj in hand.children:
   if obj.type!='MESH':continue
   t=c@np.asarray(obj.matrix_world);ti=np.linalg.inv(t)
   orig=np.array([v.co[:]for v in obj.data.vertices])
   p=orig@t[:3,:3].T+t[:3,3];z=p[:,2]
   r=np.linalg.norm(p[:,:2],axis=1)
   near=np.interp(z,[0,.003,.009,.019,.051,.068,.069,.072,.073,.074],[.032,.035,.034,.044,.058,.06675,.066,.06749,.067,.065])
   g=np.maximum(near-r,-.029)
   # Taper changes around the rim, where thumbs turn inwards without touching it.
   ext=np.maximum(z-.074,-z)
   q=np.clip(1.-ext/.004,0.,1.)
   step=np.logaddexp(g/.00073,0.)*.00073*q
   step=np.where((ext<0)&(g>-.001),np.maximum(step,g+.00007),step)
   k=step>.00000001
   if not np.any(k):continue
   p[:,:2]*=(1.+step/np.maximum(r,.00001))[:,None]
   result=p@ti[:3,:3].T+ti[:3,3]
   assert np.max(step)<.015,(obj.name,step.max())
   if obj.data.users>1:obj.data=obj.data.copy()
   for i in np.flatnonzero(k):obj.data.vertices[int(i)].co=result[i]
   count+=int(np.sum(k))
   obj.data.update()
   obj['指腹调整毫米']=float(np.max(step)*1000)
 print('受力指腹',count,flush=True)
 assert count>100
 s['受力处细修']=count
