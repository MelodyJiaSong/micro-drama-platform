"""只读查看本组 m11 密封前物件的分组、朝向和接地部位。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from walkcheck import *
def study():
    folder=HERE/'m11'
    src=folder/'temple.blend'
    out=HERE/'evidence/resume743/fixtures_before.json'
    assert sha(src)==load(folder/'west.json')['project']=='dc60d9b1083904358bb6e6340d70d9add6a282875decfbe9aed7d690c8c4b329'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    bpy.context.view_layer.update()
    info=dict(sha=sha(src),target={},near={})
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        if any(o.name.startswith(n) for n in ['红衣陶塑','三层龛架','三足香炉','积灰','横倒残灯','匾框','小烛座','烛余','褪红跪垫','原图辨读','墙脚稻秸','西墙穿带']):
            info['target'][o.name]=dict(vertices=len(o.data.vertices),faces=len(o.data.polygons),origin=list(o.location),role=o.get('功能'),lod=o.get('层级'),
                box=bbox(o),group=[g.name for g in o.users_collection],mats=[m.name for m in o.data.materials if m])
        if o.get('功能') in ('wall','prop','trunk','rootstone','floor'):
            a,b=bbox(o)
            if b[0]>-5.4 and a[0]<-4.6 and b[1]>5.8 and a[1]<6.6 and b[2]>-.002 and a[2]<.25:
                info['near'][o.name]=(a,b)
    if out.exists():assert info['sha']==load(out)['sha']
    else:dump(out,info)
    for name,s in info['target'].items():print(name,s['vertices'],[round(i,3)for i in s['origin']],s['group'][:1],s['mats'][:1])
    print('around',list(info['near']))
if __name__=='__main__':study()
