"""同一位置的斜俯、窗前低机位及反打。只加临时勘景机位和现场反光。"""
from pathlib import Path
import sys,json,math
root=Path(__file__).parent
sys.path.insert(0,str(root))
from through import *
from setup_room import render
from bpy_extras.object_utils import world_to_camera_view
def main(v,k):
 d=root/v;file=d/(k+'_689.blend')
 meta=json.loads((d/(k+'_layout.json')).read_bytes())['west']
 bpy.ops.wm.open_mainfile(filepath=str(file));s=bpy.context.scene
 out=d/'inspection'/('house_'+k)
 anchors=meta['anchors']
 names=['西北抽屉柜','柜上花盆','窗格','地上棕竹','床头双开立柜','临桌透窗','近床开启右扇','帐床']
 anchors={l:anchors[l] for l in names}
 for q,j in anchors.items():
  assert (s.objects[j[0]].matrix_world.translation-V(j[1:])).length<.0001,(j,s.objects[j[0]].location)
 def lum(label,at,to,energy,size):
  l=bpy.data.lights.new(label,'AREA');l.shape='DISK';l.size=size;l.energy=energy;l.color=(1,.847,.672)
  ob=bpy.data.objects.new(label,l);ob.location=at;ob.rotation_euler=(V(to)-V(at)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(ob)
 lum('勘景反光板',(-6.508,3.692,5.971),(-7.111,5.55,4.528),79.5,2.91)
 lum('低处反光',(-8.685,4.291,4.322),(-8.222,5.886,3.84),18.655,1.138)
 cams={};shots={}
 for key,at,to,l in [
   ('bedscreen',(-4.918,1.007,6.721),(-6.655,5.155,4.717),22.910),
   ('palm',(-7.774,3.976,4.449),(-8.071,5.638,4.235),26.481),
   ('lattices',(-7.019,2.837,4.925),(-7.079,5.406,4.821),17.149),
   ('corner',(-3.721,1.239,5.878),(-7.28,5.279,4.753),24.398)]:
  n='west_'+key
  cam=bpy.data.objects.new(n,bpy.data.cameras.new(n));s.collection.objects.link(cam)
  cam.data.lens=l;cam.location=at;cam.rotation_euler=(V(to)-V(at)).to_track_quat('-Z','Y').to_euler();cam.data.clip_start=.023
  bpy.context.view_layer.update()
  s.render.resolution_x=1300;s.render.resolution_y=732
  positions={name:[round(a,4)for a in world_to_camera_view(s,cam,V(q[1:]))]for name,q in anchors.items()}
  shots[n]=dict(eye=list(at),target=list(to),lens=l,positions=positions)
  cams[n]=dict(camera=n);print(n,positions,flush=True)
 render(s,cams,out,list(cams),1304,13)
 for n in shots:shots[n]['image']=digest(out/(n+'.jpg'))
 r=dict(site=k,project=digest(file),layout=digest(d/(k+'_layout.json')),program=digest(Path(__file__)),anchors=anchors,cameras=shots,restrictions='摄像机与两盏用于查验家具的补光灯临时添加，无物件移动。')
 (d/(k+'_windowaudit.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':main(*sys.argv[sys.argv.index('--')+1:])
