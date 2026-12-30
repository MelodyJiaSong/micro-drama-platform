"""全新进程打开硬盘上的工程，读回对象、打包源、空景纯度、相机、量尺及简化输入。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from walkcheck import *
from collections import defaultdict
def metadata(k,path,stem):
    layout=load(path/(k+'_layout.json'));cues=load(path/(k+'_cues.json'))
    s=bpy.context.scene
    tag={'project':sha(path/(k+'.blend')),'layout':sha(path/(k+'_layout.json')),'blender':bpy.app.version_string,'scene':s.name,'unit':s.unit_settings.system,'scale':s.unit_settings.scale_length,'anchors':{},'cameras':{},'textures':{},'problems':[]}
    problems=tag['problems']
    def test(flag,problem):
        if not flag:problems.append(problem)
    test(len(bpy.data.libraries)==0,'发现外链工程')
    test(tag['unit']=='METRIC'and abs(tag['scale']-1)<.000001,'单位')
    test(s.frame_current==1 and s.camera.name==k+'_front','初始相机或帧')
    for im in bpy.data.images:
        if im.source!='FILE' or not im.users:continue
        test(bool(im.packed_file),im.name)
        if im.packed_file:
            tag['textures'][im.name]={'sha256':hashlib.sha256(im.packed_file.data).hexdigest(),'size':list(im.size),'space':im.colorspace_settings.name,'bytes':im.packed_file.size}
            test(im.has_data and all(im.size),im.name+'无法解码')
    test(sorted(x['sha256']for x in tag['textures'].values())==sorted(x['sha256']for x in load(path/(k+'_included.json'))),'打包纹理与原件不符')
    tag['unpacked']=list(bpy.utils.blend_paths(absolute=True,packed=False,local=True))
    for x in tag['unpacked']:
        if Path(x).suffix.lower()in {'.jpg','.png','.blend','.tif','.hdr','.exr','.ttf','.webp'}:test(False,'外链文件 '+x)
    for camera in [o for o in s.objects if o.type=='CAMERA']:
        tag['cameras'][camera.name]=dict(position=list(camera.location),rotation=list(camera.rotation_quaternion),target=list(camera['落点']),lens=camera.data.lens,sensor=camera.data.sensor_width,ortho=camera.data.ortho_scale if camera.data.type=='ORTHO'else None,clip=[camera.data.clip_start,camera.data.clip_end],exposure=camera['曝光'])
    for card,info in layout.items():
        tag['anchors'][card]={}
        for key,(title,*p) in info['anchors'].items():
            ob=s.objects[title]
            test(ob.type=='MESH'and len(ob.data.polygons)>0 and not ob.hide_render,title+'缺实体')
            lo,hi=bbox(ob)
            delta=boxdistance(p,lo,hi)
            test(delta<.094,[key,title,delta])
            tag['anchors'][card][key]=dict(object=title,at=p,min=lo,max=hi,bboxOffset=delta)
        for key,view in info['views'].items():
            cam=tag['cameras'][view['camera']]
            test(math.dist(cam['position'],view['eye'])<.0005 and math.dist(cam['target'],view['target'])<.0005 and abs(cam['lens']-view['lens'])<.00005 and abs(cam['sensor']-36)<.0001,key+'未对齐')
        for mat in info['materials']:test(mat in bpy.data.materials,mat)
    tag['materialCount']=len(bpy.data.materials)
    test(all(o.get('功能')!='test' and not o.name.startswith('测 · ') and o.type!='ARMATURE' for o in s.objects),'有非环境物件')
    test(not any(o.animation_data for o in s.objects if o.type=='MESH'),'含动态网格')
    test(not any(g.name.startswith("90 · ")for g in bpy.data.collections),'含测试层')
    test(len(s.timeline_markers)==2, '昼夜标记异常')
    tag['lightOnly']=dict(markers={x.name:x.frame for x in s.timeline_markers},meshAnimation=[q.name for q in s.objects if q.type=='MESH'and q.animation_data],rigs=[o.name for o in s.objects if o.type=='ARMATURE'])
    sun=s.objects['月光' if k=='hill'else '晨光']
    before=[sun.data.energy,list(sun.data.color),list(sun.rotation_euler)]
    s.frame_set(cues['alternate'])
    after=[sun.data.energy,list(sun.data.color),list(sun.rotation_euler)]
    test(abs(before[0]-after[0])>1,'昼夜相同')
    tag['lighting']={'first':before,'alternate':after,'frame':cues['alternate']}
    s.frame_set(1);bpy.context.view_layer.update()
    return tag
def worker(k,folder):
    area=HERE/folder;project=area/(k+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(project),load_ui=False,use_scripts=False)
    dump_to=WORK/folder
    dump_to.mkdir(parents=True,exist_ok=True)
    result=metadata(k,area,dump_to)
    outpath=area/(k+'_verified.json')
    dump(outpath,result)
    meshes=defaultdict(list);props={};stats=Counter();amount=Counter()
    canopy={}
    def add(group,material,v,q,diffuse):
        ident=(group,material)
        props[ident]=diffuse
        meshes[ident].append((v,q))
    def tree_code(z):
        if any(s in z for s in (' · 层枝 ·',' · 丛针 ·')):return z.split(' · ')[0]
        return z
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH'or ob.hide_render:continue
        role=ob.get('功能','other')
        st=int(ob.get('层级',0))
        me=ob.data;title=ob.name
        m=me.materials[0]if me.materials else None
        stats[role]+=1
        amount[role]+=len(me.loop_triangles)
        if role=='test'or not m:continue
        group=role
        if role in ('inlay','litter','roots','border_plant','mark'):continue
        if role=='canopy'or (role=='town_distant' and '丛' in title):
            if '树皮'in title:continue
            # 外围乔木保留树冠体积；以同株所有枝叶局部包围信息构造减面云团。
            if role=='canopy':
                p=(*[round(x,3)for x in ob.location],)
                a,b=bbox(ob)
                if p not in canopy:canopy[p]=[list(a),list(b),title]
                else:
                    for j in range(3):
                        canopy[p][0][j]=min(canopy[p][0][j],a[j]);canopy[p][1][j]=max(canopy[p][1][j],b[j])
                continue
        if role=='town_distant' and any(q in title for q in ('远灯','杂木','草缘','稠叶','石阴藓')):continue
        if role=='soft'and not any(z in title for z in ('龙涎草','止血草','跪垫','露草','赭黄帷','稻秸')):continue
        if role=='overhead'and '斑苔'in title:continue
        if role=='overhead'and '阴阳瓦'in title:group='tile'
        if role in ('ground','floor','wall','prop','overhead','trunk','soft','rootstone','ridge','border','set','town_distant'):
            v=np.empty(len(me.vertices)*3,'f');q=np.empty(len(me.loop_triangles)*3,'i')
            me.vertices.foreach_get('co',v);me.loop_triangles.foreach_get('vertices',q)
            if not q.size:continue
            M=np.asarray(ob.matrix_world,'f')
            v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];q=q.reshape(-1,3)
            if role in ('ground','border','town_distant')and m.name=='泥路与高草':
                # 独立道路面材，降级仍保留分岔和台边信息。
                mask=np.zeros(len(v),'f')
                rock=np.zeros_like(mask)
                me.attributes['泥迹'].data.foreach_get('value',mask)
                me.attributes['石崖'].data.foreach_get('value',rock)
                idx=np.where(np.mean(mask[q],axis=1)>.41,1,np.where(np.mean(rock[q],axis=1)>.352,2,0))
                for mv,(name,color)in enumerate([('草土',[.151,.189,.093]),('泥路',[.36,.274,.188]),('岩壁',[.241,.216,.189])]):
                    ids=q[idx==mv]
                    if len(ids):
                        ii,inv=np.unique(ids,return_inverse=True)
                        add(group,name,v[ii],inv.reshape(-1,3),color)
            else:
                add(group,m.name,v,q,list(m.diffuse_color[:3]))
    result.update(objects=dict(stats),triangles=dict(amount),total=int(sum(v for role,v in amount.items()if role!='test')),canopies=len(canopy))
    dump(outpath,result)
    dump(dump_to/(k+'_crowns.json'),list(canopy.values()))
    archive={};info=[]
    for i,((role,name),pairs) in enumerate(meshes.items()):
        verts=[];tris=[];n=0
        for v,f in pairs:
            verts.append(v);tris.append(f+n);n+=len(v)
        archive['v%d'%i]=np.concatenate(verts,0).astype('f')
        archive['t%d'%i]=np.concatenate(tris,0).astype('i')
        info.append([i,role,name,props[(role,name)],n,len(archive['t%d'%i])])
    np.savez(dump_to/(k+'_raw.npz'),**archive)
    dump(dump_to/(k+'_parts.json'),info)
    stamp(k,result['total'],len(info),'验算',result['problems'])
if __name__=='__main__':worker(*sys.argv[sys.argv.index('--')+1:])

