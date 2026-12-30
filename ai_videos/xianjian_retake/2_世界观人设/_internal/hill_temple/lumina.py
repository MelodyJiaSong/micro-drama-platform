"""真实摄影机和天光。使用传感器宽度 36 mm，不改变台地、阴影或墙面相对位置。"""
from atelier import *
def camera(group,name,eye,target,lens,span=None,cut=None,shift=0):
    c=bpy.data.cameras.new(name);obj=link(name,c,group,eye,0,'camera')
    c.sensor_width=36;c.sensor_fit='HORIZONTAL';c.lens=lens
    if span:c.type='ORTHO';c.ortho_scale=span
    c.clip_start=cut or .022;c.clip_end=1700;c.display_size=.17;c.shift_y=shift
    c.passepartout_alpha=.87
    obj.rotation_mode='QUATERNION'
    direction=V(target)-V(eye)
    obj.rotation_quaternion=Quaternion((1,0,0,0))if direction.xy.length<.001 and direction.z<0 else direction.to_track_quat('-Z','Y')
    obj['落点']=list(target)
    return obj
def scout(key,angle,eye,target,lens,span=None,cut=None):
    ob=camera('70 · 机位/'+TITLES[key],key+'_'+angle,eye,target,lens,span,cut)
    ob['角度']=ANG.get(angle,angle)
    ob['空间']=key
    VIEWS[key][angle]=dict(camera=ob.name,eye=list(ob.location),target=list(target),lens=float(lens),span=span)
    return ob
def cameras(site):
    if site=='temple':
        ob=scout('temple','front',(.949,-10.184,1.548),(-2.253,2.22,1.928),19.66)
        scout('temple','reverse',(-.532,-.64,1.532),(1.323,-12.93,.686),25.1)
        scout('temple','side',(14.14,-4.823,1.375),(5.739,4.19,2.214),26)
        scout('temple','wide',(5.979,-28.373,6.228),(-8.241,3.629,1.297),24.22)
        scout('temple','plan',(-3.797,4.68,32),(-3.797,4.68,0),29,40.616)
        scout('shrine_hall','front',(1.452,.415,1.376),(-.316,9.82,.969),22.35)
        scout('shrine_hall','reverse',(1.271,10.763,1.425),(-.284,.066,1.028),23.15)
        scout('shrine_hall','side',(4.841,5.216,1.433),(-2.053,5.607,.937),16.19)
        scout('shrine_hall','wide',(-4.848,.593,2.076),(-.662,7.681,.815),17.3)
        scout('shrine_hall','plan',(0,5.77,17),(0,5.77,0),25,22.61,14.226)
        camera('71 · 实查','altar_detail',(.972,7.624,1.556),(-.905,10.844,1.08),36)
        camera('71 · 实查','ceramics',(.812,1.073,.64),(-.302,3.508,.29),56)
        camera('71 · 实查','well_side',(-16.577,3.587,1.184),(-13.85,5.305,.321),34)
        camera('71 · 实查','gate_cross',(0,-3.389,1.545),(-.105,1.,1.092),28)
        camera('71 · 实查','lateral_walk',(3.06,1.326,1.58),(-2.944,5.015,1.01),21)
        camera('71 · 实查','structure',(-2.668,8.622,.796),(3.863,5.226,3.58),21)
        camera('71 · 实查','rear',(-14.168,21.753,1.781),(-.6,7.536,2.306),24)
        camera('71 · 实查','broken_wood',(10.886,6.521,2.365),(5.53,5.571,3.62),42)
        camera('71 · 实查','southern_bend',loc('temple',130,69,1.479),loc('temple',136,66,.827),36)
        camera('71 · 实查','temple_topology',(21,-18.27,33),(21,-18.27,0),27,224)
        camera('71 · 实查','east_cut',loc('temple',104,12.9,1.66),loc('temple',93,14,1.17),30)
    else:
        def cam(angle,start,end,lens,span=None):
            return scout('hill',angle,loc('hill',*start),loc('hill',*end),lens,span)
        ob=cam('front',(162.86,62.452,1.826),(144.67,56.841,1.129),25.8)
        cam('reverse',(149.7,51.83,1.73),(158.83,61.711,.937),28)
        cam('side',(163.551,58.58,1.401),(151.11,62.6,.925),30)
        cam('wide',(168.953,63.185,3.96),(146.787,57.59,.499),23)
        # 俯视图横向旋转以使进路在下，Y方向指向西上。
        plan=cam('plan',(151.33,58.697,31),(151.33,58.697,0),31,28.94)
        plan.rotation_quaternion=Quaternion(V((0,0,1)),radians(68))
        camera('71 · 实查','hill_topology',(-1.53,-1.84,42),(-1.53,-1.84,0),28,245)
        for k,start,end,lens in [('slope_sign',(22,4,1.42),(17.4,1.1,.86),32),('branch_high',(148,41,1.46),(140,36,1.1),28),('town_edge',(166,62,1.57),(177,64,.98),25),('herb_violet',(94,-19,.48),(93,-22,.31),61),('herb_vermilion',(63,45,.69),(64,48,.25),62)]:
            camera('71 · 实查',k,loc('hill',*start),loc('hill',*end),lens)
    bpy.context.scene.camera=ob
def light(name,kind,point,aim,energy,rgb,size,shape='DISK',tall=None):
    data=bpy.data.lights.new(name,kind)
    ob=link(name,data,'60 · 天光',point,0,'light')
    data.energy=energy;data.color=rgb
    if kind=='AREA':
        data.shape=shape;data.size=size
        if tall:data.size_y=tall
    if kind=='SUN':data.angle=size
    if kind=='POINT':data.shadow_soft_size=size
    ob.rotation_euler=(V(aim)-V(point)).to_track_quat('-Z','Y').to_euler()
    return ob
def world(site):
    s=bpy.context.scene
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    w=bpy.data.worlds.new('寅末 · 晓' if site=='temple' else '三更 · 霁月')
    w.use_nodes=True;s.world=w
    n=w.node_tree.nodes;connect=w.node_tree.links.new
    bg=n.get('Background');bg.location=(620,100)
    n.get('World Output').location=(891,100)
    sky=n.new('ShaderNodeTexCoord');sky.location=(-913,0)
    q=n.new('ShaderNodeSeparateXYZ');q.location=(-641,154);connect(sky.outputs['Normal'],q.inputs[0])
    m=n.new('ShaderNodeMath');m.operation='ADD';m.inputs[1].default_value=.765;m.location=(-428,84)
    connect(q.outputs[2],m.inputs[0])
    r=n.new('ShaderNodeValToRGB');r.location=(-193,132)
    connect(m.outputs[0],r.inputs[0])
    night=site=='hill'
    r.color_ramp.elements.remove(r.color_ramp.elements[1])
    values=[(.03,(.066,.143,.312)),(.52,(.191,.332,.585)),(.744,(.383,.498,.645)),(.84,(.151,.174,.201)),(1,(.04,.046,.051))] if night else [(.02,(.281,.489,.814)),(.58,(.878,1.092,1.427)),(.737,(1.634,1.843,2.124)),(.852,(.519,.595,.64)),(1,(.173,.203,.241))]
    r.color_ramp.interpolation='EASE'
    for i,(position,rgb) in enumerate(values):
        e=r.color_ramp.elements.new(position) if i else r.color_ramp.elements[0]
        e.position=position;e.color=(*rgb,1)
    connect(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.564 if night else .854
    if night:
        light('月光','SUN',(-52,-6,17),(0,0,0),1.26,(.601,.764,1.),.035)
        light('岩壁返光','SUN',(42,-15,28),(0,0,0),.39,(.657,.771,1.),.50)
        light('微月透云','SUN',(0,2,27),(0,0,0),.396,(.693,.811,1.),.496)
        for name,(u,v)in CULTIVARS.items():
            x,y,z=loc('hill',u,v)
            light(name+' · 侧方天光','AREA',(x+1.75,y-1.41,z+2.348),(x,y,z+.25),9,(.659,.792,1.),1.73)
            light(name+' · 草缘薄光','AREA',(x-1.62,y+.56,z+1.401),(x,y,z+.291),5.27,(.779,.891,1.),1.07)
        bg.inputs[1].default_value=.498
    else:
        light('晨光','SUN',(17,-31,14),(0,0,0),4.92,(1,.734,.47),.044)
        light('门外散射','AREA',(.01,-1.511,1.19),(0,7.486,.943),41,(.718,.842,1),1.69,'RECTANGLE',1.818)
        # 室内补光面的四角和发光面须完全位于砌体以内，防止屋外生出直线亮斑。
        light('青砖返照','AREA',(-.62,4.838,.162),(-.62,4.91,4.29),21,(1.,.683,.528),6.4)
        light('破瓦漫射','AREA',(-.895,6.473,3.237),(-.895,6.866,.018),56,(.811,.914,1),6.7,'RECTANGLE',4.38)
        light('窗侧返光','AREA',(3.742,.833,1.955),(1.788,4.03,.01),18,(1.,.847,.713),1.783,'RECTANGLE',1.194)
        light('幔侧返光','AREA',(-3.355,4.011,2.815),(-4.195,3.741,.223),32,(.901,.86,.761),2.837)
        light('殿心回光','AREA',(.37,8.122,2.258),(.061,.066,1.152),43,(.854,.799,.704),5.555,'RECTANGLE',3.414)
        light('后案间接光','AREA',(-1.431,8.51,2.721),(-.951,10.69,.831),18,(.954,.797,.653),1.96,'RECTANGLE',1.158)
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=.885 if night else 0.
    s.render.engine='CYCLES';s.cycles.samples=36;s.cycles.use_denoising=True
    s.cycles.max_bounces=7;s.cycles.diffuse_bounces=4;s.cycles.glossy_bounces=3
    s.cycles.transparent_max_bounces=8
    s.cycles.sample_clamp_indirect=4.4
    s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
    s.render.fps=24;s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
def setup_gpu(scene):
    try:
        pref=bpy.context.preferences.addons['cycles'].preferences
        pref.compute_device_type='OPTIX';pref.refresh_devices()
        use=False
        for dev in pref.devices:
            dev.use=dev.type=='OPTIX'
            if dev.use:use=True
        if use:scene.cycles.device='GPU'
        stamp('device',scene.cycles.device)
    except Exception as ex:stamp('CPU',repr(ex))
def exposure(cam):
    return (1.28 if cam.startswith('shrine_hall')or cam in ['altar_detail','structure','lateral_walk','ceramics']else .0)
