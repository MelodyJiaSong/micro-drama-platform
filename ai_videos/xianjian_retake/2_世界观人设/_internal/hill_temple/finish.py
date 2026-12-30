"""按实物米制展开的四通道材质与磨耗。色值均指 sRGB 输入。"""
from atelier import *
def linear(rgb):
    if isinstance(rgb,str):rgb=tuple(int(rgb[i:i+2],16)/255 for i in (0,2,4))
    return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in rgb)+(1.,)
def init(name,color,rough=.6,metal=0):
    m=bpy.data.materials.new(name)
    MAT[name]=m
    m.diffuse_color=linear(color);m.roughness=rough;m.metallic=metal
    m.use_nodes=True
    nodes=m.node_tree.nodes
    nodes.clear()
    def node(k,x,y,label=''):
        ob=nodes.new('ShaderNode'+k);ob.location=(x,y)
        if label:ob.label=label
        return ob
    def plug(a,t):
        if isinstance(a,bpy.types.NodeSocket):m.node_tree.links.new(a,t)
        else:t.default_value=a
    dst=node('OutputMaterial',760,0)
    bs=node('BsdfPrincipled',440,0,'粗糙界面')
    bs.inputs['Base Color'].default_value=linear(color)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    plug(bs.outputs[0],dst.inputs[0])
    def mix(a,b,fac=.5,loc=(0,250),mode='MIX'):
        mix=node('MixRGB',*loc);mix.blend_type=mode
        plug(a,mix.inputs[1]);plug(b,mix.inputs[2]);plug(fac,mix.inputs[0])
        return mix.outputs[0]
    def mathnode(op,a,b,loc,clamp=False):
        out=node('Math',*loc);out.operation=op;out.use_clamp=clamp
        plug(a,out.inputs[0]);plug(b,out.inputs[1]);return out.outputs[0]
    return m,node,plug,bs,mix,mathnode
def simple(name,low,high=None,noise=8,rough=.62,metal=0,pore=.002,coat=0,sub=0):
    m,node,plug,bs,mix,op=init(name,low,rough,metal)
    if high:
        coords=node('TexCoord',-990,180)
        pat=node('TexNoise',-760,250,'污痕与旧色');pat.inputs['Scale'].default_value=noise
        pat.inputs['Detail'].default_value=6;pat.inputs['Roughness'].default_value=.67
        plug(coords.outputs['Object'],pat.inputs['Vector'])
        ramp=node('ValToRGB',-345,290)
        ramp.color_ramp.elements[0].position=.265;ramp.color_ramp.elements[1].position=.734
        ramp.color_ramp.elements[0].color=linear(low);ramp.color_ramp.elements[1].color=linear(high)
        plug(pat.outputs[0],ramp.inputs[0]);plug(ramp.outputs[0],bs.inputs['Base Color'])
        plug(op('ADD',op('MULTIPLY',pat.outputs[0],.4,(-340,-110)),rough-.2,(40,-110),True),bs.inputs['Roughness'])
        if pore:
            grit=node('TexNoise',-740,-260,'微表面')
            grit.inputs['Scale'].default_value=126;grit.inputs['Detail'].default_value=3;grit.inputs['Roughness'].default_value=.74
            plug(coords.outputs['Object'],grit.inputs['Vector'])
            bump=node('Bump',110,-340)
            bump.inputs['Distance'].default_value=pore
            bump.inputs['Strength'].default_value=.52
            plug(mix(pat.outputs[0],grit.outputs[0],.29,(-330,-390)),bump.inputs['Height'])
            plug(bump.outputs[0],bs.inputs['Normal'])
    if coat:bs.inputs['Coat Weight'].default_value=coat
    if sub:
        # 薄叶透射
        tr=node('BsdfTranslucent',420,-620)
        tr.inputs[0].default_value=linear(high or low)
        shader=node('MixShader',720,-140)
        shader.inputs[0].default_value=sub
        plug(bs.outputs[0],shader.inputs[1]);plug(tr.outputs[0],shader.inputs[2])
        plug(shader.outputs[0],next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    return m
def maps(name,slug,size,tint,viewport,axis='Z',strength=.62,rough=0,over=None,red=None):
    m,node,plug,bs,mix,op=init(name,viewport,.73)
    m['PBR/米']=size;m['PBR/纹理轴']=axis;m['PBR/来源']=slug
    coords=node('TexCoord',-1600,400,'按米展开')
    def layer(asset,scale,y):
        s=node('VectorMath',-1350,y,'每边 %.2f m'%scale)
        s.operation='SCALE';s.inputs['Scale'].default_value=1/scale
        plug(coords.outputs['UV'],s.inputs[0])
        data=[]
        for i,t in enumerate(('diff','rough','nor_gl','disp')):
            im=node('TexImage',-1130,y-i*310,t)
            path=PBR/(asset+'_'+t+'.jpg')
            img=bpy.data.images.load(str(path),check_existing=True)
            if t!='diff':img.colorspace_settings.name='Non-Color'
            im.image=img;im.extension='REPEAT'
            plug(s.outputs[0],im.inputs[0])
            data.append(im.outputs[0])
        return data
    base,roughmap,ng,dep=layer(slug,size,600)
    def modulate(c,g,loc):return mix(c,(*g,1),1,loc,'MULTIPLY')
    base=modulate(base,tint,(-780,600))
    if over:
        for j,(slug2,size2,mod,factor) in enumerate(over):
            b,r,n,d=layer(slug2,size2,-830-j*1350)
            b=modulate(b,mod,(-880,-830-j*1350))
            attr=node('Attribute',-810,-110-j*420);attr.attribute_name=factor
            base,roughmap,ng,dep=[mix(a,z,attr.outputs['Fac'],(-630+j*230,490-i*210)) for i,(a,z) in enumerate(zip((base,roughmap,ng,dep),(b,r,n,d)))]
    grime=node('TexNoise',-560,930,'自然斑驳')
    grime.inputs['Scale'].default_value=.62 if axis=='land' else 2.33
    grime.inputs['Detail'].default_value=5.8
    plug(coords.outputs['Object'],grime.inputs[0])
    dark=mix((.54,.5,.43,1),(1.26,1.3,1.27,1),grime.outputs[0],(-277,804))
    base=mix(base,dark,1,(-102,414),'MULTIPLY')
    if name in ('崖石','旧石','深木','原木','檐椽'):
        bits=node('TexNoise',-920,1366,'石斑与返潮')
        bits.inputs['Scale'].default_value=4.08 if name in ('崖石','旧石') else 7.94
        bits.inputs['Detail'].default_value=8.1;bits.inputs['Roughness'].default_value=.72
        plug(coords.outputs['Object'],bits.inputs[0])
        a=op('ADD',bits.outputs[0],grime.outputs[0],(-650,1413))
        factor=op('MULTIPLY',op('SUBTRACT',a,1.19 if name in ('崖石','旧石')else 1.307,(-430,1312)),5.8,(-199,1304),True)
        moss=mix(linear('1f2a15'),linear('64793b'),bits.outputs[0],(-211,1069))
        base=mix(base,moss,factor,(97,671))
    if red:
        noise=node('TexNoise',-567,1268,'褪漆')
        noise.inputs['Scale'].default_value=7
        plug(coords.outputs['Object'],noise.inputs[0])
        flake=op('MULTIPLY',op('SUBTRACT',noise.outputs[0],.30,(-320,1330)),2.77,(-117,1230),True)
        base=mix(base,linear(red),flake,(113,600))
    plug(base,bs.inputs['Base Color'])
    plug(op('ADD',roughmap,rough,(6,125),True),bs.inputs['Roughness'])
    nm=node('NormalMap',-70,-240,'OpenGL 切线法线')
    nm.inputs[0].default_value=strength;plug(ng,nm.inputs['Color'])
    bump=node('Bump',180,-330,'起伏')
    bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=.013*size
    plug(dep,bump.inputs['Height']);plug(nm.outputs[0],bump.inputs['Normal']);plug(bump.outputs[0],bs.inputs['Normal'])
    return m
def unwrap(m,axis):
    # 各面按主法线投影，UV 数值为米；墙地与梁材分向，木纹不跟随包围盒拉伸。
    if not len(m.polygons):return
    xyz=np.empty(3*len(m.vertices),'f')
    vid=np.empty(len(m.loops),'i')
    ns=np.empty(3*len(m.polygons),'f');cnt=np.empty(len(m.polygons),'i')
    m.vertices.foreach_get('co',xyz);m.loops.foreach_get('vertex_index',vid)
    m.polygons.foreach_get('normal',ns);m.polygons.foreach_get('loop_total',cnt)
    ns=ns.reshape(-1,3);xyz=xyz.reshape(-1,3)[vid]
    norm=np.repeat(ns,cnt,axis=0)
    d=np.abs(norm).argmax(1);i=(d+1)%3;j=(d+2)%3
    if axis in ['X','Y','Z']:
        la='XYZ'.index(axis)
        swap=(i==la);i,j=np.where(swap,j,i),np.where(swap,i,j)
        sign=np.where(swap,-1,1)
    else:sign=1
    r=np.arange(len(vid))
    uv=np.column_stack((xyz[r,i]*sign*np.where(norm[r,d]<0,-1,1),xyz[r,j])).astype('f')
    layer=m.uv_layers.new(name='米制木石')
    layer.data.foreach_set('uv',uv.ravel())
def prep():
    for m in bpy.data.meshes:
        if not m.users or not m.materials or m.uv_layers or not m.materials[0]:continue
        if 'PBR/米' in m.materials[0]:unwrap(m,m.materials[0]['PBR/纹理轴'])
def palette(site):
    maps('崖石','rock_face_03',2.9,(.64,.77,.84),'615D51','rock',1.,-.08)
    maps('青苔石','aerial_grass_rock',1.9,(.48,.66,.47),'61603C','rock',.85,-.035)
    maps('碎砾','forest_ground_04',1.55,(.68,.70,.72),'6a5a4b','rock',1.,-.04)
    maps('树皮','tree_bark_03',2.2,(.24,.24,.18),'504937','Z',1.,0)
    maps('泥路与高草','brown_mud_leaves_01',3.72,(.487,.857,.423),'5d5a35','land',.93,-.061,[
        ('forest_ground_04',2.756,(.941,.826,.694),'泥迹'),('rock_face_03',3.9,(.565,.703,.776),'石崖')])
    maps('原木','rough_wood',2.38,(.77,.615,.507),'765d48','Z',.78,-.038)
    maps('深木','rough_wood',1.973,(.495,.379,.31),'503e30','Z',.77,-.018)
    maps('横木','rough_wood',2.63,(.55,.435,.355),'5f4b3c','X',.62,-.036)
    for name,c,c2 in [('乌青叶','132415','425937'),('青冈叶','20381c','5d782f'),('黄绿叶','344520','93a44f'),('蕨叶','18331e','668d3e'),('新禾','3b512a','91a34d'),('莎草','263a1b','53672b'),('枯叶','463522','b08053'),('松针','17291a','3d572c'),('草穗','846434','cbb77c')]:
        simple(name,c,c2,13,.52,0,.00022,0,.22)
    for name,c,c2 in [('蕊黄','916224','edbf57'),('白瓣','baa89c','ffe8e4'),('粉瓣','b55c7a','f9add0'),('药紫','754798','dbafd9'),('朱叶','7e2634','e6644a'),('苔','30431e','879244'),('老根','241b17','584127'),('泥石','4d4942','847862'),('片岩','333233','6f706b'),('尘金','866533','b69650'),('新枝','3b3521','6b7142')]:
        simple(name,c,c2,18,.71,0,.0014)
    simple('铁','281d18','695748',20,.43,.72)
    simple('陶白','91836b','e8e4cf',5,.28,.03,.0006,.15)
    m=simple('潭水','172829','2a3734',3,.166,.04,.00012,.32)
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['IOR'].default_value=1.333;bs.inputs['Transmission Weight'].default_value=.39
    if site=='hill':return
    maps('顺木','rough_wood',2.71,(.62,.48,.37),'614a36','Y',.84,-.055)
    maps('褪朱木','rough_wood',2.02,(.83,.37,.28),'723930','Z',.75,-.028,red='6b2820')
    maps('黄褐木','rough_wood',2.84,(.93,.719,.49),'775843','Z',.84,-.06)
    maps('檐椽','rough_wood',2.89,(.453,.32,.24),'524132','Y',.72,0)
    maps('旧石','rock_face_03',2.08,(1.13,1.3,1.41),'888577','rock',.48,.03)
    for name,a,b in [('砖一','682f26','a4654d'),('砖二','59221d','96503d'),('砖三','642b22','a25843'),('砖四','692c22','b46f55'),('泥灰','67574a','a0917b'),('细灰','93887b','d6cabc'),('草梗','6f4824','bd8d54'),('稻黄','65442c','c6a36d'),('旧纸','582623','944941'),('碎布','694518','b47f35'),('穗红','673629','b75e4c'),('垫绒','612c26','9f5444'),('蛛丝','857c6a','b9b49c'),('灰褐瓦','322f28','676252'),('赤褐瓦','3f3024','795944'),('灰瓦','302f2c','5c5d58'),('釉黑','271e1a','5f4533'),('褐陶','462b21','895337'),('红陶','682f21','a0573a'),('碗','664a35','b4a088'),('黑漆','1c1613','372a20')]:
        gloss=name in ('釉黑','碗','褐陶','黑漆')
        if name.startswith('砖'):
            a,b={'砖一':('442b24','865b4a'),'砖二':('3d2420','79504a'),'砖三':('4e3028','855240'),'砖四':('40281e','896651')}[name]
        simple(name,a,b,5 if name.startswith('砖')else 6.9,.35 if gloss else (.77 if name in ('红陶','碎布','垫绒')else .667),0,.00075 if gloss else .0031,.11 if gloss else 0)
    simple('铜锈','20271f','5d7867',9,.57,.65,.004)
    simple('青铜','282e25','726646',18,.40,.78,.0019)
    simple('金边','806237','b6a069',19,.46,.63,.001)
