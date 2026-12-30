"""水月宫。按殿门至佛龛正反面的实际方位安装兽足，量测朱烛、殿角和前景。"""
import os,sys,math
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,persist,D
from mathutils import Vector as V,Matrix
from bpy_extras.object_utils import world_to_camera_view as project
from niche import bounds,objects,camera,centre
from monsoon import area
from stonefinish import put,finish
from stoneweir import forecourt,day
import bpy,coleus,trusswork
def update():
    bpy.context.view_layer.update()
FEET='兽足 兽首 耳 兽额 颌 眉桥 螭鼻 口裂 眼窝 兽目 鼻孔 唇珠 卷眉 短须 颊鬃 前额火纹 趾垫 铜爪'.split()
def above(s,key,stem):
    return [o for o in objects(s,key)if o.name.split('.')[0]==stem]
def bronze(s,m,k):
    p=m['炉形'];c=V(p['center'])
    assert p['feet']==[180,-60,60]
    tr=Matrix.Translation(c)@Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation(-c)
    legs=[o for o in objects(s,'palace.pot') if o.name.split('.')[0] in FEET]
    assert len(legs)==123,len(legs)
    for o in legs:
        assert not o.parent
        o.matrix_world=tr@o.matrix_world
    update()
    p.update(feet=[0,120,-120],extents=bounds(objects(s,'palace.pot')),summary='东面单足朝殿心，西面双足朝供案。双耳沿南北向，香灰无烟。')
    camera(s,m,'course_claw',(-3.154,15.114,.213),(-3.874,15.188,.141),53)
    camera(s,m,'course_bronze',(-2.777,14.927,.606),(-4.164,15.193,.343),37.265)
    camera(s,m,'palaceincense_front',(-2.262,15.169,.663),(-4.157,15.19,.293),36.11)
    camera(s,m,'palaceincense_reverse',(-6.063,15.204,.978),(-4.161,15.198,.325),34.32)
    camera(s,m,'palaceincense_side',(-4.286,13.355,.644),(-4.465,15.124,.281),32.063)
    camera(s,m,'palaceincense_wide',(-1.841,12.066,1.044),(-5.741,15.743,.463),27.931)
    o=s.objects.get('palaceincense_plan')
    if o:
        o.data.type='ORTHO'
        o.data.clip_start=10.49
        camera(s,m,o.name,(-4.844,15.271,14),(-4.844,15.271,0),35,4.21)
def velvet(s):
    # 朱绒用两个频带表现捻毛起伏，金色织线保留微小亮边。
    pile=finish('殿毯 · 绛红织底',['42090C','570D10','661114','831618'],4.28,312,.00062,(.697,.869),(1.1,1.27,.83))
    pads=finish('跪垫 · 茜红织面',['57110F','721818','8B1E20','A42525'],4.183,287,.00079,(.625,.841),(1.317,1.418,.912))
    twist=finish('毯上金丝',['8F5019','B27826','D79C44','F2CB73'],23,372,.00044,(.289,.521),(1.107,1.38,1.356),metal=.58,coat=.06)
    for f in (pile,pads):
        bs=next(q for q in f.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
        bs.inputs['Sheen Weight'].default_value=.093
        bs.inputs['Sheen Roughness'].default_value=.43
        bs.inputs['Sheen Tint'].default_value=(.485,.076,.046,1)
    for o in objects(s,'palace.rug'):
        put(o,pile if o.name.startswith('绒毯')else twist)
    for o in objects(s,'palace.kneel'):
        if not o.name.startswith('手缝滚边'):put(o,pads)
def sculptlight(s,k):
    col=s.objects['敞口炉身'].users_collection[0]
    night=k=='shuiyue_wedding';rain=k=='shuiyue_after'
    tint=(.648,.803,1)if rain else(.969,.883,.747)
    def bounce(label,eye,focus,size,power,name=None,loc=False):
        light='殿内回光 · '+label
        area(s,col,light,eye,focus,size,power*(.15 if night else (.795 if loc else .598)if rain else 1.),name or tint)
        ob=s.objects[light]
        if loc:
            ob.data.diffuse_factor=.615
            ob.data.specular_factor=1.36
    # 低位白卡和西侧龛前回光勾出正、背面耳领和足饰。避免把整个石地同时抬亮。
    bounce('铜耳纵光',(-3.146,14.457,.828),(-4.163,15.128,.362),(.379,1.356),18.2,loc=True)
    bounce('兽额亮边',(-3.367,15.72,.413),(-4.081,15.176,.16),(.753,.431),8.33,(.91,.941,1),True)
    bounce('龛前反光',(-5.244,15.456,.801),(-4.177,15.198,.393),(.698,1.276),26.6,loc=True)
    bounce('北侧铜胎',(-4.923,14.287,.556),(-4.198,15.263,.184),(.447,.664),9.83,(.972,.867,.758),True)
    bounce('高窗下透',(-4.022,9.419,6.426),(-3.451,19.216,4.918),(7.26,1.1),716)
    bounce('沿墙光',(4.4,20.846,6.089),(6.814,9.987,3.32),(7.15,1.159),814)
    bounce('东墙面光',(3.501,16.081,6.33),(11.255,14.597,3.522),(5.11,2.645),725)
    bounce('殿上折光',(-7.989,15.4,2.905),(-7.973,15.4,6.272),(6.826,4.339),638)
    bounce('西梁底',(-4.21,15.519,4.339),(-4.16,15.519,7.51),(6.6,8.86),608)
    bounce('东梁底',(4.07,15.387,4.31),(4.07,15.45,7.17),(7.84,9.14),723)
    bounce('木匣回光',(-5.406,19.264,2.41),(-9.186,20.448,1.094),(2.52,2.006),68.81)
    for o in s.objects:
        if o.type!='LIGHT' or o.data.type!='AREA':continue
        if o.name in ('龛前柔光','龛前右侧反光'):o.data.energy*=.689
        if o.name in ('大殿东部天光','侧缝顶光'):o.data.energy*=.75
    seen=set()
    for o in objects(s,'palace.windows'):
        if not o.name.startswith('油纱'):continue
        mt=o.active_material
        if mt in seen or not mt or not mt.use_nodes:continue
        seen.add(mt)
        bs=next((q for q in mt.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None)
        if bs:
            bs.inputs['Emission Color'].default_value=(*tint,1)
            bs.inputs['Emission Strength'].default_value=.032 if night else .587 if rain else .954
        for n in mt.node_tree.nodes:
            if n.type=='EMISSION' and not n.inputs[1].is_linked:n.inputs[1].default_value=.021 if night else .662 if rain else .938
def optics(s,m,k):
    for label in ('palace','after_palace'):
        # 镜头紧贴龛沿。铜炉安在前端中轴处，近处红烛从案板上露出。
        camera(s,m,label+'_front',(2.563,15.468,1.918),(-8.777,15.286,2.318),21.871)
        camera(s,m,label+'_side',(-2.767,10.266,1.826),(-7.803,15.941,1.764),18.038)
        camera(s,m,label+'_wide',(10.351,15.369,2.144),(-8.537,15.237,2.31),19.389)
        rev=s.objects.get(label+'_reverse')
        if rev:
            # 从佛龛前沿向东，近裁切留出供案和炉。距离与裁切写入相机，复验按同一数值重拍。
            rev.data.clip_start=1.097
            camera(s,m,label+'_reverse',(-10.057,15.403,1.797),(10.114,15.324,3.335),16.173)
    camera(s,m,'palacereverse_wide',(2.981,20.772,1.668),(-7.539,12.514,1.895),17.84)
    camera(s,m,'palacereverse_front',(.629,20.252,1.778),(-8.482,13.78,1.847),17.533)
    camera(s,m,'palacereverse_side',(-8.146,18.657,1.424),(-8.016,14.175,1.241),19.591)
    camera(s,m,'palacereverse_reverse',(-8.196,16.415,1.591),(-2.687,16.985,1.377),18.106)
    # 反打西架，两人均在取瓶者背后的偏轴镜头中。
    camera(s,m,'pill_reverse',(-6.434,31.428,1.625),(-3.884,27.732,1.183),17.42)
    o=s.objects.get('pillclose_plan')
    if o:
        o.data.type='ORTHO'
        camera(s,m,'pillclose_plan',(-5.038,31.184,15.),(-5.038,31.184,.01),35,3.604)
    update()
def verify(s,m,k):
    c=V(m['炉形']['center'])
    cert={}
    legs=[centre(o)for o in above(s,'palace.pot','兽足')]
    ears=[centre(o)for o in above(s,'palace.pot','炉耳')]
    assert len(legs)==3 and len(ears)==2 and max(abs(p.x-c.x)for p in ears)<.022
    orient=sorted([round(math.degrees(math.atan2(v.y-c.y,v.x-c.x)),3)for v in legs])
    assert max(abs(a-b)for a,b in zip(orient,[-120,0,120]))<1.7,orient
    sticks=sorted(above(s,'palace.table','朱烛'),key=lambda ob:centre(ob).y)
    hearts=sorted(above(s,'palace.table','火心'),key=lambda ob:centre(ob).y)
    lit=[min(range(1,len(sticks)+1),key=lambda j:abs(centre(x).y-centre(sticks[j-1]).y)) for x in hearts]
    assert len(sticks)==6 and lit==([2,5]if k=='shuiyue_after'else list(range(1,7))),(len(sticks),lit)
    cert['兽足方向']=orient;cert['朱烛']=len(sticks);cert['点亮']=lit
    site={'门心':(0.,9.,1.51),'木匣':tuple(centre(above(s,'palace.relic','木匣')[0])),'中央冠顶':(-10.42,15.317,4.776),'南侍冠顶':(-10.,12.913,4.538),'北侍冠顶':(-10.,17.779,4.538),'炉口':(-4.202,15.199,.583),'供案':(-8.474,15.276,.983)}
    for key in ('palacereverse_wide','palace_reverse','after_palace_reverse'):
        o=s.objects.get(key)
        if not o:continue
        locs=site if key=='palacereverse_wide'else {'红烛'+str(i+1):centre(x) for i,x in enumerate(sticks)}
        screen={n:[round(float(a),4)for a in project(s,o,V(v))]for n,v in locs.items()}
        print(key,screen,flush=True)
        assert all(.015<x<.985 and .009<y<.984 and d>o.data.clip_start for x,y,d in screen.values()),screen
        cert[key]=screen
    return cert
def upgrade(s,m,k):
    if not m.get('宫门山茶'):coleus.revise(s,m,k)
    if not m.get('木作接合'):trusswork.revise(s,m,k)
    m['双护像基座旁']=forecourt(s)
    day(s,True)
    bronze(s,m,k)
    velvet(s)
    sculptlight(s,k)
    optics(s,m,k)
    m['殿内方位验收']=verify(s,m,k)
    s['殿内香炉']='三足兽首，东面一足朝殿心，西面两足朝案，双耳沿南北向。'
    s['红烛反打']='反打机位近裁切为 1.097 米，从神龛前沿拍向殿心，供案与六支烛在近景。'
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        upgrade(s,m,k)
        persist(folder,k,s,m)
