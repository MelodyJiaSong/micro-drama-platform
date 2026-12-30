import bpy,sys,os,math,hashlib,json,time
from pathlib import Path
from mathutils import Vector,Matrix
import numpy as np
V=Path(__file__).resolve().parent
def dig(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text('utf8'))
def save(p,d):
 p.parent.mkdir(exist_ok=True,parents=True);t=p.with_suffix('.tmp');t.write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8');t.replace(p)
def root(pl):
 q=V/'sets'/pl
 return q/'tailor' if pl in read(V/'tailor.json')else q/'nuit'if pl in read(V/'nuit.json')else q
def opening(pl):
 d=root(pl);b=read(d/'cinema/scene_binding.json');p=d/'cinema'/b['file'];a=read(d/'spatial/scene.json')
 assert dig(p)==b['digest']==a['model']and b['binding']['sequence']==a['sequence']
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
 s=bpy.context.scene
 return s,d,p,a
def simple(o):return o.name.split('.')[0]
def inspect(pl,f,who):
 s,d,p,a=opening(pl);s.frame_set(f)
 face=next(o for o in s.objects if o.get('portrait','')==who)
 h=face.parent;body=h.parent
 def desc(o,pr):
  mi=pr.matrix_world.inverted_safe()@o.matrix_world
  if o.type in ('CURVE','MESH'):
   bd=np.array([mi@Vector(q)for q in o.bound_box])
   lo=bd.min(0);hi=bd.max(0);display=[(lo+hi)*500,(hi-lo)*1000]
  else:display=[np.array(mi.translation)*1000]
  return [o.name,str(o.type),o.parent.name if o.parent else None, get_material(o),np.round(display,1).tolist(),list(o.scale),[j.name for j in o.modifiers]]
 def get_material(o):
  if not o.material_slots:return
  return o.material_slots[0].material.name
 def gather(q):
  return [desc(o,q) for o in q.children]
 report={'face':gather(h),'body':gather(body),'root':gather(body.parent),'actors':[o.name for o in s.objects if o.get('portrait','')]}
 save(V/'retake'/('probe'+pl+str(who)+'.json'),report)
 print(pl,who,len(report['face']),len(report['body']),len(report['root']))
if __name__=='__main__':
 for args in sys.argv[sys.argv.index('--')+1:]:
  pl,f,k=args.split('.');inspect(pl,int(f),k)
