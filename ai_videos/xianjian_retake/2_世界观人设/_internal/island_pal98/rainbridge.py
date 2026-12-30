"""洞天石桥·雨歇。两岸以原图桥头格和宫前转折定位。只为实机之外的远景续山。"""
import os,sys,random,math
sys.path.insert(0,os.path.dirname(__file__))
from embankment import *
from monsoon import overcast
from habitat import Grove
from orchardfinish import sprigs
from bpy_extras.object_utils import world_to_camera_view
from math import sin,cos,tau
def east(s,m):
    col=getcol(s,'outside.mount')
    for ob in objects(s,'outside.mount'):
        if ob.type!='MESH':continue
        pts=[ob.matrix_world@V(c)for c in ob.bound_box]
        if min(v.x for v in pts)<6 or max(v.y for v in pts)<-117:continue
        if ob.data.users>1:ob.data=ob.data.copy()
        a=ob.matrix_world;back=a.inverted()
        for pt in ob.data.vertices:
            v=a@pt.co
            if v.z>0:v.z*=.471
            pt.co=back@v
        ob.data.update()
        ob.location.x+=22.1
    W=Work(col,'outside.mount')
    moss=[finish('石桥远山'+str(i),c,.632,9.37,.043,(.631,.817),(.85,1.146,1.83),moss='4F573A')for i,c in enumerate([
        ['142722','273734','414D3F','758064'],['1C2321','223C2B','435247','565F40'],['181F16','283723','41502C','626F39']])]
    for i,mt in enumerate(moss):air(mt,19.7,86+i*6,.75)
    rocks=[finish('青石岸脚'+str(i),c,.786,123,.0098,(.415,.744),(1,.8,1.78),moss='3F452F',damp=True)for i,c in enumerate([
        ['161E1F','3E413D','60655C','908978'],['181E18','2F3A36','475043','73765B']])]
    for mt in rocks:air(mt,16.3,81.7,.771)
    g=Grove.__new__(Grove)
    g.geo=Earth(None);g.leaves=Earth(None)
    g.tree=[make_foliage('桥林'+str(i),t)for i,t in enumerate([
        ['0D2218','213C24','374927','647047'],['162510','2D3821','4E5B36','808C42'],['1A271D','324023','566637','8F9857']])]
    g.peach=[make_foliage('桥林花'+str(i),t)for i,t in enumerate([['7B3939','B27C72','DFB1AC','F4D6BD'],['692D29','C6726F','E69F98','F6CDC4']])]
    g.wood=[finish('林樾',['1C120C','39251D','594134','73634D'],1.54,74,.0026,(.52,.74),(1.05,1.29,.348))]
    for a in g.tree+g.wood+g.peach:air(a,14.7,71,.608)
    forest=0
    def surface_shape(j,x,y,a,b,h,xx,yy):
        t=(yy-y)/b;u=(xx-x)/a
        ridge=noise.ridged_multi_fractal(V((xx*.083,yy*.075,5.82+j)),.74,1.988,6,1.061,2.05)
        r=noise.fractal(V((xx*.173,yy*.148,.103+j)),.716,2.071,6)
        f=max(0,1-t*t-u*u+.152*r)*min(1,7*(1-abs(t)),7*(1-abs(u)))
        return -1.87+h*max(0,f)**1.162*(.557+.247*ridge+.123*r)
    # 画外山水不得切入 17 图桃林或 20 图门庭。
    for j,row in enumerate([(34.76,-21.72,8.13,26.1,4.41),(42.47,-42.35,15.2,25.8,9.81),
        (48.18,-12.57,17.95,31.8,12.04),(63.54,-63.12,21.45,36.3,15.62),
        (35.8,-83,9.13,35,11.6),(-8.7,-108.3,46,19.43,16.57),(13.48,-117.24,28.78,24.3,18.3),
        (47.13,26.64,18.19,29.2,17.6),(-19.93,75.21,53.25,22.81,18.43)]):
        x,y,a,b,ht=row
        nx=105;ny=162
        pts=[];fs=[]
        for v in range(ny+1):
            for u in range(nx+1):
                xx=x+a*(2*u/nx-1);yy=y+b*(2*v/ny-1)
                z=surface_shape(j,*row,xx,yy)
                pts.append((xx,yy,z));i=len(pts)-1
                if u and v:fs.append((i-nx-2,i-nx-1,i,i-1))
        W.mesh('睡莲池外 · 林脊',pts,fs,moss[j%3],True)
        if j>2:continue
        for _ in range(241):
            xx=x+a*random.uniform(-.99,.81);yy=y+b*random.uniform(-.97,.97)
            z=surface_shape(j,*row,xx,yy)
            if -.876<z<.45:
                cr=random.uniform(.246,1.397)
                g.geo.rock(random.choice(rocks),(xx,yy,z-.255),(cr,cr*1.193,cr*random.uniform(.73,1.438)),11,7,.231)
            elif z>.16 and random.random()<.292:
                g.woodlot(xx,yy,z-.133,random.uniform(2.63,6.11),random.random()<.167,True);forest+=1
    # 沿原木干所在非通行区增加高低树冠和林下植物，留桥头双像身后净空。
    for idx,v in enumerate(m['岸树接缝']):
        x,y,z=v['root']
        if not(-22<x<26 and -68<y<-25)or(abs(x-3.54)<3.1 and y>-50):continue
        if idx%3!=1:
            g.woodlot(x,y,min(.0,z),random.uniform(4.3,8.17),idx%5==1,True);forest+=1
        for _ in range(4):
            q=random.uniform(0,tau);u=random.uniform(.096,.318)
            g.bush(x+u*cos(q),y+u*sin(q),min(z+.035,.006),random.uniform(.42,1.02),random.uniform(.256,.67))
    unpack(g.geo,col,'outside.mount','长桥林樾 · 木与石')
    unpack(g.leaves,col,'outside.mount','长桥林樾 · 灌木与叶')
    print('雨后山林',forest,flush=True)
    return forest
def weather(s):
    overcast(s);s.view_settings.exposure+=.398
    mats={o.active_material for o in s.objects if o.type=='MESH' and o.active_material}
    for mt in mats:
        if not mt.name.startswith('长桥 · 湿板'):continue
        t=mt.node_tree;L=t.links;N=t.nodes
        bs=next(c for c in N if c.type=='BSDF_PRINCIPLED')
        pos=N.new('ShaderNodeNewGeometry');pos.location=(-1200,1270)
        no=N.new('ShaderNodeTexNoise');no.location=(-980,1290)
        no.inputs['Scale'].default_value=1.223;no.inputs['Detail'].default_value=5.77
        L.new(pos.outputs['Position'],no.inputs['Vector'])
        q=N.new('ShaderNodeMapRange');q.location=(-731,1330)
        for j,w in enumerate([.39,.597,.101,.966],1):q.inputs[j].default_value=w
        q.interpolation_type='SMOOTHSTEP';L.new(no.outputs[0],q.inputs[0])
        L.new(q.outputs[0],bs.inputs['Coat Weight']);bs.inputs['Coat Roughness'].default_value=.086
        c=bs.inputs['Base Color']
        a=N.new('ShaderNodeMixRGB');a.blend_type='MULTIPLY';a.location=(128,835)
        a.inputs[2].default_value=(.326,.361,.323,1)
        L.new(q.outputs[0],a.inputs[0]);L.new(c.links[0].from_socket,a.inputs[1]);L.new(a.outputs[0],c)
    for ob in objects(s,'outside.ocean'):
        if not ob.name.startswith('外海及莲湖'):continue
        for n in ob.active_material.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED':n.inputs['Roughness'].default_value=.113
            if n.type=='BUMP':
                n.inputs['Strength'].default_value=.356;n.inputs['Distance'].default_value=.0186
    area(s,getcol(s,'lotus.span'),'回光 · 桥南',(1.263,-40.17,5.82),(3.54,-42.27,1.14),(9.72,6.488),532,(1,.941,.846))
def compose(s,m):
    for n,eye,target,lens in [
       ('courtyard_wide',(3.59,-22.13,2.372),(3.16,-9.37,1.048),25.02),
       ('courtyard_side',(-3.873,-15.62,1.574),(2.73,-8.879,1.214),25.11),
       ('stonepair_wide',(3.57,-19.814,1.773),(3.412,-9.932,1.07),29.21),
       ('stonepair_side',(-1.34,-11.765,1.496),(2.013,-10.406,1.057),30.32),
       ('lotuslake_wide',(-10.18,-37.19,5.06),(2.628,-23.17,.922),24.46),
       ('lotuslake_side',(-12.12,-28.13,2.538),(3.26,-25.1,.872),24.814),
       ('lotusclose_front',(-.966,-24.57,.087),(2.374,-16.59,.423),29.027),
       ('lotusclose_side',(-5.472,-29.68,.118),(3.544,-29.84,.398),30.03),
       ('bridgeback_front',(3.54,-46.13,1.548),(3.451,-29.736,.724),18.56),
       ('bridgeback_reverse',(3.54,-37.998,1.576),(3.546,-42.346,.871),19.337),
       ('bridgeback_side',(-1.146,-44.67,1.611),(2.076,-41.348,1.11),25.394),
       ('bridgeback_wide',(3.678,-47.436,2.614),(3.35,-38.66,.932),21.176)]:
        camera(s,m,n,eye,target,lens)
    for n,x,y,span in [('lotuslake_plan',3.54,-26.584,57.15),('bridgeback_plan',3.54,-41.12,15.76),('courtyard_plan',3.488,-9.21,22.456)]:
        camera(s,m,n,(x,y,64),(x,y,0),32,span)
    bpy.context.view_layer.update()
    comp={}
    for key,v in m['造像细节'].items():
        ob=s.objects[key];x,y,z=v['anchor']
        south=y<-23
        for c in (['bridgeback_front','bridgeback_reverse','bridgeback_wide','bridgeback_plan']if south else ['stonepair_front','courtyard_side','stonepair_wide']):
            pts=[world_to_camera_view(s,s.objects[c],V((x,y,z+h))) for h in (.02,2.03)]
            assert all(.014<p.x<.986 and .012<p.y<.988 and p.z>0 for p in pts),(key,c,pts)
            comp.setdefault(c,{})[v['role']]=[[round(q,5)for q in p]for p in pts]
    m['双像框位']=comp
    print('桥南框位',comp['bridgeback_front'],flush=True)
if __name__=='__main__':
    src,ver,k=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    _,m,s=load(src,k)
    random.seed(171934)
    compose(s,m);weather(s)
    m['桥外加树']=east(s,m);m['花枝实测']=sprigs(s)
    s['水面设计']='桥外近林与湿石为可拍化推断。宫前西东两像南望，桥南两像北望。原实机桥头和路宽不动。'
    persist(folder,k,s,m)
