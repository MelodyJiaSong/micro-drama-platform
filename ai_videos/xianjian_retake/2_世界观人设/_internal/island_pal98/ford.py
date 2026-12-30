"""区分实走过水、单向抵达和普通叶。加演 206 存档起点与短桩的遮挡关系。"""
import os,sys,random,math,collections
sys.path.insert(0,os.path.dirname(__file__))
from monsoonwoods import *
from raftfit import plan
from niche import cam
from grid18 import atlas
from bpy_extras.object_utils import world_to_camera_view
def links(s,m,k):
    src=collections.defaultdict(list);dest=collections.defaultdict(list)
    for a,b in m['maze']['jumps']:
        src[tuple(a)].append(b);dest[tuple(b)].append(a)
    if k=='maze_open':assert len(src)==len(dest)==0
    else:assert len(src)==29 and len(dest)==25
    upland={(62,29),(111,46)}
    d=plan(s)
    assert not set(src)-set(d)-upland
    normal=sorted((o for o in d.values()if title(o)=='浮行叶'),key=lambda t:t.name)
    green=[o.active_material for o in normal[:12]]
    toned=finish('到岸铜绿',['321F14','5B5135','877F46','B0A35E'],6.391,284,.0004,(.263,.537),coat=.237)
    where=getcol(s,'maze.green')
    records=[];changed=[]
    for q,o in sorted(d.items()):
        active=q in src;arrival=q in dest
        tag='可发渡' if active else '只到不发'if arrival else'普通步叶'
        o['水阵用途']=tag
        old=title(o)
        if active:
            assert old=='接驳赭叶',(q,o.name)
            assert {tuple(x)for x in o['渡点']}=={tuple(x)for x in src[q]}
        elif old=='接驳赭叶':
            # 外观采样与走到岸的事件号是两类证据。无对应出渡记录便不作起点。
            changed.append((q,o.name))
            if '渡点'in o:del o['渡点']
            o.name='浮行叶';o['part']='maze.green'
            if o.name not in where.objects:where.objects.link(o)
            for c in list(o.users_collection):
                if c!=where:c.objects.unlink(o)
            put(o,toned if arrival else green[(13*q[0]+q[1])%len(green)])
        if arrival:o['实走来向']=' '.join('%s,%s'%tuple(a)for a in dest[q])
        records.append(dict(cell=list(q),role=tag,name=o.name,outgoing=src.get(q,[]),incoming=dest.get(q,[])))
    for a in m['maze']['locations']:
        q=tuple(a[:2])
        if q in d:a[2]='ferry'if q in src else'green'
    for q,_,_ in m.get('莲台叶路',[]):assert tuple(q)in d
    m['莲台叶路']=[[q,d[tuple(q)].name,xyz]for q,_,xyz in m.get('莲台叶路',[])]
    count=dict(collections.Counter(v['role']for v in records))
    if k!='maze_open':assert count=={'普通步叶':321,'只到不发':5,'可发渡':27},count
    report=dict(cells=records,count=count,embankment=[list(a)for a in sorted(src)if a not in d],
        changes=changed,reason='金褐叶有实走的出渡记录，橄榄褐叶仅记录入渡，绿叶供停步。跳转为实走边，未宣称任何未测边不可用。以水阵用途属性核对。')
    if k!='maze_open':
        near=[[100,2],[100,1],[101,1],[101,2],[100,2]]
        truth=atlas();p=truth['grid'];n=truth['graph']['lotus206']
        assert all(tuple(a)in n for a in near)
        assert not p[99,-1][2]and p[101,1][2]and p[99,-1][1]==6
        assert all(q in src for q in [(98,1),(101,0),(100,2)])
        assert all(q not in src for q in [(99,1),(83,0),(101,1)])
        pile=next(o for o in objects(s,'maze.pillar')if tuple(o.get('cell',()))==(99,-1))
        report['206']=dict(standing=near,post=[99,-1],postId=pile.name,
            green=[101,1],code=[p[99,-1],p[101,1]],greenId=d[101,1].name,
            slip=[[98,1],[101,0],[100,2]],statement='206档起点三向金褐叶。站在 101,1 时短桩并不占据脚下，99,-1 的桩在等角方向与人物重叠。地图原点按同一格网复原，透视镜头为拍摄设计。')
        m['206核对点']=report['206']
    m['水阵接驳表']=report
    s['叶路说明']=report['reason']+('升桩后只拍石道，原有转场全部停用。'if k=='maze_open'else'两处平台自身是转场端点。206档起点请看 arrays_start206、arrays_upper206 两方向。')
    print('水路',k,count,len(records),flush=True)
def sights(s,m,k):
    if k=='maze_open':return
    d=plan(s);p=d[101,1].matrix_world.translation
    pivot=p+V((-.59,.61,0))
    # 实机的等距斜投影并不等同写实透视。正交镜头按 u-v 与 u+v 放置。
    a=cam(s,m,'arrays_start206',pivot+V((.65,-.61,.311))*18,pivot,34,like='arrays_ferry')
    a.data.type='ORTHO'
    camera(s,m,a.name,tuple(a.location),tuple(pivot),34,6.32)
    b=cam(s,m,'arrays_upper206',(pivot.x,pivot.y,32),pivot,31,like='arrays_ferry')
    b.data.type='ORTHO'
    camera(s,m,b.name,tuple(b.location),tuple(pivot),31,6.17)
    bpy.context.view_layer.update()
def examine_ford(s,m,k):
    d=plan(s);q=m['水阵接驳表']
    assert len(d)==len(q['cells'])
    for line in q['cells']:
        o=d[tuple(line['cell'])]
        assert o.name==line['name']and o.get('水阵用途')==line['role']
        assert bool(line['outgoing'])==(title(o)=='接驳赭叶')
        assert {tuple(a)for a in o.get('渡点',[])}=={tuple(a)for a in line['outgoing']}
    if k=='maze_open':return dict(turns=0,pads=q['count'])
    pp=q['206'];c=s.objects['arrays_start206'];p=s.objects[pp['postId']]
    cap=[w for w in world(p)]
    z=max(v.z for v in cap)
    centre=sum(cap,V())/len(cap);centre.z=z
    a=world_to_camera_view(s,c,centre)
    b=world_to_camera_view(s,c,d[101,1].matrix_world.translation)
    assert c.data.type=='ORTHO'and s.objects['arrays_upper206'].data.type=='ORTHO'
    assert 0<a.y<1 and 0<a.x<1 and 0<b.y<1 and 0<b.x<1 and abs(a.x-b.x)<.021,(a,b)
    return dict(turns=len(m['maze']['jumps']),pads=q['count'],pileProjected=list(a),footholdProjected=list(b),reading=pp)
def wetrock(s):
    for mt in list(bpy.data.materials):
        if not mt.use_nodes:continue
        label=mt.name.split(' · ',1)[-1]
        if label.startswith(('湿桩','桩顶磨面','守台龛石')):
            scan(mt,'mossy_rock',.611 if label.startswith('湿桩')else .429,.43,.643,.0037,(.923,.971,.843))
        if label.startswith('八角台露骨料'):
            scan(mt,'coast_sand_rocks_02',.531,.254,.581,.0062,(.827,.821,.726))
        if label.startswith('渡叶'):
            for n in mt.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED':
                    n.inputs['Coat Weight'].default_value=.24
                    n.inputs['Coat Roughness'].default_value=.167
    for ob in s.objects:
        if ob.type!='MESH' or ob.get('part')!='maze.low':continue
        if title(ob)=='水蚀白顶':ob['水位']='未升'
def upgrade_ford(s,m,k):
    random.seed(29377)
    links(s,m,k);sights(s,m,k);print('验证',examine_ford(s,m,k),flush=True)
    wetrock(s)
    m['岸上远树']=farshore(s)
    atmos(s,.384)
    bpy.context.view_layer.update()
    s['阵台说明']='南堤通往唯一阵眼。三态的伏桩与升桩沿同轴。雕像先消失，踏板后触发，未凭空增加四格印台。'
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        upgrade_ford(s,m,k)
        persist(folder,k,s,m)
