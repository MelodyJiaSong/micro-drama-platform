"""安葬前重访。湿脚底由世界坐标得出，在砾石、石缝和门槛连续变化，不依赖悬空的贴花。"""
import sys,os,random
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,persist,D
from niche import *
from stonefinish import finish,put
from collections import Counter
def relay(links,source,socket):
    if isinstance(source,(tuple,list,float,int)):socket.default_value=source
    else:links.new(source,socket)
def trace_group(points):
    t=bpy.data.node_groups.new('步痕 · 雨后碎石和门槛','ShaderNodeTree')
    t.interface.new_socket(name='潮气',in_out='OUTPUT',socket_type='NodeSocketFloat')
    def new(name,x,y,comment):
        z=t.nodes.new(name);z.location=(x,y);z.label=comment;return z
    def scalar(op,p,q,x,y):
        z=new('ShaderNodeMath',x,y,'');z.operation=op
        relay(t.links,p,z.inputs[0]);relay(t.links,q,z.inputs[1]);return z.outputs[0]
    def vector(op,p,q,x,y):
        z=new('ShaderNodeVectorMath',x,y,'');z.operation=op
        relay(t.links,p,z.inputs[0]);relay(t.links,q,z.inputs[1]);return z.outputs[1 if op in ('LENGTH','DISTANCE')else 0]
    geo=new('ShaderNodeNewGeometry',-2700,0,'沿地面实尺计算')
    pos=geo.outputs['Position']
    tex=new('ShaderNodeTexNoise',-2200,600,'砾石漏印')
    relay(t.links,pos,tex.inputs[0]);tex.inputs['Scale'].default_value=145;tex.inputs['Detail'].default_value=4.1
    layer=[]
    for i,(x,y,yaw)in enumerate(points):
        u=vector('SUBTRACT',pos,(x,y,0),-2320,-i*500)
        z=new('ShaderNodeVectorRotate',-2110,-500*i,'第 %d 步'%(i+1))
        z.rotation_type='Z_AXIS';relay(t.links,u,z.inputs['Vector']);z.inputs['Angle'].default_value=yaw
        top=vector('MULTIPLY',z.outputs['Vector'],(17.64,14.2,0),-1810,-i*500+43)
        heel=vector('MULTIPLY',z.outputs['Vector'],(22.52,22.25,0),-1810,-i*500-155)
        front=vector('DISTANCE',top,(0,.75,0),-1600,-i*500+43)
        tail=vector('DISTANCE',heel,(0,-1.53,0),-1600,-i*500-155)
        layer.append(scalar('MINIMUM',front,tail,-1370,-i*500))
    x=-1150
    while len(layer)>1:
        layer=[scalar('MINIMUM',layer[i],layer[i+1],x,-330*i)if i+1<len(layer)else layer[i]for i in range(0,len(layer),2)]
        x+=200
    humidity=scalar('MULTIPLY',tex.outputs['Fac'],1.18,-400,540)
    edge=scalar('ADD',layer[0],humidity,30,130)
    damp=scalar('SUBTRACT',1.574,edge,240,150)
    amt=scalar('MULTIPLY',damp,2.28,460,150);amt.node.use_clamp=True
    out=new('NodeGroupOutput',688,150,'沿行进方向由深到浅');t.links.new(amt,out.inputs[0])
    return t
def dye(mat,marks=None,amount=.77):
    tr=mat.node_tree;ns=tr.nodes
    bs=next((n for n in ns if n.type=='BSDF_PRINCIPLED'),None)
    if not bs:return
    def linkcolor(socket,channel,tint,strength):
        mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
        mix.label=channel;mix.location=bs.location+V((-304,-132 if '湿' in channel else -430))
        if socket.is_linked:tr.links.new(socket.links[0].from_socket,mix.inputs[1])
        else:mix.inputs[1].default_value=socket.default_value[:]
        relay(tr.links,strength,mix.inputs[0]);mix.inputs[2].default_value=tint
        tr.links.new(mix.outputs[0],socket)
    linkcolor(bs.inputs['Base Color'],'雨后阴面',(.506,.652,.721,1),amount)
    if marks:
        z=ns.new('ShaderNodeGroup');z.node_tree=marks;z.location=bs.location+V((-650,-645))
        linkcolor(bs.inputs['Base Color'],'履迹 · 受湿',(.207,.256,.221,1),z.outputs[0])
        q=ns.new('ShaderNodeMath');q.operation='MULTIPLY';q.location=bs.location+V((-235,-682))
        tr.links.new(z.outputs[0],q.inputs[0]);q.inputs[1].default_value=-.136
        off=ns.new('ShaderNodeMath');off.operation='ADD';off.location=bs.location+V((-34,-682))
        if bs.inputs['Roughness'].is_linked:tr.links.new(bs.inputs['Roughness'].links[0].from_socket,off.inputs[1])
        else:off.inputs[1].default_value=.425
        tr.links.new(q.outputs[0],off.inputs[0]);tr.links.new(off.outputs[0],bs.inputs['Roughness'])
def area(s,col,label,eye,focus,slant,energy,colour):
    d=bpy.data.lights.new(label,'AREA');d.energy=energy;d.color=colour;d.shape='RECTANGLE';d.size=slant[0];d.size_y=slant[1]
    ob=bpy.data.objects.new(label,d);col.objects.link(ob);ob.location=eye;ob.rotation_euler=(V(focus)-V(eye)).to_track_quat('-Z','Y').to_euler();ob['part']='lights.chambers'
def overcast(s):
    s.world=s.world.copy();tr=s.world.node_tree
    for bs in list(tr.nodes):
        if bs.type!='BACKGROUND':continue
        socket=bs.inputs[0]
        col=tr.nodes.new('ShaderNodeHueSaturation');col.location=(20,340)
        col.inputs['Saturation'].default_value=.193;col.inputs['Value'].default_value=.814
        if socket.is_linked:tr.links.new(socket.links[0].from_socket,col.inputs['Color'])
        else:col.inputs['Color'].default_value=socket.default_value[:]
        tint=tr.nodes.new('ShaderNodeMixRGB');tint.location=(251,390);tint.inputs[0].default_value=.49
        tint.inputs[2].default_value=(.469,.562,.632,1)
        tr.links.new(col.outputs[0],tint.inputs[1]);tr.links.new(tint.outputs[0],socket)
        bs.inputs['Strength'].default_value=.45
    for o in s.objects:
        if o.type!='LIGHT':continue
        if o.data.type=='SUN':
            o.data=o.data.copy();o.data.energy=.316;o.data.angle=.585;o.data.color=(.792,.866,1)
        if o.data.type=='AREA' and o.location.y<-.02:
            o.data=o.data.copy();o.data.energy*=.66;o.data.color=(.677,.823,.921)
def dress(s,m):
    overcast(s)
    geo=objects(s,'stonegate.ground')
    stones=[o for o in geo if o.name.startswith('圆砾散铺')]
    import numpy as np
    coords=[]
    for o in stones:
        q=np.empty((len(o.data.vertices),3),dtype=np.float32)
        o.data.vertices.foreach_get('co',q.ravel());M=np.asarray(o.matrix_world)
        coords.append(q@M[:3,:3].T+M[:3,3])
    vv=np.concatenate(coords)
    spots=[]
    for i in range(14):
        y=.219-i*.548
        x=vv[np.abs(vv[:,1]-min(y,-.216))<.113,0]
        mid=float((np.quantile(x,.08)+np.quantile(x,.92))*.5)if len(x)>50 else 0.
        sign=(-1)**i
        spots.append([round(mid+sign*.103,3),round(y,4),round((.168 if i<4 else .332)+sign*.116,4)])
    print('潮迹',spots,flush=True)
    t=trace_group(spots)
    for j,ob in enumerate(stones):
        mat=finish('阴日圆砾 '+str(j),['2E302C','515253','747675','9A9C94'],4.192,274,.00143,(.25,.444),(1,1.4,1),coat=.283,damp=True)
        dye(mat,t,.42);put(ob,mat)
    dust=finish('径底潮土',['171715','28251D','504C41','656361'],5.77,230,.0013,(.306,.566),coat=.049,damp=True)
    dye(dust,t,.53);put(s.objects['石径褐土'],dust)
    inside=finish('濡湿门槛',['222622','414953','676A65','8A8A7E'],2.36,299,.00128,(.224,.452),coat=.285,damp=True)
    dye(inside,t,.681)
    stone=finish('入口青石 · 微湿',['212720','4E504B','72756D','A3A18E'],3.441,233,.00115,(.33,.613),coat=.11,damp=True)
    dye(stone,None,.55)
    record=Counter();copies={}
    for ob in s.objects:
        if ob.type!='MESH':continue
        part=ob.get('part','')
        if part=='hallway.floor'and ob.name.startswith('整铺砂岩'):
            if ob.matrix_world.translation.y<1.04:put(ob,inside);record['门槛']+=1
            else:put(ob,stone)
            continue
        if part not in ('stonegate.walls','stonegate.doors','stonegate.roof','stonegate.gardenedge','stonegate.tree','stonegate.spray','stonegate.bush','stonegate.ground','stonegate.bridge','stonegate.forest'):continue
        if ob.name.startswith(('圆砾散铺','石径褐土')):continue
        for slot in ob.material_slots:
            old=slot.material
            if not old or not old.use_nodes:continue
            compact=part.split('.')[-1]
            printmark=part=='stonegate.spray' and not ob.name.startswith('叶片')
            key=(old.name,printmark,compact)
            if key not in copies:
                newmat=old.copy();newmat.name='雨浥 · '+old.name
                dye(newmat,t if printmark else None,.981 if compact in ('ground','spray','bush')else .818)
                copies[key]=newmat
            slot.material=copies[key];record[compact]+=1
    col=stones[0].users_collection[0]
    area(s,col,'门前散射天光',(-3.88,-4.555,7.311),(1,-3.46,.001),(7.61,4.34),426,(.801,.935,1))
    area(s,col,'湿槛回光',(.484,-3.45,2.03),(.21,.876,.16),(2.277,1.183),69,(.734,.915,.949))
    area(s,col,'侧窗回照',(3.489,-8.025,6.47),(-2.4,-.88,1.69),(3.734,4.713),361,(.906,.959,1))
    assert record['门槛']>0
    m['庭前履印']=dict(path=spots,units='m',surfaces=dict(record),design='阴天、未干足迹与原作重访的气氛推定。步距 0.548 米，碎石及门槛按三维表面坐标响应，毯上不延续。')
    s['雨后']=m['庭前履印']['design']
    bpy.context.view_layer.update()
if __name__=='__main__':
    src,v,*keys=sys.argv[sys.argv.index('--')+1:]
    path=D/v;path.mkdir(exist_ok=True)
    for k in keys:
        assert k=='shuiyue_after'
        _,m,s=load(src,k)
        dress(s,m);m['内殿版本']=v
        persist(path,k,s,m)
