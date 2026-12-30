"""米制取样的石粉、岩皮、湿木纹、地衣和铜锈。所有纹理在文件内生成。"""
import bpy

def rgb(s):
    if isinstance(s,(tuple,list)):return (*s[:3],1)
    return tuple((((int(s[i:i+2],16)/255+.055)/1.055)**2.4)for i in [0,2,4])+(1,)

def finish(label,tones,scale=2.4,grain=190,depth=.0018,rough=(.48,.77),axis=(1,1,1),metal=0,coat=0,moss='',damp=False):
    name='海雾 · '+label
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    m.use_nodes=True;m.diffuse_color=rgb(tones[1])
    m['周期_米']=1/scale;m['细纹_米']=1/grain;m['凹凸_米']=depth
    tree=m.node_tree;T=tree.nodes;T.clear()
    def block(typ,x,y,title):
        o=T.new('ShaderNode'+typ)
        o.location=x,y;o.label=title
        return o
    def plug(a,b):tree.links.new(a,b)
    def inp(n,k,v):
        if type(v)in (int,float):n.inputs[k].default_value=v
        else:plug(v,n.inputs[k])
    def noise(loc,q,f,detail,r,warp,caption):
        o=block('TexNoise',*loc,caption)
        plug(q,o.inputs['Vector'])
        o.inputs['Scale'].default_value=f;o.inputs['Detail'].default_value=detail
        o.inputs['Roughness'].default_value=r;o.inputs['Distortion'].default_value=warp
        return o.outputs[0]
    def ramp(loc,v,keys,title):
        o=block('ValToRGB',*loc,title);plug(v,o.inputs[0])
        cols=o.color_ramp.elements;cols[0].position=keys[0][0];cols[0].color=rgb(keys[0][1])
        cols[1].position=keys[-1][0];cols[1].color=rgb(keys[-1][1])
        for t,c in keys[1:-1]:cols.new(t).color=rgb(c)
        return o.outputs[0]
    def overlay(loc,a,b,fac,mode,caption):
        o=block('MixRGB',*loc,caption);o.blend_type=mode;inp(o,0,fac);plug(a,o.inputs[1]);plug(b,o.inputs[2])
        return o.outputs[0]
    point=block('NewGeometry',-1570,450,'实尺坐标 · m').outputs['Position']
    v=block('VectorMath',-1360,450,'经纬纹理比例');v.operation='MULTIPLY';plug(point,v.inputs[0]);v.inputs[1].default_value=axis
    surface=v.outputs[0]
    broad=noise((-1140,780),surface,scale,5.4,.68,.29,'沉积与肌理')
    middle=noise((-1140,380),surface,scale*8.4,4.2,.715,.112,'局部色差')
    grain_v=noise((-1140,-50),point,grain,2.6,.735,.11,'毛孔与岩屑')
    mixed=overlay((-860,785),broad,middle,.37,'MIX','主次纹理')
    col=ramp((-660,830),mixed,[(.285,tones[0]),(.479,tones[1]),(.613,tones[2]),(.735,tones[-1])],'漫反射色阶')
    specks=ramp((-652,443),grain_v,[(.27,'37312B'),(.42,'686461'),(.55,'989996'),(.68,'E8EBDB')],'晶粒与孔隙')
    pigment=overlay((-339,752),col,specks,.53,'OVERLAY','表面粗细分层')
    if moss:
        detail=noise((-1140,-500),point,5.8,6,.76,1.21,'地衣簇')
        fleck=overlay((-837,-470),detail,grain_v,.215,'MIX','零散边缘')
        factor=ramp((-642,-421),fleck,[(.515,'000000'),(.57,'868686'),(.62,'F4F4F4')],'附着强度')
        tint=ramp((-380,-463),middle,[(.31,'171E14'),(.51,moss),(.72,'A6AA70')],'湿润处变色')
        pigment=overlay((-85,771),pigment,tint,factor,'MIX','边角附着')
    ratio=block('MapRange',-188,342,'湿区与干区粗糙度')
    plug(middle if not damp else broad,ratio.inputs[0])
    for key,x in zip((1,2,3,4),(.29,.71,*rough)):ratio.inputs[key].default_value=x
    outer=block('Bump',-404,29,'起伏骨架')
    outer.inputs['Distance'].default_value=depth*3.2;outer.inputs['Strength'].default_value=.45
    plug(middle,outer.inputs['Height'])
    inner=block('Bump',-148,54,'细粒法线')
    inner.inputs['Distance'].default_value=depth;inner.inputs['Strength'].default_value=.52
    plug(grain_v,inner.inputs['Height']);plug(outer.outputs['Normal'],inner.inputs['Normal'])
    mat=block('BsdfPrincipled',160,681,label)
    plug(pigment,mat.inputs['Base Color'])
    plug(ratio.outputs[0],mat.inputs['Roughness']);plug(inner.outputs['Normal'],mat.inputs['Normal'])
    mat.inputs['Metallic'].default_value=metal
    mat.inputs['Coat Weight'].default_value=coat
    mat.inputs['Coat Roughness'].default_value=.27
    out=block('OutputMaterial',507,692,'表面')
    plug(mat.outputs[0],out.inputs['Surface'])
    return m

def put(o,material):
    # An object can share geometry with rockwork in another region.
    if not o.material_slots:
        if o.data.users>1:o.data=o.data.copy()
        o.data.materials.append(material)
    else:
        for slot in o.material_slots:
            slot.link='OBJECT';slot.material=material
    return o

def swamp():
    return dict(
        boulder=finish('灰青风化岩',['151E20','414643','747363','ACA28B'],1.77,128,.0037,(.56,.86),(1,1,1.71),moss='525D31'),
        limestone=finish('碑 · 青灰花岗岩',['161D20','515652','808277','BDCCB9'],5.2,355,.00091,(.44,.748),(1.25,1,1.94),moss='535B30'),
        inlay=finish('字槽 · 深墨与垢痕',['0F1010','15191A','23231B','383A2E'],29,634,.00018,(.51,.75)),
        loam=finish('新土 · 潮湿颗粒',['191712','3E3027','665240','907E64'],4.2,197,.00389,(.369,.701),(1,1,1.52),damp=True),
        hill=finish('旧土与苔草',['1B2116','343326','545B30','76774F'],5.83,186,.00369,(.446,.709),(1,1,1.23),moss='4F5E31',damp=True),
        soil=finish('背阴草场',['141B15','31352A','484F2C','6F743C'],1.14,111,.0041,(.36,.8),(1,1,2),moss='394B2D',damp=True),
        root=finish('潮湿纵裂树皮',['100F0E','322B23','504638','777567'],3.8,157,.0037,(.44,.81),(3.5,3.5,.88),moss='35412D'),
        rough=finish('林下湿叶',['172018','30442C','4A643D','879651'],3.17,132,.00082,(.386,.646),coat=.127),
        moss=finish('阴生苔被',['172318','394A29','62753F','87985E'],6.23,259,.0018,(.48,.814),damp=True),
        pebbles=[finish('湿卵石'+str(i),t,5.6,189,.00123,(.251,.618),(1,1,1.42),coat=.19,damp=True)for i,t in enumerate((
            ['171D1B','434C48','7F817B','9F9B84'],['292920','545248','837969','AEA68C'],
            ['1C2023','3E494E','737F81','9AABA5'],['21201C','5C5D50','97917D','ACAC95']))])
