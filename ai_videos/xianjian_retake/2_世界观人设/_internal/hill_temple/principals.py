"""组装米制母工程。无人环境。联景使用独立开关，不含外部纹理依赖。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from siteprobe import *
from walkcheck import bbox,boxdistance,sha
from lumina import exposure
def set_photometry(k):
    for o in bpy.data.objects:
        if o.type=='CAMERA':
            if '曝光'not in o:o['曝光']=.885 if k=='hill'else exposure(o.name)
            o['机位归属']=k
def markeralt(k,s):
    # 另一个时段仅改光，不为天色另建项目。
    start=s.frame_end+36
    s.frame_end=start+23
    hill=k=='hill'
    s.timeline_markers.new('转至清晨'if hill else'夜访古庙',frame=start)
    def switch(owner,field,value):
        owner.keyframe_insert(data_path=field,frame=start-1)
        setattr(owner,field,value)
        owner.keyframe_insert(data_path=field,frame=start)
    for ob in list(s.objects):
        if ob.type!='LIGHT':continue
        name=ob.name;data=ob.data
        if name in ['月光','晨光']:
            switch(data,'energy',4.24 if hill else 1.26)
            switch(data,'color',(1,.758,.508) if hill else(.601,.764,1.))
            switch(ob,'rotation_euler',(-V((26,-24,17)if hill else(-52,-6,17))).to_track_quat('-Z','Y').to_euler())
        elif data.type=='SUN':switch(data,'energy',.086)
        else:switch(data,'energy',data.energy*(.4 if hill else .367))
    tree=s.world.node_tree
    bg=next(n for n in tree.nodes if n.type=='BACKGROUND')
    switch(bg.inputs[1],'default_value',.854 if hill else .24)
    change=next(n for n in tree.nodes if n.type=='VALTORGB' and len(n.color_ramp.elements)==5)
    values=[(.281,.489,.814),(.878,1.092,1.427),(1.634,1.843,2.124),(.519,.595,.64),(.173,.203,.241)]if hill else [(.066,.143,.312),(.191,.332,.585),(.383,.498,.645),(.151,.174,.201),(.04,.046,.051)]
    for f,v in zip(change.color_ramp.elements,values):
        try:switch(f,'color',(*v,1.))
        except TypeError:
            stamp('背景节点颜色不可动画',f)
    if hill:
        for n in tree.nodes:
            if n.type=='MAP_RANGE'and n.inputs[2].default_value>.99 and n.inputs[1].default_value>.99:switch(n.inputs['To Max'],'default_value',0.)
        # 灯位不随时辰变化。只切换自发光与材质透光率，物体、网格本身无曲线。
        distant=next(n for n in MAT['镇西远灯'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        switch(distant.inputs['Emission Strength'],'default_value',0.)
        switch(distant.inputs['Alpha'],'default_value',0.)
    bs=next(n for n in MAT['雾岚深林'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    switch(bs.inputs['Emission Color'],'default_value',(.687,.852,1.117,1)if hill else(.017,.044,.091,1))
    s.frame_set(1)
    return start
def instruction(k,s,layout,alternate):
    label='三更山道'if k=='hill'else'晓色山神庙'
    s['实测存档版本']='PAL98 柔情版，连续复走依据见场地复核卷'
    s['场区']=k;s['世界偏移·以坡为零']=(0.,0.,0.)if k=='hill'else tuple(float(w)for w in stage_offset())
    s['方位']='米。+X 向东，对应游戏右下。+Y 向北，对应游戏右上。'
    s['摄影']=f'第 1 帧为 {label}，第 {alternate} 帧切另一时段。切机位时按相机属性的曝光值设置 AgX。'
    for card,info in layout.items():
        for name,(identity,*p)in info['anchors'].items():
            ob=bpy.data.objects.get(identity)
            if ob is None:raise ValueError((card,name,identity))
            ob['定位·'+name]=p
    note=bpy.data.texts.new('从此阅读 · '+label)
    lines=['十里坡与山神庙    /    实测场景',s['方位'],s['摄影'],
        '机位目录分为五视图和实查空景，体量与照明在所有机位间共用。',
        '数字键盘 0 切换相机，Shift 加反引号可步行查看。比例 1 Blender 单位等于 1 米。',
        '室内俯视依靠正交相机的近裁切面移除屋顶，梁瓦仍保留在工程。',
        '02 为相邻区接景，联看关闭两边 02，05 中只保留一套远山。06 为镇西远处接景，接入镇区时关闭。',
        '将庙工程相对坡工程移动 '+str([round(x,5)for x in stage_offset()])+'，保持朝向和单位不变。',
        '工程用于勘景。原生写实定装由资料库提供。','',
        '实景机位']
    for card,info in layout.items():
        lines.append(TITLES[card]+'    '+'    '.join(v['camera'] for v in info['views'].values()))
    lines+=['','实查空景']
    lines.extend(sorted(ob.name for ob in s.objects if ob.type=='CAMERA' and '空间' not in ob))
    lines+=['','材质含 Poly Haven CC0 贴图与植物。Powered by Poly Haven。',
            'https://polyhaven.com/license    项目内附下载清单及校验摘要。']
    note.write('\n'.join(lines))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.clip_start=.03;space.clip_end=2000
                space.overlay.show_overlays=False
                space.shading.type='SOLID'
                space.shading.color_type='MATERIAL';space.shading.show_cavity=True
                space.shading.cavity_type='WORLD'
                space.shading.show_specular_highlight=False
                if space.region_3d:
                    space.region_3d.view_distance=13.8
                    space.region_3d.view_location=V((44,-22,3)if k=='hill'else (0,3,1.7))
                    space.region_3d.view_rotation=s.camera.rotation_quaternion
                    space.region_3d.view_perspective='CAMERA'
                    space.region_3d.view_camera_zoom=6.
            if area.type=='TEXT_EDITOR':area.spaces.active.text=note
    s.render.filepath='//_build/'+k+'_'
    s.render.use_file_extension=True
def refine_anchors(site):
    bpy.context.view_layer.update()
    report={}
    for card in TITLES:
        if SITES[card]!=site:continue
        facts=report[card]={}
        for name,(identity,*p)in list(ANCH[card].items()):
            o=bpy.data.objects[identity]
            candidates=[o]+[v for v in o.users_collection[0].objects if v.type=='MESH'and v.name.split(' · ')[0]==identity.split(' · ')[0]and v!=o]
            best=min([(boxdistance(p,*bbox(x)),x.name)for x in candidates])
            gap=boxdistance(p,*bbox(o))
            dest=identity
            if gap>.034 and gap>best[0]+.03:dest=best[1]
            ANCH[card][name]=[dest,*p]
            facts[name]=dict(object=dest,anchor=p,gap_m=round(boxdistance(p,*bbox(bpy.data.objects[dest])),5))
    return report
def makefile(k,out):
    assert not (out/(k+".blend")).exists(), "现有母版只读"
    out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from falloff import erode, balance
    erode(k)
    palette(k);world(k);cameras(k);base_land(k)
    if k=='temple':build_frame();roof();build_altar();build_relics()
    story_props(k);trees(k)
    from understory import cover
    from valley import surround
    cover(k);surround(k)
    from patina import enrich
    enrich(k)
    if k=='temple':
        from courtyard_detail import add
        add()
    set_photometry(k);prep()
    balance(k)
    stamp('几何已建')
    anchor_report=refine_anchors(k)
    used=sorted({ob.data.materials[0].name for ob in bpy.data.objects if ob.type=='MESH'and ob.data.materials and ob.data.materials[0]})
    layout={key:{'anchors':ANCH[key],'materials':used,'views':VIEWS[key]}for key in TITLES if SITES[key]==k}
    dump(out/(k+'_layout.json'),layout)
    dump(out/(k+'_anchors.json'),anchor_report)
    s=bpy.context.scene
    s.frame_start=1;s.frame_end=13
    s.timeline_markers.new("三更山径" if k=="hill"else "破晓",frame=1)
    alt=markeralt(k,s)
    dump(out/(k+'_cues.json'),dict(alternate=alt,default=1,unit='m',stage=k,scale=1,off=stage_offset()if k=='temple'else (0,0,0)))
    instruction(k,s,layout,alt)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.file.pack_all()
    external=[];data=[]
    for img in bpy.data.images:
        if img.source!='FILE' or not img.users:continue
        if not img.packed_file:external.append(img.filepath)
        else:
            data.append(dict(file=Path(img.filepath).name,bytes=img.packed_file.size,sha256=hashlib.sha256(img.packed_file.data).hexdigest()))
            img.filepath_raw='//textures/'+Path(img.filepath).name
    # 字形已经变成独立网格。无引用的字体与贴图在保存时正常剔除。
    assert not external and not bpy.data.libraries,external
    dump(out/(k+'_included.json'),data)
    s.frame_set(1);bpy.context.view_layer.update()
    stamp('存盘',len(data),'图像',len(bpy.data.objects),'物件')
    filepath=out/(k+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(filepath),compress=True,relative_remap=False)
    stamp('成品',sha(filepath))
if __name__=='__main__':
    k,edition=sys.argv[sys.argv.index('--')+1:]
    makefile(k,HERE/edition)

