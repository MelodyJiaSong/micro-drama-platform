"""Load the portable building. Compare both sides of the hinge during the actual film setup."""
from pathlib import Path
import bpy,sys,hashlib,json,math
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
p=Path(__file__).resolve().parent
sys.path[:0]=[str(p),str(Path.cwd())]
from setup_room import render
from tools import inn_hatch as rig

def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
 v,passname,w,spp,*keys=sys.argv[sys.argv.index('--')+1:]
 d=p/v;src=d/'yuhang_689.blend'
 bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
 s.render.resolution_percentage=100;s.render.resolution_x=int(w);s.render.resolution_y=round(int(w)*.5625)
 cameras=rig.dress(s)
 cams={n:dict(camera=c.name)for n,c in cameras.items()}
 out=d/'inspection'/passname
 h=s.objects['暗板 · 提起（X 轴 −88°）']
 report=dict(project=sha(src),layout=sha(d/'yuhang_layout.json'),rig=sha(Path(rig.__file__)),framing={})
 for name,cam in cameras.items():
  shot=dict(eye=list(cam.matrix_world.translation),lens=cam.data.lens,axis=list(cam.matrix_world.to_quaternion()@V((0,0,-1))))
  frames=[]
  for deg in (0,88):
   h.rotation_euler.x=math.radians(-deg)
   bpy.context.view_layer.update()
   dg=bpy.context.evaluated_depsgraph_get()
   pts=[]
   for coord in [(2.395,5.987,-.125),(2.75,5.675,0),(2.3,5.20,0),(3.2,5.2,0),(3.2,6.2,0),(2.30,6.20,0)]:
    p0=V(coord)+V(rig.ORIGIN);delta=p0-cam.matrix_world.translation
    uv=world_to_camera_view(s,cam,p0)
    hit,pt,n,idx,obj,matrix=s.ray_cast(dg,cam.matrix_world.translation,delta.normalized(),distance=delta.length+.006)
    pts.append([round(uv.x,6),round(1.-uv.y,6),obj.name if hit else '',round((p0-pt).length,6)if hit else 0])
   frames.append(dict(angle=deg,points=pts))
  shot['frames']=frames
  report['framing'][name]=shot
  print(name,frames,flush=True)
 # Two-stage pose and colour inspection only; the source .blend is never saved.
 render(s,cams,out,keys or ['cut_open','story_open','cut','story'],int(w),int(spp))
 filenames=['cut_open','story_open','cut','story']
 report['images']={k:sha(out/(k+'.jpg'))for k in filenames}
 (out/'rays.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
if __name__=='__main__':main()

