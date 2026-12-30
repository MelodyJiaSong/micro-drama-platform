from pathlib import Path
import bpy,json,math,hashlib
L=Path(__file__).parent
a=json.loads((L/'calibration.json').read_bytes())
assert a['layoutSha256']==hashlib.sha256((L/'maze.blend').read_bytes()).hexdigest()
s=bpy.context.scene;cam=bpy.data.objects['总图 · 正北'];s.render.resolution_x=1034;s.render.resolution_y=764
(L/'maps').mkdir(exist_ok=True)
s.timeline_markers.clear()
for row in a['shots']:
 p,q,v=row['eye'][:2],row['target'][:2],row['view']['p'][:2]
 width=517/(382*.68)*max(4,math.dist(p,q)*1.4,math.dist(q,v)*2)
 s.frame_set(row['index']);s.camera=cam;cam.data.ortho_scale=width
 cam.location=((p[0]+q[0])/2,(p[1]+q[1])/2,135)
 s.render.filepath=str(L/'maps'/(row['shot']+'.png'));bpy.ops.render.render(write_still=True)