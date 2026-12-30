"""本组专用草本和枝梢外形。Powered by Poly Haven，CC0 原件与完整下载来源见 _build/botanical。"""
from atelier import *
from finish import init
BT=PBR.parent/'botanical'
POOL={}
def map_material(asset,title,vp,tint,sub=.19):
    if title in MAT:return MAT[title]
    names={'tree_small_02':'leaves','pine_tree_01':'twig'}
    prefix=names.get(asset)
    m,node,plug,bs,mix,op=init(title,vp,.667)
    m['原站']='https://polyhaven.com/a/'+asset;m['许可']='CC0'
    def channel(ch,n):
        im=node('TexImage',-1265,380-n*316,ch)
        if prefix:path=BT/asset/(prefix+'_'+ch+'.jpg')
        elif ch=='alpha':path=BT/asset/'alpha.jpg'
        else:path=BT/asset/'textures'/(asset+'_'+ch+'_1k.jpg')
        im.image=bpy.data.images.load(str(path),check_existing=True)
        if ch!='diff':im.image.colorspace_settings.name='Non-Color'
        return im.outputs[0]
    rgb=channel('diff',0);arm=channel('arm',1);nor=channel('nor_gl',2)
    split=node('SeparateColor',-873,17)
    plug(arm,split.inputs[0])
    color=mix(rgb,(*tint,1),1,(-676,311),'MULTIPLY')
    color=mix(color,split.outputs[0],.418,(-404,197),'MULTIPLY')
    plug(color,bs.inputs['Base Color'])
    plug(split.outputs[1],bs.inputs['Roughness'])
    ng=node('NormalMap',-483,-188);ng.inputs[0].default_value=.612
    plug(nor,ng.inputs['Color']);plug(ng.outputs[0],bs.inputs['Normal'])
    if sub:
        leaf=node('BsdfTranslucent',20,428)
        plug(color,leaf.inputs['Color'])
        blend=node('MixShader',692,486);blend.inputs[0].default_value=sub
        plug(bs.outputs[0],blend.inputs[1]);plug(leaf.outputs[0],blend.inputs[2])
        alpha=channel('alpha',3)
        thresh=op('GREATER_THAN',alpha,.442,(-447,-515))
        trans=node('BsdfTransparent',346,739)
        cut=node('MixShader',893,467)
        plug(thresh,cut.inputs[0]);plug(trans.outputs[0],cut.inputs[1]);plug(blend.outputs[0],cut.inputs[2])
        output=next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL');output.location=(1104,500)
        plug(cut.outputs[0],output.inputs[0])
    return m
def unwrap_fans(m,uv):
    vid=np.empty(len(m.loops),'i')
    m.loops.foreach_get('vertex_index',vid)
    layer=m.uv_layers.new(name='枝叶')
    layer.data.foreach_set('uv',np.asarray(uv,'f')[vid].ravel())
def needle(p,d,roll,geo,r):
    # 弧形小枝分四段，沿叶轴卷起。不是相机跟随平面。
    q=V(p);a=V(d)
    la=a.length
    x=a.orthogonal().normalized()
    x=Quaternion(a.normalized(),roll)@x;z=a.normalized().cross(x)
    if not hasattr(geo,'foliage'):geo.foliage=[]
    idx=len(geo.v)
    for t,l,m in [(0,.104,.169),(.272,.047,.221),(.668,.021,.222),(.821,.026,.211),(1,.038,.168)]:
        mid=q+a*t+z*(la*.083*sin(pi*t))
        for u in (l,m):
            point=mid+x*((u-.132)*la/.409)+z*(la*.041*cos(t*pi*1.46)*(u-.132)*9)
            geo.v.append(tuple(point))
            geo.foliage.append((u,.553+t*.425))
    geo.join(idx,2,5,False,False)
def leaves_cluster(p,d,roll,geo,r):
    if not hasattr(geo,'foliage'):geo.foliage=[]
    # 取同一组自然叶的完整轮廓，不让纹理图集边缘露出。
    a=V(d);q=V(p);la=a.length
    x=a.orthogonal().normalized()
    x=Quaternion(a.normalized(),roll)@x;z=a.normalized().cross(x)
    idx=len(geo.v)
    for t,span in [(0,.151),(.153,.512),(.574,.565),(.902,.378),(1,.066)]:
        mid=q+a*t+z*(la*.122*sin(pi*t))
        for sn in (-1,1):
            geo.v.append(tuple(mid+x*(la*span*sn*.748)+z*(la*.036*cos(t*2.6)*sn)))
            geo.foliage.append((.701+t*.133-.018*span*sn,.462+t*.041+.076*span*sn))
    geo.join(idx,2,5,False,False)
def fetch_geo(asset,title,vp,tint,sub=.177):
    if asset in POOL:return POOL[asset]
    folder=BT/asset
    doc=load(folder/(asset+'.gltf'))
    mat=map_material(asset,title,vp,tint,sub)
    chunks=[(folder/b['uri']).read_bytes()for b in doc['buffers']]
    def get(n):
        a=doc['accessors'][n];r=doc['bufferViews'][a['bufferView']]
        size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        data={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        width=np.dtype(data).itemsize
        return np.ndarray((a['count'],size),data,buffer=chunks[r['buffer']],offset=r.get('byteOffset',0)+a.get('byteOffset',0),strides=(r.get('byteStride',width*size),width)).copy()
    parts=[]
    for node in doc['nodes']:
        if 'mesh' not in node:continue
        q=doc['meshes'][node['mesh']]['primitives'][0]
        xyz=get(q['attributes']['POSITION']);uv=get(q['attributes']['TEXCOORD_0'])
        faces=get(q['indices']).reshape(-1,3).astype(int)
        if 'scale' in node:xyz*=np.array(node['scale'])
        if 'rotation' in node:
            x,y,z,w=node['rotation']
            xyz=xyz@np.array(Quaternion((w,x,y,z)).to_matrix()).T
        xyz=xyz[:,[0,2,1]];xyz[:,1]*=-1
        uv[:,1]=1-uv[:,1]
        ymax=float(xyz[:,2].max())
        m=bpy.data.meshes.new(node['name'])
        m.from_pydata(xyz.tolist(),[],faces.tolist());m.update()
        m.materials.append(mat)
        m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=bool))
        unwrap_fans(m,uv)
        parts.append((m,ymax))
    POOL[asset]=parts
    stamp(asset,'个数',len(parts),'最大高度',round(max(x[1]for x in parts),3))
    return parts
def place(mesh,title,collection,x,y,z,rot,size,role='soft',lod=1,lean=(.0,.0)):
    ob=link(title,mesh,collection,(x,y,z),lod,role)
    ob.rotation_euler=(lean[0],lean[1],rot);ob.scale=(size,size,size)
    return ob
def meadow(data):
    f,arr,X,Y,path,dist,reg,pro,var,grade=data
    r=random.Random(191221)
    key=f.key
    col1='04 · 草木与山石/林下植被'
    col2='04 · 草木与山石/崖际灌木'
    grass=fetch_geo('grass_bermuda_01','狗牙根','668143',(.804,.962,.794))
    weed=fetch_geo('weed_plant_02','车前草','426332',(.941,.979,.709))
    shrub=fetch_geo('shrub_02','细叶灌木','506134',(.79,.86,.714))
    spade=fetch_geo('shrub_03','心形叶丛','487535',(.748,.852,.662))
    moss=fetch_geo('moss_01','苔藓株','6c7b32',(.772,.843,.656))
    moss_mask=(grade>.25)&(grade<2.06)&(dist>.29)&(dist<3.13)
    # 使用同种不同植株，保留形态差异
    sizes=[]
    for species,family,title,pct,keep,step,bias in [
      (shrub,col2,'山坳灌木',.027,((dist>1.06)&(dist<5.63)&(grade<1.324)),(.5,1.22),-.123),
      (shrub,col2,'低矮阔叶',.01,reg&(dist>.09)&(pro>.19)&(path<.16),(.28,.758),-.055),
      (spade,col1,'林间灌草',.019,reg&(var>.67)&(pro>.382)&(path<.19),(.41,1.11),-.011),
      (weed,col1,'林缘杂草',.026,reg&(pro>.53)&(var>.65)&(path<.282),(.581,1.44),-.012),
      (grass,col1,'密生草甸',.173,reg&(pro>.496)&(var>.53)&(path<.226),(.824,1.75),-.012),
      (moss,col2,'岩苔',.097,moss_mask&(pro>.313),(.81,1.8),-.017)]:
        inds=np.flatnonzero(keep&(arr.random(len(pro))<pct))
        sizes.append(len(inds))
        for j in inds:
            x,y=float(X[j]),float(Y[j])
            if key=='temple'and (abs(x)<6.68 and -1.52<y<12.465 or (x+13.947)**2+(y-5.426)**2<.588):continue
            if key=='hill' and (x<-55 and 18.418<y<26.32):continue
            m,h=r.choice(species)
            s=r.uniform(*step)
            if title=='山坳灌木'and h<.94:s*=1.68
            place(m,title,family,x,y,f.sample(x,y)+bias,r.random()*tau,s,lean=(r.uniform(-.152,.132),r.uniform(-.123,.122)))
    stamp('点植',sizes)
    if key=='hill':
        # 主树有依实测坡面生长的板根；不开第二个断桩。
        for q in range(48):
            # 岩丘口和路缘，高低错落
            u=r.uniform(133,147);v=r.uniform(46,54.1);x,y=xy(key,u,v)
            if f.sample(x,y,'d')<.08:continue
            m,h=r.choice(shrub)
            place(m,'岔后灌木',col2,x,y,f.sample(x,y)-.078,r.random()*tau,r.uniform(.54,1.4))
    from thicket import belts
    belts(f,shrub,spade,grass,weed,moss)
