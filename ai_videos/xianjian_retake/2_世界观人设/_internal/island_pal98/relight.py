"""水月宫。消除近像硬光、保留油纱窗内的明暗，补清泉挂件。"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from lakepin import *
from lantern import camera,verify,update
from lichens import shade
from stonefinish import put,finish
from monsoonwoods import scan
from bpy_extras.object_utils import world_to_camera_view as project
def reflect(s,k):
    wet=k=='shuiyue_after';night=k=='shuiyue_wedding'
    for q in s.objects:
        if q.type!='LIGHT':continue
        n=q.name
        if n.startswith(('东侧折光','西侧折光')):q.data.energy*=.649
        if n.startswith('殿内回光'):
            a=n.split(' · ')[-1]
            factor={'殿上折光':.179,'西梁底':.153,'东梁底':.162,'东墙面光':.749,'高窗下透':.594,'沿墙光':.597,'木匣回光':.769}.get(a,.628)
            q.data.energy*=factor
            if a=='殿上折光':
                q.location=(-5.328,15.303,1.019);q.rotation_euler=(V((-9.296,15.399,6.167))-q.location).to_track_quat('-Z','Y').to_euler()
        if n.startswith(('西窗 ·','丹房 ·','照瓶柔光','层板顶光','丹房侧光')):q.data.energy*=.746
        if n.startswith(('侧室 ·','榻头 ·','侧室回光','侧室窗光','案上烛光','花几借光','帷中反光')):q.data.energy*=.83 if night else .478
        if n.startswith(('微焰反光','低处烛影'))and 22.3<q.location.y<26.23:q.data.energy*=.676
    # 每个房间的调整都用独立副本，不影响其他空间的石料和亮度。
    table={}
    factors={'palace.floor':(.718,.654,.62),'palace.roof':(.768,.705,.649),'palace.walls':(.859,.81,.763),'pill.floor':(.348,.307,.279),
       'pill.walls':(.773,.754,.721),'vow.walls':(.539,.536,.522),'vow.floor':(.326,.329,.317),
       'palace.statue1':(.567,.469,.387),'palace.statue-1':(.567,.469,.387),'palace.central':(.784,.724,.623)}
    for o in s.objects:
        part=o.get('part','')
        if o.type!='MESH' or part not in factors:continue
        if part=='palace.roof' and not o.name.startswith(('承梁','枋底','檐下石板')):continue
        if o.active_material is None:continue
        for slot in o.material_slots:
            mt=slot.material
            if not mt or not mt.node_tree:continue
            key=(part,mt)
            if key not in table:
                new=mt.copy();new.name='室内 · '+part+' · '+mt.name.split(' · ')[-1]
                shade(new,factors[part])
                if part in ('pill.floor','palace.floor','vow.floor')and '砂岩'in mt.name:
                    scan(new,'coast_sand_rocks_02',.347,.641,.69,.00178,(.717,.703,.706))
                    for nd in new.node_tree.nodes:
                        if nd.type=='BSDF_PRINCIPLED':
                            nd.inputs['Coat Weight'].default_value=.21 if part=='palace.floor'and wet else .074
                            nd.inputs['Coat Roughness'].default_value=.14 if wet else .231
                table[key]=new
            slot.link='OBJECT';slot.material=table[key]
    for part in ('vow.windows','pill.windows','palace.windows'):
        windows=named(s,part,'油纱')
        if not windows:continue
        material=windows[0].active_material.copy();material.name='透窗 · '+part
        t=material.node_tree;nodes=t.nodes;links=t.links
        out=next(x for x in nodes if x.type=='OUTPUT_MATERIAL');src=out.inputs[0].links[0].from_socket
        mt=nodes.new('ShaderNodeEmission');mt.location=(318,-109)
        mt.inputs[0].default_value=(.741,.848,1.,1)if wet or night else (.947,.905,.826,1)
        mt.inputs[1].default_value=.128 if night else 1.282 if wet else 1.96
        add=nodes.new('ShaderNodeAddShader');add.location=(681,103);out.location=(927,277)
        links.new(src,add.inputs[0]);links.new(mt.outputs[0],add.inputs[1]);links.new(add.outputs[0],out.inputs[0])
        for w in windows:put(w,material)
    # 细麻经线、竹篾横条，起伏分别制作。保留原机位可见的实体席条和两只瓶。
    pile=finish('侧室 · 朱绒起花',['36080B','561115','731317','801A18'],4.361,289,.000581,(.686,.813),(1.16,1.235,.881))
    t=pile.node_tree;bs=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
    bs.inputs['Sheen Weight'].default_value=.118;bs.inputs['Sheen Tint'].default_value=(.487,.081,.041,1)
    reed=[finish('席面竹篾'+str(i),p,17.425,352,.00034,(.497,.712),(8.14,.213,1.03),coat=.096) for i,p in enumerate([
        ['603620','895534','B58151','E5BA83'],['552916','6F3F14','987342','C69763'],['462615','774322','AD7946','D5A370']])]
    for o in named(s,'vow.rug','席前红毯'):put(o,pile)
    for i,o in enumerate(named(s,'vow.mat','竹篾')+named(s,'vow.mat','竹簟')):put(o,reed[(i*i+i%7)%3])
    print('室内受光',len(table),flush=True)
def align(s,m,k):
    for prefix in ('vow','wedding_vow'):
        c=s.objects.get(prefix+'_front')
        if c:
            c.data.clip_start=2.381
            camera(s,m,c.name,(-.406,20.41,1.334),(-.133,25.027,1.223),20.211)
    camera(s,m,'pill_reverse',(-6.434,31.428,1.675),(-3.884,27.732,1.756),16.74)
    camera(s,m,'pillclose_plan',(-5.038,31.328,15.),(-5.038,31.328,.0),35,3.336)
    for name in ('palace_reverse','after_palace_reverse'):
        o=s.objects.get(name)
        if o:
            o.data.clip_start=.722
            camera(s,m,name,(-9.544,15.4,2.445),(.43,15.4,-.662),13.276)
    s['红烛反打']='从西侧龛缘反打，近裁切为 0.722 米。供案六支朱烛、跪垫和三足炉在同一方向核对。'
    camera(s,m,'palaceincense_front',(-2.391,15.175,1.041),(-4.173,15.199,.279),36.98)
    camera(s,m,'palaceincense_reverse',(-6.072,15.21,1.044),(-4.188,15.177,.318),36.113)
    camera(s,m,'course_claw',(-3.093,15.135,.214),(-3.844,15.199,.141),46.5)
    camera(s,m,'palacereverse_side',(-7.861,18.164,1.32),(-7.822,13.32,1.234),19.683)
    update()
    m['殿内方位验收']=verify(s,m,k)
    for key in ['wedding_vow_front' if k=='shuiyue_wedding'else'vow_front']:
        lens=s.objects.get(key)
        if not lens:continue
        props=[ob for ob in objects(s,'vow.night')if ob.name.startswith(('角烛架','白玉药瓶'))]
        seen={p.name:list(project(s,lens,centre(p)))for p in props}
        print('角灯与花器',seen,flush=True)
        assert len(seen)==3 and all(.042<x<.958 and .012<y<.988 and z>lens.data.clip_start for x,y,z in seen.values())
    s['侧室正机位']='向北拍摄，近裁切 2.381 米，花器两只、榻、角灯和右侧入池洞口同框。'
def calibrate(s,m,k):
    if not m.get('泉室接触'):fit(s,m,k)
    reflect(s,k)
    align(s,m,k)
    update()
if __name__=='__main__':
    v,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(v,k)
        calibrate(s,m,k)
        persist(folder,k,s,m)
