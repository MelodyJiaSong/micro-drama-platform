"""在实际 Blender 空景内复测镜头中心、焦距、硬表面净距及画幅覆盖。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from walkcheck import *
from bpy_extras.object_utils import world_to_camera_view
def survey(site,project_path,where):
    s=bpy.context.scene
    s.frame_set(1)
    bpy.context.view_layer.update()
    hard,ground=BV('hard'),BV('walk')
    out=dict(project=sha(project_path),site=site,issues=[],cameras={},scouts={},
             scope='镜头光心至建成地面、硬体、树干。仅净距与投影自洽性，叶片软遮挡及美术另看实渲。')
    shots={}
    def clearance(p):
        near=[geo.near(p,4)for geo in (hard,ground)]
        return min([(round(hit[2],5),hit[1]) for hit in near if hit]+[(4.,'≥4')])
    def sight(a,b):
        delta=V(b)-V(a)
        if delta.length<.059:return []
        hits=[]
        for geom in [hard,ground]:
            r=geom.ray(a,delta.normalized(),delta.length-.033)
            if r and r[2]<delta.length-.025:hits.append([r[1],round(r[2],4)])
        return hits
    for cam in s.objects:
        if cam.type!='CAMERA':continue
        c=cam.data
        eye=cam.matrix_world.translation
        axis=cam.matrix_world.to_quaternion()@V((0,0,-1))
        data=dict(eye=list(eye),axis=list(axis),lens=c.lens,kind=c.type,shift=[c.shift_x,c.shift_y],
                  near=c.clip_start,far=c.clip_end,sensor=c.sensor_width,clearance=clearance(eye))
        if c.type=='ORTHO':data['span']=c.ortho_scale
        if cam.name not in shots:
            out['scouts'][cam.name]=data
            if c.type=='PERSP'and data['clearance'][0]<.055:out['issues'].append([cam.name,'实拍位过近',data])
            continue
        info=shots[cam.name]
        plan=info['camera']
        goal=V(plan['target'])
        assert (eye-V(plan['eye'])).length<.0002 and abs(plan['lensMm']-c.lens)<.0001 and c.sensor_width==36
        err=axis.angle(goal-eye)
        pt=world_to_camera_view(s,cam,goal)
        if err>.0008 or max(abs(pt.x-.5),abs(pt.y-.5))>.00045 or not c.clip_start<pt.z<c.clip_end:
            out['issues'].append([cam.name,'光轴或裁剪',err,list(pt)])
        samples=[]
        for j in range(31):
            f=j/30-.5
            p=eye+V(info['camTravel'])*f
            samples.append([*clearance(p),round(f,3)])
        if min(samples)[0]<(.072 if info['n']==2 else .094):
            out['issues'].append([cam.name,'机身净空',min(samples)])
        data.update(camera=plan,focus=info['focus'],centre=list(pt),angleError=err,travelMetres=info['camTravel'],
                    samples=len(samples),minimumCameraClearance=min(samples),nearerForeground=sight(eye,goal))
        out['cameras'][cam.name]=data
    assert set(out['cameras'])==set(shots)
    for key in TITLES:
        if SITES[key]==site:
            assert all(key+'_'+q in out['scouts']for q in ANG)
    dump(where/(site+'_lenses.json'),out)
    stamp('镜头',len(out['cameras']),'勘景',len(out['scouts']),'异常',out['issues'])
if __name__=='__main__':
    rel,site,output=sys.argv[sys.argv.index('--')+1:]
    path=HERE/rel
    bpy.ops.wm.open_mainfile(filepath=str(path))
    survey(site,path,HERE/output)
