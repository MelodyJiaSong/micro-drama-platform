"""一片湖的远景。斜生林木以枝端簇叶代替树冠团块，湿岸石与几何层峰保持连贯。"""
import os,sys,math
sys.path.insert(0,os.path.dirname(__file__))
from banklight import *
from math import sin,cos,pi,tau
from monsoon import area as spread
from mathutils import Vector as V
from shoals import stones,feet
import numpy as np
def willow(g,x,y,z,h,*args):
    # 按枝梢二次分叉，所有叶柄端起自细枝，不在空中投放冠片。
    u=random.uniform;pick=random.choice
    r0=u(.018,.031)*h; mat=pick(g.wood);leaf=pick(g.tree)
    spin=u(0,tau);offset=V((u(-.105,.105),u(-.094,.094),.818))
    a=V((x,y,z-.151));low=a
    geo=g.geo
    for i in range(5):
        t=(i+1)/5.
        b=low+offset*(h*t)+V((u(-1,1)*r0,u(-1,1)*r0,0))
        geo.rod(mat,a,b,r0*(1.07-.161*i),r0*(.918-.161*i),6)
        a=b
        if i<1:continue
        for k in range(2 if i>1 else 1):
            ang=spin+i*1.274+2.93*k+u(-.35,.35)
            arm=V((cos(ang),sin(ang),u(.256,.861)))*u(.145,.323)*h
            p=a+arm
            geo.rod(mat,a,p,r0*.542,r0*.198,5)
            for m in range(3):
                phi=ang+(m-1)*1.391+u(-.57,.57)
                twig=V((cos(phi),sin(phi),u(.283,1.183)))*u(.082,.225)*h
                q=p+twig
                geo.rod(mat,p,q,r0*.214,r0*.069,4)
                for j in range(19):
                    orient=phi+j*2.39996
                    start=p+twig*u(.16,1.07)
                    dr=V((cos(orient),sin(orient),u(-.44,.978)))*h*u(.042,.105)
                    w=V((-dr.y,dr.x,u(-.031,.031)*h))*u(.185,.627)
                    c=start+dr*.54+V((0,0,h*.0116))
                    geo.face(leaf if j%3 else pick(g.tree),start,c-w,start+dr,c+w)
def bend(s):
    # 只调未占据实机格的山林。拉开西岸与莲台间距，不把高坡和粗树压在造像顶轮廓后面。
    def ease(t):
        u=np.clip(t,0.,1.)
        return u*u*(3.-2.*u)
    count=0
    for o in objects(s,'outside.mount'):
        if o.type!='MESH':continue
        if o.data.users>1:o.data=o.data.copy()
        mesh=o.data;n=len(mesh.vertices);count+=n
        ps=np.empty((n,3),np.float32);mesh.vertices.foreach_get('co',ps.ravel())
        m=np.array(o.matrix_world);w=ps@m[:3,:3].T+m[:3,3]
        x,y,z=w.T.copy()
        west=ease((-x-69.)/10.832)*ease((y+158.)/27.41)
        north=ease((-x-49.0)/9.21)*ease((y+55.)/13.)*ease((-y+7.)/18.)
        south=ease((-y-214.)/20.611)
        w[:,0]=x-26.68*west+7.87*north+6.382*south
        w[:,1]=y+19.754*north-21.317*south
        zscale=1.-.355*west-.268*north-.282*south
        w[:,2]=-.326+(z+.326)*zscale
        back=np.array(o.matrix_world.inverted())
        mesh.vertices.foreach_set('co',np.ascontiguousarray(w@back[:3,:3].T+back[:3,3],np.float32).ravel())
        mesh.update()
    bpy.context.view_layer.update()
    return count
def coast(s):
    # 水天间仍有二道干脊。平滑未植树的几何高点，不改岸脚和落地树木。
    for o in objects(s,'outside.mount'):
        if o.type!='MESH':continue
        if o.name.startswith(('林岸 · 山色','海雾后山 · 层峰')):
            bm=bmesh.new();bm.from_mesh(o.data);v=[p for p in bm.verts if (o.matrix_world@p.co).z>.11]
            for i in range(17):bmesh.ops.smooth_vert(bm,verts=v,factor=.826,use_axis_x=False,use_axis_y=False,use_axis_z=True)
            bm.to_mesh(o.data);bm.free();o.data.update()
            scan(o.active_material,'aerial_grass_rock',.778,.816,.72,.044,(.66,.721,.61))
        if o.name.startswith(('水天 · 远岸层林','远岫','林岸 · 山色','海雾后山 · 层峰')):
            mt=o.active_material
            for nd in mt.node_tree.nodes:
                if nd.type=='BSDF_PRINCIPLED':
                    nd.inputs['Specular IOR Level'].default_value=.129
    bpy.context.view_layer.update()
def wash(s,m,k):
    if k=='mercy':
        m['湖阵石材']=stones(s)
        placed={'石台状态':'maze'}
        m['守阵足位']=feet(s,placed,True)
        wetrock(s)
    for mt in list(bpy.data.materials):
        if '水际观音' in mt.name:scan(mt,'mossy_rock',.347,.57,.837,.00318,(.942,.948,.946))
        if '莲台洗石' in mt.name:scan(mt,'coast_sand_rocks_02',.577,.198,.526,.0067,(.78,.831,.833))
    col=s.objects['外海及莲湖'].users_collection[0]
    spread(s,col,'西岸折光',(-62.118,-79.05,4.626),(-65.08,-74.05,1.441),(4.612,3.36),294,(.968,.94,.846))
    spread(s,col,'石刻侧光',(-68.961,-73.292,3.66),(-65.094,-74.07,1.613),(3.737,3.966),232,(.775,.864,1))
    m['伴生叶落水']=pads(s)
    bpy.context.view_layer.update()
    m['水面格心']=waterline(s,m)
    print('岸边字台与全阵',examine_ford(s,m,k)['pads'],flush=True)
def revise_coast(s,m,k):
    random.seed(823532)
    sky(s);coast(s)
    m['湿岸林色']=upland(s,willow,True)
    m['远景展宽顶点']=bend(s)
    s.view_settings.exposure+=.19
    if k=='mercy' or k.startswith('maze'):wash(s,m,k)
    bpy.context.view_layer.update()
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        revise_coast(s,m,k)
        persist(folder,k,s,m)
