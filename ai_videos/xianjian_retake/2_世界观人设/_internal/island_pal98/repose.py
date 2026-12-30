"""榻前、卧姿与药房用实体网格校正。重开时仅实测，不回写坐标。长度均为米。"""
from niche import *
from retinue import actual
from supports import cast_visible
from collections import Counter
def update():
    bpy.context.view_layer.update()
def measured(obs,other,axis=2):
    v,tree,_=actual(obs)
    other,owners=other
    tests=[]
    direction=V((0,0,-1) if axis==2 else (0,1,0))
    for p in v:
        hit,_,n,d=other.ray_cast(p-direction*.5,direction,1.12)
        if hit is not None:tests.append((d-.5,owners[n],list(p),list(hit)))
    if not tests:return dict(tests=0,overlap=len(tree.overlap(other)))
    a,b,p,h=min(tests)
    return dict(tests=len(tests),gap=a,other=b,point=p,nearest=h,overlap=len(tree.overlap(other)))
def collisions(obs,other):
    _,l,n=actual(obs);r,labels=other
    return dict(Counter(n[i]+' / '+labels[j] for i,j in l.overlap(r)))
def lift_until_clear(obs,ground,step=.00035):
    # 反查交界处的三角形。包边和衾面褶皱可能穿过两个取样点之间。
    obs=list(obs)
    for j in range(80):
        if not collisions(obs,ground):return j*step
        for o in obs:o.location.z+=step
        update()
    raise ValueError('局部承托高差超限')
def nearest(o,target):
    tree=target[0]
    ag=actual([o])
    distances=[tree.find_nearest(p)[3]for p in ag[0]]
    return min(distances)
def stretch(o,offset):
    # 保留杆件口径，沿原骨段插值平移端点，原点与上端铰链同步。
    a=o.matrix_world.copy()
    if o.data.users>1:o.data=o.data.copy()
    bucket=[v.co.z for v in o.data.vertices]
    lo,hi=min(bucket),max(bucket)
    delta=a.inverted_safe().to_3x3()@offset
    for v in o.data.vertices:v.co+=delta*((v.co.z-lo)/(hi-lo))
    o.data.update()
def sync(actor,group):
    for name in actor['joints']:
        if name in group:actor['joints'][name]=list(group[name].matrix_world.translation)
def actor(s,number):
    b={o.name.split('.')[0]:o for o in s.objects if o.get('part','').startswith('blocking.')and o.name.endswith('.%03d'%number)and o.type=='MESH'}
    assert '胯部' in b,(number,list(b))
    return b
def obstacle(s,parts,stems=None):
    return actual([o for o in s.objects if o.get('part','')in parts and o.type=='MESH'and (not stems or o.name.startswith(stems))])[1:]
def margin(obs,ground,adj=True):
    before=measured(obs,ground)
    assert before['tests'],[o.name for o in obs]
    d=.00024-before['gap'] if adj else 0.
    if adj:
        assert abs(d)<.14,(obs[0].name,d)
        for o in obs:o.location.z+=d
        update()
    return before,d
def observables(s,m,key,group,results):
    for cg in [key+'_'+r for r in ('front','side','wide','reverse')]:
        c=s.objects.get(cg)
        if not c:continue
        from bpy_extras.object_utils import world_to_camera_view
        eye=c.matrix_world.translation;actors={}
        for idx,g in group.items():
            h=g['眉心'].matrix_world.translation;v=h-eye;q=v.normalized()
            screen=world_to_camera_view(s,c,h);a=screen.z
            offset=c.data.clip_start/max(q.dot(c.matrix_world.to_quaternion()@V((0,0,-1))),.001)
            blockers=[]
            for no,other in group.items():
                if idx==no:continue
                _,tree,n=actual(other.values())
                hit,_,face,reach=tree.ray_cast(eye+q*offset,q,max(0,v.length-offset-.01))
                if hit is not None:blockers.append(n[face])
            actors[str(idx)]=dict(proj=list(screen),inside=bool(0<=screen.x<=1 and 0<=screen.y<=1 and screen.z>=c.data.clip_start),others=blockers)
        results[cg]=actors
def resolve(s,m,adjust=True):
    out=dict(seated={},lying={},feet={},medicine={},framing={},issues=[])
    with cast_visible(s):
        if adjust:
            for cg in ['vow_side','wedding_vow_side']:
                camera(s,m,cg,(1.611,23.63,1.316),(-1.016,24.90,.968),21.1)
            camera(s,m,'pill_reverse',(-6.434,31.428,1.625),(-3.884,27.732,1.183),17.42)
            update()
        def role(area,name):
            return next(a for a in m['rehearsal']if a['area']==area and a['action']==name)
        A={i:actor(s,i)for i in (10,11,14,15,16)}
        seated,standing,lying=[A[j]for j in (14,15,16)]
        bed=obstacle(s,['vow.mat','vow.silks'],('竹','横绳','盖石','皮枕','枕边','青石榻','薄红锦衾','锦边线'))
        screen=obstacle(s,['vow.mat','vow.silks','vow.night','vow.walls'])
        floor=obstacle(s,['vow.floor','vow.rug'],('整铺砂岩','石地衬层','席前红毯','窄金线'))
        phfloor=obstacle(s,['pill.floor'],('整铺砂岩','石地衬层'))
        if adjust:
            move=V((.46,.004,0))
            pivot=standing['胯部'].matrix_world.translation
            mat=Matrix.Translation(pivot+move)@Matrix.Rotation(radians(18),4,'Z')@Matrix.Translation(-pivot)
            for o in standing.values():o.matrix_world=mat@o.matrix_world
            role('vow','站')['degrees']=18
            update()
        seat=measured([seated['胯部']],bed)
        d=.00057-seat['gap'] if adjust else 0.
        if adjust:
            assert abs(d)<.09
            for n,o in seated.items():
                if n.endswith(('足','小腿')):continue
                o.location.z+=d
            for side in ['左','右']:
                o=seated[side+'小腿']
                stretch(o,V((0,0,-d)));o.location.z+=d
            update()
            delta=lift_until_clear([seated['胯部']],bed)
            if delta:
                for n,o in seated.items():
                    if n=='胯部'or n.endswith('足'):continue
                    if n.endswith('小腿'):stretch(o,V((0,0,-delta)))
                    o.location.z+=delta
                update()
        for number,name in [(14,'坐'),(15,'站'),(10,'取瓶'),(11,'捧盒')]:
            for side in ('左','右'):
                foot=A[number][side+'足']
                pl=floor if number>11 else phfloor
                b,e=margin([foot],pl,adjust)
                if adjust:stretch(A[number][side+'小腿'],V((0,0,e)))
                out['feet'][foot.name]=dict(before=b,after=measured([foot],pl))
                if abs(out['feet'][foot.name]['after']['gap'])>.001 or out['feet'][foot.name]['after']['overlap']:out['issues'].append(foot.name+'支承')
            if adjust:
                update();sync(role('pill'if number<14 else'vow',name),A[number])
        out['seated']=dict(before=seat,after=measured([seated['胯部']],bed),hits=collisions(list(seated.values())+list(standing.values()),screen))
        out['seated']['nearest']=nearest(seated['胯部'],bed)
        if out['seated']['nearest']>.002 or out['seated']['hits']:out['issues'].append('坐姿承托或周边')
        pillow=measured([lying['头部']],bed)
        rest=measured([lying['胯部'],lying['腰']],bed)
        foot=measured([lying['右足']],bed)
        if adjust:
            a=lying['头部'].location.x;b=lying['胯部'].location.x;u=lying['右足'].location.x
            def shift(x):
                left=max(0,min(1,(b-x)/(b-a)))
                right=max(0,min(1,(x-b)/(u-b)))
                return .00115-pillow['gap']*left-rest['gap']*(1-left-right)-foot['gap']*right
            # 枕面与衾面分高。保持颈肩、髋膝踝相接。
            for n,o in lying.items():
                x=o.location.x
                d=shift(x)
                if n.endswith(('大腿','小腿','上臂','前臂')) or n in ('颈项','腰'):
                    endpoint=o.matrix_world@V((0,0,max(v.co.z for v in o.data.vertices)))
                    stretch(o,V((0,0,shift(endpoint.x)-d)))
                o.location.z+=d
            update()
            # 颈项抬到后枕上方与枕骨接合，肩点不动。按颈柱轴分布校准。
            neck=lying['颈项']
            for i in range(25):
                if not collisions([neck],bed):break
                stretch(neck,V((0,0,.005)))
                update()
            delta=lift_until_clear([lying['腰']],bed)
            lying['上身'].location.z+=delta
            settle=.00035-measured([lying['胯部']],bed)['gap']
            lying['胯部'].location.z+=settle
            update()
            settle+=lift_until_clear([lying['胯部']],bed,.00018)
            for n in ('左大腿','右大腿'):
                stretch(lying[n],V((0,0,-settle)))
                lying[n].location.z+=settle
            update()
            sync(role('recline','卧'),lying)
        out['lying']=dict(before=pillow,after=measured([lying['头部']],bed),base=measured([lying['胯部'],lying['腰']],bed),foot=measured([lying['右足']],bed),hits=collisions(lying.values(),screen))
        out['lying']['nearest']=[nearest(lying[n],bed)for n in ('头部','胯部','腰','右足')]
        head,hip,spine,toe=out['lying']['nearest']
        if out['lying']['hits'] or max(head,min(hip,spine),toe)>.003:out['issues'].append('卧姿承托或周边')
        rack=obstacle(s,['pill.pharmacy'])
        hand=A[10]['右掌'];arm=A[10]['右前臂'];vial=s.objects['白玉药瓶.012']
        bottle=actual([vial])[1:]
        old=measured([hand],bottle,1)
        if adjust:
            e=old['gap']-.00037
            assert -.085<e<=0,e
            hand.location.y+=e;stretch(arm,V((0,e,0)))
            update();sync(role('pill','取瓶'),A[10])
        new=measured([hand],bottle,1)
        out['medicine']=dict(object=vial.name,before=old,after=new,hits=collisions(A[10].values(),rack))
        if out['medicine']['hits']or abs(new['gap'])>.001:out['issues'].append('取瓶')
        for key in ['vow','wedding_vow']:observables(s,m,key,{14:seated,15:standing},out['framing'])
        for key in ['pill','cut_pill']:observables(s,m,key,{10:A[10],11:A[11]},out['framing'])
        if adjust:m['静态对位']=out
        print('榻与瓶',out['issues'],[(k,d.get('hits'),round(d['after']['gap'],5),d.get('nearest'))for k,d in out.items()if 'after'in d],[(n,i)for n,p in out['framing'].items() for i,q in p.items() if q['others'] or not q['inside']],flush=True)
    return out
