"""主山径的远缘侵蚀、坡脊灌丛和距离雾。所有相机共用。"""
from atelier import *
def erode(k):
    if k!='hill':return
    f=surface(k)
    v,u=np.indices(f.shape)
    x=f.x0+u*f.step;y=f.y0+v*f.step
    h=f.h
    z=(TOWN[0]-x)*.094+(y-TOWN[1])*.052+.24*np.sin(.18*x-.12*y)+.19*np.cos(.21*y+.13*x)
    def pulse(x):
        p=np.clip(x,0,1)
        return p*p*(3-2*p)
    spur=np.maximum(np.exp(-(((x-9.42)/9.91)**2+((y+25.32)/7.61)**2)**2),.855*np.exp(-(((x-11.14)/8.47)**2+((y+7.6)/8.45)**2)**2))
    delta=pulse((f.d-.27)/.66)*pulse((h-z-.154)/1.53)*pulse((x+10)/6)*pulse((32-x)/5)*pulse((-y+4)/6)
    change=delta*np.maximum(h-z-.159,0)*.912*spur
    h-=change
    stamp('远缘迎风面剥蚀，等高差（米）',float(change.max()),'最大路内变化',float(np.max(change[f.d<=0])))
    assert np.max(change[f.d<=0])==0
def veil(m,night,forest=False):
    tree=m.node_tree;ln=tree.links.new
    def put(name,pos):
        ob=tree.nodes.new('ShaderNode'+name);ob.location=pos;return ob
    dest=next((x for x in tree.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output),None)
    if not dest or not dest.inputs[0].links:return
    original=dest.inputs[0].links[0].from_socket
    data=put('CameraData',(654,-631));d=put('MapRange',(876,-637))
    d.label='山谷水汽 · 距离衰减'
    ln(data.outputs['View Distance'],d.inputs[0])
    # 只在一次相机光线加入空气透视。间接光、阴影和透光保持原有着色。
    if forest:a,b,c,e=59,320,.038,.407
    else:a,b,c,e=14.4,126.,0.,.348
    for slot,value in enumerate((a,b,c,e),1):d.inputs[slot].default_value=value
    f=put('Math',(1142,-442));f.operation='MULTIPLY'
    path=put('LightPath',(835,-354))
    ln(path.outputs['Is Camera Ray'],f.inputs[0]);ln(d.outputs[0],f.inputs[1])
    mist=put('Emission',(1365,-449))
    mist.label='山谷散射'
    def colour(n):
        return (.049,.078,.118,1) if n else (.524,.693,.891,1)
    socket=mist.inputs['Color'];socket.default_value=colour(night)
    socket.keyframe_insert(data_path='default_value',frame=48)
    socket.default_value=colour(not night)
    socket.keyframe_insert(data_path='default_value',frame=49)
    socket.default_value=colour(night)
    mix=put('MixShader',(1627,151))
    ln(original,mix.inputs[1]);ln(mist.outputs[0],mix.inputs[2]);ln(f.outputs[0],mix.inputs[0])
    dest.location=1860,86;ln(mix.outputs[0],dest.inputs[0])
def balance(k):
    s=bpy.context.scene
    for name in ['泥路与高草','崖石','旧页岩','青苔石','树皮','松叶','莎草','乌青叶','青冈叶','雾岚深林']:
        if name in MAT:veil(MAT[name],k=='hill',name=='雾岚深林')
    # 远处林脊用光滑的树冠法线混合局部的细法线，抑制背光时山林渲染成亮三角的现象。
    m=MAT['雾岚深林'];t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    inp=bs.inputs['Normal'];prev=inp.links[0].from_socket
    mix=t.nodes.new('ShaderNodeMixRGB');mix.location=365,-288
    mix.inputs[0].default_value=.602;mix.inputs[2].default_value=(0,0,1,1)
    t.links.new(prev,mix.inputs[1]);t.links.new(mix.outputs[0],inp)
    if k=='hill':
        s.view_settings.look='AgX - Medium Low Contrast'
        s.view_settings.exposure=.695
        for o in s.objects:
            if o.type=='CAMERA' and .84<float(o['曝光'])<1.02:o['曝光']=.695
        sun=bpy.data.objects['月光'].data
        sun.angle=.119;sun.energy=.884;sun.color=(.698,.827,1.)
        bpy.data.objects['微月透云'].data.energy=.432
        bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
        bg.inputs[1].default_value=.748
        # 空间统一的漫射返光，不能只照亮一部机位。
        from lumina import light
        light('谷雾散射','AREA',(36.76,-30.42,10.43),(43.05,-17.99,2.76),523,(.703,.837,1.),13.73)
        light('石壁返青','AREA',(54.32,-13.39,9.4),(46.24,-25.81,3.42),346,(.847,.913,.758),11.62)
        light('岭下天光','AREA',(26.33,-13.37,11.64),(32.84,-5.67,4.6),308,(.73,.768,1.),8.53)
    s.frame_set(1)
