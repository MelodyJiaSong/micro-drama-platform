"""跨项目共用山群坐标和有厚度的山谷。远山来自真实起伏网格，无照片布景。"""
from atelier import *
from finish import init,linear
SKY='05 · 相望群峰'
def skyveil(k):
    night=k=='hill'
    world=bpy.context.scene.world
    tree=world.node_tree
    def q(typ,x,y):
        n=tree.nodes.new('ShaderNode'+typ);n.location=x,y;return n
    link=tree.links.new
    bg=next(a for a in tree.nodes if a.type=='BACKGROUND')
    src=next(a for a in tree.nodes if a.type=='TEX_COORD').outputs['Normal']
    original=next(a for a in tree.nodes if a.type=='VALTORGB').outputs[0]
    scale=q('VectorMath',-660,-186);scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(1.1,1.1,7);link(src,scale.inputs[0])
    noise=q('TexNoise',-377,-256)
    noise.inputs['Scale'].default_value=2.88;noise.inputs['Detail'].default_value=6.4;noise.inputs['Roughness'].default_value=.642
    link(scale.outputs[0],noise.inputs[0])
    ramp=q('ValToRGB',-71,-212)
    e=ramp.color_ramp.elements
    e[0].position=.315;e[0].color=(.56,.665,.724,1)
    e[1].position=.682;e[1].color=(1.24,1.24,1.31,1)
    link(noise.outputs[0],ramp.inputs[0])
    mix=q('MixRGB',235,-100);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.632
    link(original,mix.inputs[1]);link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bg.inputs[0])
    if night:
        # 真实方向的半度银月，薄云只影响光度。
        direction=V((-52.,-6.,17.)).normalized()
        dot=q('VectorMath',-680,-643);dot.operation='DOT_PRODUCT';link(src,dot.inputs[0])
        dot.inputs[1].default_value=-direction
        disk=q('MapRange',-344,-601)
        disk.inputs['From Min'].default_value=cos(radians(.416));disk.inputs['From Max'].default_value=cos(radians(.341))
        disk.inputs['To Max'].default_value=3.4;link(dot.outputs['Value'],disk.inputs[0])
        add=q('MixRGB',412,-294);add.blend_type='ADD';add.inputs[0].default_value=1
        path=q('LightPath',-89,-827)
        twilight=q('MixRGB',156,-418);twilight.blend_type='MULTIPLY'
        link(path.outputs['Is Camera Ray'],twilight.inputs[0]);link(mix.outputs[0],twilight.inputs[1]);twilight.inputs[2].default_value=(.222,.226,.235,1)
        link(twilight.outputs[0],add.inputs[1]);link(disk.outputs[0],add.inputs[2]);link(add.outputs[0],bg.inputs[0])
        bpy.data.objects['月光'].rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
def woods(X,Y,Z,radius,layer,dx,ox,oy,oz,mat):
    # 远处林缘的起伏。把不规则的树冠群嵌在对应山坡上，连到谷底。
    # 网格不是摄影照片，左右摇移时有真实视差。两工程用相同的世界坐标和种子。
    rng=np.random.default_rng(17658)
    vx=np.gradient(X,axis=1);vy=np.gradient(Y,axis=0)
    dh=np.hypot(np.gradient(Z,axis=0)/vy,np.gradient(Z,axis=1)/vx)
    near=(radius<306)&(radius>57)&(dx>4.9)&(dh<1.46)
    patch=.62+.16*np.sin(.0124*X+.352*Y)+.21*np.cos(.256*X+.155*Y)+.14*layer
    prob=.482*np.clip(vx*vy,.48,2.5)*np.clip(patch,.114,1.09)
    pos=np.where(near&(rng.random(X.shape)<prob))
    x=X[pos]-ox;y=Y[pos]-oy;z=Z[pos]-oz
    count=len(x)
    amt=np.clip(.76+layer[pos]*.213+rng.random(count)*.8,.54,2.19)
    width1=rng.uniform(.84,1.712,count)*amt
    width2=width1*rng.uniform(.56,1.17,count)
    h=rng.uniform(.631,1.873,count)*amt
    angle=rng.uniform(0,2*pi,count)
    side=7;ph=angle[:,None]+2*pi/side*np.arange(side)[None,:]
    dx1=rng.uniform(-.482,.482,count)*width1;dy1=rng.uniform(-.546,.546,count)*width2
    low=np.stack([x,y,z-h*.78-.17],axis=-1)
    top=np.stack([x+dx1,y+dy1,z+h],axis=-1)
    rings=[]
    for dz,dr,shift in ((.186,1.062,0),(.795,.713,.234)):
        amp=dr*rng.uniform(.673,1.24,(count,side))
        xx=x[:,None]+dx1[:,None]*dz+np.cos(ph+shift)*width1[:,None]*amp
        yy=y[:,None]+dy1[:,None]*dz+np.sin(ph+shift)*width2[:,None]*amp
        zz=z[:,None]+h[:,None]*(dz+rng.uniform(-.206,.193,(count,side)))
        rings.append(np.stack([xx,yy,zz],axis=-1))
    pts=np.concatenate([low[:,None,:],*rings,top[:,None,:]],axis=1).reshape(-1,3)
    face=[]
    for i in range(side):
        a=i+1;b=(i+1)%side+1
        face.extend([(0,b,a),(a,b,b+side),(a,b+side,a+side),(a+side,b+side,2*side+1)])
    f=(np.asarray(face)[None,:,:]+(2*side+2)*np.arange(count)[:,None,None]).reshape(-1,3)
    mesh('群山 · 林缘层次',pts,f,mat,SKY,0,'ridge_forest',smooth=True)
    stamp('远近树冠群',count)
def mountains(k):
    # 近山缘共享同一个世界高度，双工程单独看均有完整远景。联场只保留一套。
    ox,oy,oz=(0,0,0)if k=='hill'else stage_offset()
    n=591
    a=np.linspace(-1.,1.,n)
    a=118*a+645*a**3
    X,Y=np.meshgrid(a-32,a+5)
    radius=np.hypot((X+32)*.954,Y-5)
    rng=np.random.default_rng(43931)
    phi=np.arctan2(Y-5.,X+32)
    def fractal(freq):
        x=X/freq+500;y=Y/freq+500
        v=np.floor(y).astype(int);u=np.floor(x).astype(int)
        x=x-u;y=y-v;x=x*x*(3-2*x);y=y*y*(3-2*y)
        size=max(7,int(1550/freq)+3)
        noise=rng.uniform(-1,1,(size,size)).astype('f')
        return (1-x)*((1-y)*noise[v%size,u%size]+y*noise[(v+1)%size,u%size])+x*((1-y)*noise[v%size,(u+1)%size]+y*noise[(v+1)%size,(u+1)%size])
    layer=fractal(49.)*1.23+fractal(22)*.55+fractal(10)*.248+fractal(4)*.084+fractal(1.73)*.057+fractal(.8)*.028
    mistgate=np.maximum.reduce([
        np.exp(-((X-46)**2/670+(Y+92)**2/888)),
        np.exp(-((X+96)**2/568+(Y+59)**2/520))])
    # 山坳下收，山峰在路径之外
    def smoothq(x):
        x=np.clip(x,0,1)
        return x*x*(3-2*x)
    height=-36+layer*1.72+smoothq((radius-55)/81)*(24+layer*4.74+3*np.sin(phi*5))
    height+=smoothq((radius-127)/168)*(24+layer*5.12+10*np.sin(phi*9))
    height+=smoothq((radius-278)/229)*(23+layer*6.12+24*np.sin(phi*6))
    height-=25*mistgate
    # 只在距任何一个主地表超过 18m 后升起，避免从下方穿入。
    dx=np.minimum(np.hypot(np.maximum(0,np.abs(X)-71),np.maximum(0,np.abs(Y)-61)),np.hypot(np.maximum(0,np.abs(X+69)-46),np.maximum(0,np.abs(Y-7)-55)))
    height=np.minimum(height,-34+smoothq(dx/35)*184)+.166*fractal(.572)
    height[radius>689]-=(radius[radius>689]-689)*.278
    pts=np.stack([X-ox,Y-oy,height-oz],axis=-1).reshape(-1,3)
    q=(np.arange(n*n).reshape(n,n)[:-1,:-1]).ravel()
    faces=np.stack([q,q+1,q+n+1,q+n],axis=-1)
    m,node,plug,bs,mix,mathnode=init('雾岚深林','304028',.993)
    camera=node('CameraData',-987,411)
    coords=node('TexCoord',-998,31)
    noise=node('TexNoise',-666,-84);noise.inputs['Scale'].default_value=.375;noise.inputs['Detail'].default_value=6;noise.inputs['Roughness'].default_value=.699
    plug(coords.outputs['Object'],noise.inputs[0])
    low=linear('0f1a14');hi=linear('465140')
    c=mix(low,hi,noise.outputs[0],(-278,-38))
    detail=node('TexNoise',-703,-584);detail.inputs['Scale'].default_value=5.61;detail.inputs['Detail'].default_value=3.9;detail.inputs['Roughness'].default_value=.715
    plug(coords.outputs['Object'],detail.inputs[0])
    freckle=mix((.19,.242,.22,1),(1.42,1.49,1.418,1),detail.outputs[0],(-349,-645))
    plug(mix(c,freckle,1,(67,-41),'MULTIPLY'),bs.inputs['Base Color'])
    bump=node('Bump',143,-408)
    bump.inputs['Distance'].default_value=.106;bump.inputs['Strength'].default_value=.478
    plug(detail.outputs[0],bump.inputs['Height']);plug(bump.outputs[0],bs.inputs['Normal'])
    geom=node('NewGeometry',-1121,787);z=node('SeparateXYZ',-873,894);plug(geom.outputs[0],z.inputs[0])
    fog=node('MapRange',-579,834);plug(z.outputs[2],fog.inputs[0]);fog.interpolation_type='SMOOTHERSTEP'
    fog.inputs[1].default_value=-17.8-oz;fog.inputs[2].default_value=10.38-oz;fog.inputs[3].default_value=.676;fog.inputs[4].default_value=.016
    veil=node('MapRange',-596,458);plug(camera.outputs['View Distance'],veil.inputs[0])
    veil.inputs[1].default_value=41;veil.inputs[2].default_value=598;veil.inputs[3].default_value=.046;veil.inputs[4].default_value=.751
    scatter=mathnode('ADD',fog.outputs[0],veil.outputs[0],(-267,477),True)
    scatter=mathnode('MULTIPLY',scatter,mix((.74,.74,.74,1),(1.06,1.06,1.06,1),noise.outputs[0],(-297,-307)),(0,401),True)
    plug(mathnode('MULTIPLY',scatter,mix((.833,.833,.833,1),(1.096,1.096,1.096,1),detail.outputs[0],(-47,-876)),(278,452),True),bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value=(.017,.044,.091,1)if k=='hill'else(.687,.852,1.117,1)
    ridge=mesh('群山 · 双区共用',pts,faces,m,SKY,3,'ridge',smooth=True)
    ridge['边界']='只作方位与地平线参照，联看两区保留一组'
    woods(X,Y,height,radius,layer,dx,ox,oy,oz,m)
    # 以主地表/外延组合的实际三角边建陡坎，连到山谷底部。
    field=surface(k)
    use=(field.kind>0).astype('i')
    cuts=Geo()
    for dim in (0,1):
        diff=np.diff(np.pad(use,((1,1),(1,1)),constant_values=0),axis=dim)
        for j,i in zip(*np.where(diff!=0)):
            v=j-int(dim!=0);u=i-int(dim!=1)
            vv=v+int(dim==1);uu=u+int(dim==0)
            if min(u,v)<0 or vv>=field.shape[0]or uu>=field.shape[1]:continue
            p=(field.x0+u*field.step,field.y0+v*field.step,float(field.h[v,u]))
            q=(field.x0+uu*field.step,field.y0+vv*field.step,float(field.h[vv,uu]))
            cuts.add([p,q,(q[0],q[1],-54-oz),(p[0],p[1],-54-oz)],[(0,1,2,3)])
    cuts.item('连接到低谷','崖石',SKY,3,'ridge',smooth=True)
def surround(k):
    skyveil(k);mountains(k)
    stamp('远山和天空')
