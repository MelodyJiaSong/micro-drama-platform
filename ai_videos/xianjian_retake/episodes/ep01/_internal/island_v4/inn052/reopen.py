"""重开已交付的工程，验证原生时间线的相机、人物、支撑和道具。"""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent
data=json.loads((root/'calibration.json').read_bytes())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==data['layoutSha256']
s=bpy.context.scene
ids=[]
for row in data['shots']:
    j=row['index'];k=row['shot']
    s.frame_set(j);bpy.context.view_layer.update()
    print(j,s.camera.name, row['camera'])
    assert s.camera.name==row['camera'] and s.camera.data.lens==row['lens']
    assert (s.camera.location-V(row['eye'])).length <.0001
    assert ((s.camera.rotation_euler.to_matrix() @ V((0,0,-1))) - (V(row['target'])-V(row['eye'])).normalized()).length <.0001
    for name,a in data['anchors'].items():
        ob=bpy.data.objects[name]
        assert (ob.location-V(a)).length<.0001 and not ob.hide_render
    live=[x for x in s.objects if x.name.startswith(('s2_','s3_','s5_','s6_')) and x.type=='MESH' and not x.hide_render]
    assert {x.name.split('.')[0] for x in live}=={k}
    for name,field in [('c1','young'),('c6','elder'),('pot','pot')]:
        obj=bpy.data.objects.get(k+'.'+name);coord=row['view'][field]
        assert (obj is None)==(coord is None)
        if obj:
            assert not obj.hide_render and (obj.location-V(coord[:3])).length<.0001
    if j<=24:
        obj=bpy.data.objects[k+'.c6']
        pts=[obj.matrix_world@v.co for v in obj.data.vertices]
        p=bpy.data.objects['P1']
        assert abs(min((v.xy-p.location.xy).length-p.scale.x for v in pts if v.z>.24))<.0001
        assert min(v.z for v in pts)==0 and max(v.y for v in pts)<.52
    if j>1:assert previous==row['enter']
    previous=row['exit'];ids.append(k)
assert len(set(ids))==28
print('REOPEN OK',len(ids))
