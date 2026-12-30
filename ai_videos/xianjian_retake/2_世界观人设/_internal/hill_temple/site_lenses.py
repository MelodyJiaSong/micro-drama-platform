"""从修订母工程重新打开环境勘景相机，检测净空、落点、光轴和两簇药草的真实表面连接。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from walkcheck import *
from bpy_extras.object_utils import world_to_camera_view
from botanical_repair import parts,measure
from lumina import exposure
def audit(site,ver):
    dest=HERE/ver
    path=dest/(site+'.blend');signature=sha(path)
    assert not (dest/(site+'_lenses.json')).is_file()
    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False)
    scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
    lens=load(dest/(site+'_layout.json'))
    fields={c['camera']:c for k,row in lens.items() for c in row['views'].values()}
    extras=('hill_topology town_edge slope_sign branch_high herb_violet herb_vermilion' if site=='hill' else
            'temple_topology gate_cross broken_wood well_side southern_bend structure rear east_cut altar_detail lateral_walk ceramics').split()
    result=dict(project=signature,site=site,issues=[],scouts={},scope='只核对环境相机、细部机位和空间实体。无镜头绑定或动态检查。')
    if site=='hill':
        before=load(dest/'plants.json')
        assert before['project']==signature
        result['plants']={}
        for name in before['plants']:
            q=measure(name,parts(name))
            assert q['detached']==0 and q['objects']==before['plants'][name]['after']['objects'] and q['intersections']>0
            result['plants'][name]=q
    hard=BV('hard');land=BV('walk')
    for name in [*fields,*extras]:
        cam=scene.objects[name];c=cam.data
        p=cam.matrix_world.translation;axis=cam.matrix_world.to_quaternion()@V((0,0,-1))
        target=V(fields[name]['target'] if name in fields else cam['落点'])
        seg=target-p;uv=world_to_camera_view(scene,cam,target)
        near=min([(round(x[2],5),x[1])for x in (hard.near(p,4),land.near(p,4))if x]+[(4.,'≥4')])
        nominal=cam.get('曝光',.885 if '三更' in scene.world.name else exposure(name))
        obj=dict(eye=list(p),axis=list(axis),lens=c.lens,kind=c.type,shift=[c.shift_x,c.shift_y],
             near=c.clip_start,far=c.clip_end,sensor=c.sensor_width,clearance=near,exposure=nominal,projection=list(uv),
             angleErrorRad=axis.angle(seg),target=list(target),occlusion=[])
        if c.type=='ORTHO':obj['span']=c.ortho_scale
        for surface in (hard,land):
            hit=surface.ray(p,seg.normalized(),seg.length-.033)
            if hit:obj['occlusion'].append([hit[1],round(hit[2],5)])
        if name in fields:
            declared=fields[name]
            if (p-V(declared['eye'])).length>1e-4 or obj['angleErrorRad']>.002:result['issues'].append([name,'位姿不符'])
            if abs((c.ortho_scale if declared['span'] else c.lens)-(declared['span']or declared['lens']))>.001:result['issues'].append([name,'焦距或正交宽度不符'])
        if c.type=='PERSP' and near[0]<.055:result['issues'].append([name,'硬体净距不足',near])
        result['scouts'][name]=obj
    assert sha(path)==signature
    stamp('环境机位',len(result['scouts']),'问题',result['issues'])
    dump(dest/(site+'_lenses.json' if not result['issues'] else site+'_lenses_diagnosis.json'),result)
    assert not result['issues']
if __name__=='__main__':audit(*sys.argv[sys.argv.index('--')+1:])
