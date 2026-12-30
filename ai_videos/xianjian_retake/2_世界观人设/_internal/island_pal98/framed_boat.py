"""登岛机位的船身入画实测。使用渲染相同的宽高比、带倒角实体和机位矩阵。"""
import bpy
import numpy as np
from memorial import camera
from niche import objects
def coverage(s,m):
    deps=bpy.context.evaluated_depsgraph_get()
    clouds=[];names=[]
    for ob in objects(s,'island.boat'):
        if ob.hide_render or any(k in ob.name for k in ('缆','系绳','绳结','麻绳','桩','水印','水花','浪花','泊影')):continue
        item=ob.evaluated_get(deps);mesh=item.to_mesh()
        try:
            count=len(mesh.vertices)
            if not count:continue
            pos=np.empty(3*count,dtype=np.float32);mesh.vertices.foreach_get('co',pos)
            world=np.column_stack([pos.reshape(-1,3),np.ones(count)])@np.array(item.matrix_world).T
            clouds.append(world);names.append(ob.name)
        finally:item.to_mesh_clear()
    pts=np.vstack(clouds)
    lo=pts.min(0);hi=pts.max(0)
    assert len(pts)>200 and any('舷'in k for k in names),(len(pts),names[:24])
    def sample(o):
        P=o.calc_matrix_camera(deps,x=1152,y=648,scale_x=1.,scale_y=1.)
        matrix=np.array(P@o.matrix_world.inverted())
        clip=pts@matrix.T
        q=clip[:,3:4]
        assert q.min()>.02
        screen=.5+clip[:,:2]/q*.5
        values=screen.min(0).tolist()+screen.max(0).tolist()
        margin=min(*values[:2],1-values[2],1-values[3])
        return dict(归一化边界=values,最小余边=margin,焦距毫米=o.data.lens,正交宽度=o.data.ortho_scale if o.data.type=='ORTHO'else None)
    views={}
    for side in ['front','side','reverse','wide','plan']:
        name='landing_'+side
        if name not in m['cameras']:continue
        c=m['cameras'][name];o=s.objects[name]
        before=sample(o);margin=before['最小余边']
        if margin<.056:
            # 兼顾低潮时的舷底和最高的桨柄。保留原来的镜心、视线及焦平面，只在确实缺边时增加覆盖。
            factor=.429/(.5-margin)
            assert factor>.639,(before,names,lo,hi)
            width=c.get('span')
            camera(s,m,name,c['eye'],c['target'],c['lens'] if width else c['lens']*factor,width/factor if width else None)
            bpy.context.view_layer.update()
        after=sample(o)
        assert after['最小余边']>=.055,(name,after)
        views[name]=dict(原值=before,复核=after)
    assert len(views)==5
    result=dict(画幅=[1152,648],说明='包含水下部分，核对船体和桨的几何边界，岸绳与桩另查。这里不判断遮挡。',点数=len(pts),舟件=names,边界米=[lo[:3].tolist(),hi[:3].tolist()],机位=views)
    print('船体五向余边',[(k,round(v['原值']['最小余边'],4),round(v['复核']['最小余边'],4)) for k,v in views.items()],flush=True)
    return result
