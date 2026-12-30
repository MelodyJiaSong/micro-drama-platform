"""由实际打包文件逐一读出机位、姿态与被测物。原始物名只是查询，不继承旧坐标。"""
import os,sys;sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from probe import *
def measure(ver,k):
 dst,meta,s=load(ver,k)
 links=json.loads((D.parent/'bed689/l08/shuiyue_map.json').read_bytes())
 expected={a[0] for v in links.values() for a in v['anchors'].values()}
 names=sorted(c.name for c in bpy.data.collections)
 anchor={}
 walls=defaultdict(list);missing=[]
 cams={}
 for o in s.objects:
  if o.type=='CAMERA':
   recorded=meta['cameras'].get(o.name)
   x=o.matrix_world.translation
   u=(o.matrix_world.to_quaternion()@Vec((0,0,-1))).normalized()
   a=x+u*5
   if recorded and recorded.get('target')is not None:
    diff=Vec(recorded['target'])-x
    if diff.length>.01 and diff.normalized().dot(u)>.999999:a=Vec(recorded['target'])
   cams[o.name]=dict(camera=o.name,eye=list(x),target=list(a),lens=o.data.lens,span=(o.data.ortho_scale if o.data.type=='ORTHO'else None),near=o.data.clip_start,ratio=s.render.resolution_y/s.render.resolution_x,shift=[o.data.shift_x,o.data.shift_y],sensor=o.data.sensor_width)
   continue
  if o.type not in ('MESH','CURVE','FONT','SURFACE'):continue
  part=o.get('part','')
  area=part.partition('.')[0]
  if area in [v.get('room')for v in links.values()]and part.split('.')[-1]in ('floor','walls','doors','roof','carpet'):
   walls[area].append([o.matrix_world@Vec(b) for b in o.bound_box])
  if o.name in expected or o.get('layout_ref'):
   anchor[o.name]=dict(label=o.get('layout_ref')or '',position=list(o.matrix_world.translation),part=part,center=list(sum([o.matrix_world@Vec(b) for b in o.bound_box],Vec((0,0,0)))*.125))
 root={};dist={}
 for k1,items in walls.items():
  corners=[z for a in items for z in a];root[k1]=[[round(f(q[i]for q in corners),4)for i in range(3)]for f in [min,max]]
 for v in links.values():
  for key,(name,*orig)in v['anchors'].items():
   if name not in anchor:missing.append(name);continue
   current=anchor[name];dist[name]=round((Vec(orig)-Vec(current['position'])).length,4)
   if dist[name]>.015:dist[name]=[dist[name],current['part'],[round(i,4)for i in current['position']]]
 print(k,'物名',set(missing),'变化',{n:d for n,d in dist.items()if type(d)==list},'范围',root,flush=True)
 save(dst/(k+'_anchors.json'),dict(project=meta['project'],scene=s.name,collections=names,cameras=cams,items=anchor,bounds=root,missing=list(set(missing)),delta=dist))
if __name__=='__main__':
 ver,*args=sys.argv[sys.argv.index('--')+1:]
 for k in args:measure(ver,k)
