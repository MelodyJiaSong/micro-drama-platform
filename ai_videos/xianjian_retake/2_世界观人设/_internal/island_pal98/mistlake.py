"""给读字点补足水面、石灰岩风化和西岸视距。保留雕刻、脚位及整幅通路。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from embankment import *
from monsoon import overcast

def ridgeline(s):
    # 原西山直接压到近处莲台的侧景。移开无实机地标的远山；增添真实起伏的第二、第三道坡。
    col=getcol(s,'outside.mount')
    for ob in objects(s,'outside.mount'):
        if ob.type!='MESH':continue
        west=max(v.x for v in world(ob))<=-70
        if west:
            ob.location.x-=34.2
            if ob.data.users>1:ob.data=ob.data.copy()
            a=ob.matrix_world;back=a.inverted()
            for pt in ob.data.vertices:
                v=a@pt.co
                if v.z>0:v.z=v.z*.352
                pt.co=back@v
            ob.data.update()
    W=Work(col,'outside.mount')
    hues=[['172123','26383B','3B4C45','5C6550'],['151F1B','213733','384E41','5A6D4C'],['101D1A','24332C','3B4A33','5B6648']]
    moss=[finish('层峦湿林'+str(i),c,.615,7.1,.086,(.674,.852),(.737,1.115,1.343),moss='334229')for i,c in enumerate(hues)]
    for i,mt in enumerate(moss):air(mt,17.1,73.4+i*6.2,.811)
    for j,(x,y,a,b,ht)in enumerate([(-68,-7,31,18,6.3),(-95,-21,27,21,7.7),(-101,-65,19,41,6.72),(-100,-117,22,41,11.7),(-140,-92,32,71,17.2),(-63,-146,27,20,9.81),(-86,6,69,17,12.73)]):
        nx=144;ny=126
        pts=[];fs=[]
        for m in range(ny+1):
            t=2*m/ny-1
            for n in range(nx+1):
                u=2*n/nx-1;xx=x+u*a;yy=y+t*b
                h=noise.ridged_multi_fractal(V((xx*.087,yy*.072,73.15+j)),.718,2.016,7,1.08,1.935)
                q=noise.fractal(V((xx*.151,yy*.187,.341+j)),.716,2.07,5)
                r=max(0,1-u*u-t*t+.106*q)*min(1,6*(1-abs(t)),7*(1-abs(u)))
                z=-1.135+ht*r**1.16*(.573+.227*h+.132*q)
                pts.append((xx,yy,z));i=len(pts)-1
                if m and n:fs.append((i-nx-2,i-nx-1,i,i-1))
        W.mesh('林岸 · 山色',pts,fs,moss[j%3],True)
    waters=objects(s,'outside.ocean')
    for ob in waters:
        if not ob.name.startswith('外海及莲湖'):continue
        for n in ob.active_material.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED':n.inputs['Roughness'].default_value=.125
            if n.type=='BUMP':
                n.inputs['Strength'].default_value=.327
                n.inputs['Distance'].default_value=.0146

def pigment(s):
    # 粗糙度和半厘米级水流痕用实际物体坐标。眼角和指尖仍由原雕网格和刻深控制。
    mt=next(m for m in bpy.data.materials if '水际观音' in m.name)
    tr=mt.node_tree;n=tr.nodes;L=tr.links.new
    old=next(nd for nd in n if nd.type=='VALTORGB')
    for z,c in zip(old.color_ramp.elements,['2A312B','898675','CBC5B4']):
        z.color=rgb(c)
    geom=n.new('ShaderNodeNewGeometry')
    scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(1.41,1.41,.79)
    L(geom.outputs['Position'],scale.inputs[0])
    rough=n.new('ShaderNodeTexNoise');rough.inputs['Scale'].default_value=28;rough.inputs['Detail'].default_value=7.5;rough.inputs['Roughness'].default_value=.744
    L(scale.outputs[0],rough.inputs['Vector'])
    linear=n.new('ShaderNodeValToRGB');linear.color_ramp.elements[0].position=.365;linear.color_ramp.elements[1].position=.612
    linear.color_ramp.elements[0].color=rgb('535846');linear.color_ramp.elements[1].color=rgb('F9F2E4')
    L(rough.outputs[0],linear.inputs[0])
    bs=next(k for k in n if k.type=='BSDF_PRINCIPLED')
    inp=bs.inputs['Base Color']
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.736
    L(inp.links[0].from_socket,mix.inputs[1]);L(linear.outputs['Color'],mix.inputs[2]);L(mix.outputs[0],inp)
    grain=n.new('ShaderNodeBump');grain.inputs['Strength'].default_value=.48;grain.inputs['Distance'].default_value=.0036
    if bs.inputs['Normal'].is_linked:L(bs.inputs['Normal'].links[0].from_socket,grain.inputs['Normal'])
    L(rough.outputs[0],grain.inputs['Height']);L(grain.outputs[0],bs.inputs['Normal'])
    for i,a in enumerate([geom,scale,rough,linear,mix,grain]):a.location=(-1298+i*289,-834)
    base=mosaic(finish('莲台洗石',['1D2722','433F34','776956','ACA697'],4.28,222,.00235,(.437,.63),(1.1,1.37,1.23),moss='455029',damp=True),0)
    for ob in objects(s,'maze.mercy'):
        if title(ob)=='台心':put(ob,base)

def mercy(s,m):
    random.seed(3372)
    n=inlet(s)
    old=promontory(s)
    liftwater(s)
    neck(s)
    m['湖岸复原']=dict(ribs=ribs(s),source=n,rim=old,water=.194)
    # 可达位置、朝向和题字不改。用平整窄面供脚底实测及水中反光。
    ridgeline(s)
    pigment(s)
    overcast(s)
    s.view_settings.exposure+=.724
    col=getcol(s,'maze.mercy')
    x,y=-65.085,-74.059
    for i,(dx,dy,z,w,e) in enumerate([(-4.71,-4.88,6.69,6.59,1352),(3.62,3.37,4.93,5.13,858)]):
        area(s,col,'莲池 · 云隙'+str(i),(x+dx,y+dy,z),(x,y,1.284),(w,w*.84),e,(1,.954,.881)if i==0 else(.851,.93,1))
    for nm,eye,look,mm in [('front',(x-.077,y-6.728,1.46),(x,y,1.067),29.6),
         ('reverse',(x+.06,y+6.91,1.37),(x,y,1.126),30.6),
         ('side',(x+6.728,y-.297,1.369),(x,y,1.042),30.4),
         ('wide',(x-3.12,y-7.93,3.15),(x+1.49,y-.32,.614),28.99)]:
        camera(s,m,'mercy_'+nm,eye,look,mm)
    camera(s,m,'mercy_plan',(x+1.538,y-.424,43),(x+1.538,y-.424,0),32,9.76)
    # 正面近照露出完整头冠，东面保留真实毫米刻槽。
    camera(s,m,'course_grace',(x+.317,y-2.567,2.178),(x,y,1.929),37.9)
    bpy.context.view_layer.update()
    print('山口复查',check(s,m),flush=True)
    inspect_base(s,m)
    s['西岸说明']='山形、雨后石色、莲梗与天光为造型推断。莲台、观音、东来题字和叶列依225档固定。'
if __name__=='__main__':
    src,ver,k=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    _,m,s=load(src,k)
    mercy(s,m)
    persist(folder,k,s,m)
