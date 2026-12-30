"""岛南林岸。按每个机位检查遮挡，木栈、苔石及林下以统一米制重新铺材。"""
import os,sys,math
sys.path.insert(0,os.path.dirname(__file__))
from monsoonwoods import *
from orchardfinish import cast_visible,gap
from littoral import mats
from bpy_extras.object_utils import world_to_camera_view
def span(s,m):
    # 两套工程接壤部位，在 17 图引桥内只留一套望柱及栏板，位置不同的下承基础保留。
    dup=[o for o in objects(s,'maze.neck') if title(o)in('短桥石栏','短桥望柱','桥首覆莲头','莲瓣')and max(v.y for v in world(o))>-64.05]
    assert len(dup)>=24,len(dup)
    field=finish('桥外石缝 · 墨',['171B18','414639','6A7564','AFA485'],4.45,157,.0038,(.34,.636),moss='425024',damp=True)
    remove(dup)
    for o in objects(s,'maze.neck'):
        if o.type=='MESH' and title(o)in ('烟青铺板','入水承墩','桥板下石梁','桥缘','北接桥台','接桥台根'):put(o,field)
    # 桥身落水处加竖向石墩，用桥下连续暗面收水中倒影。
    col=getcol(s,'forest.approach')
    W=Work(col,'forest.approach')
    for y in (-62.88,-60.57,-58.33,-56.11):
        W.box('短桥基础 · 压顶',(-34.585,y,-.459),(2.459,.635,.101),field,.015)
        W.box('短桥基础 · 石脚',(-34.585,y,-1.217),(2.34,.601,1.52),field,.023)
    # 采用两人同一横断面的真实桥面。两边栏石保持净空。
    floor=surface([o for o in objects(s,'forest.approach')if title(o)=='引桥'])
    with cast_visible(s):
        cast=objects(s,'blocking.forest')
        people=[a for a in m['rehearsal']if a['area']=='forest']
        assert len(people)==2
        for person,x,y in zip(people,(-34.982,-34.126),(-58.682,-57.884)):
            nodes=[o for o in cast if o.type=='MESH'and o.active_material and o.active_material.name==person['colour']]
            feet=[o for o in nodes if o.name.startswith(('左足','右足'))]
            assert len(feet)==2
            def slide(off):
                for o in nodes:
                    if o.parent not in nodes:o.location+=off
                person['origin']=list(V(person['origin'])+off)
                for name,q in person['joints'].items():person['joints'][name]=list(V(q)+off)
                bpy.context.view_layer.update()
            slide(V((x,y,.012))-V(person['origin']))
            slide(V((0,0,.000186-min(gap(o,floor)['distance']for o in feet))))
            assert not surface(feet).overlap(floor)
            m['岸边足底'].update({o.name:gap(o,floor)['distance']for o in feet})
    print('合并引桥及足位',len(dup),m['岸边足底'],flush=True)
    return len(dup)
def framing(s,m):
    for n,eye,target,lens in [
       ('forest_front',(-34.57,-64.64,1.616),(-34.585,-54.65,1.06),30.49),
       ('forest_reverse',(-34.59,-51.346,1.63),(-34.53,-59.36,.932),29.54),
       ('spark_side',(-4.459,-65.254,1.365),(.175,-64.926,.766),26.571),
       ('forest_side',(-25.36,-58.2,1.42),(-34.6,-59.83,.727),28.1),
       ('forest_wide',(-39.412,-65.845,3.249),(-34.606,-58.184,.947),22.14),
       ('course_fork',(-34.583,-54.84,1.582),(-34.56,-58.269,1.166),31.786),
       ('willow_side',(1.013,-69.648,1.323),(4.623,-68.626,.606),30.69),
       ('willow_reverse',(9.373,-66.564,1.672),(4.469,-68.596,.511),39.26),
       ('willow_wide',(.593,-73.471,2.641),(6.911,-68.705,.635),23.48),
       ('landing_front',(-34.086,-215.79,1.726),(-33.474,-208.525,.211),30.724),
       ('landing_reverse',(-33.693,-203.986,1.557),(-33.674,-210.034,.125),29.876),
       ('landing_side',(-24.637,-210.723,1.196),(-33.2,-210.158,-.069),36.845)]:
        camera(s,m,n,eye,target,lens)
    camera(s,m,'forest_plan',(-34.584,-59.132,54),(-34.584,-59.132,0),32,21.732)
    camera(s,m,'path_plan',(-33.583,-157.74,54),(-33.583,-157.74,0),32,16.25)
    if m['site'].endswith('robe'):
        for d in ('front','reverse','side','wide','plan'):
            a=s.objects['willow_'+d];b=s.objects['robe_willow_'+d]
            b.location=a.location;b.rotation_euler=a.rotation_euler
            b.data.lens=a.data.lens;b.data.ortho_scale=a.data.ortho_scale
            m['cameras'][b.name]=dict(m['cameras'][a.name],camera=b.name)
    bpy.context.view_layer.update()
    for n in ('forest','spark'):
        actors=[v for v in m['rehearsal']if v['area']==n]
        for d in ('front','reverse','side','wide','plan'):
            cam=s.objects[n+'_'+d]
            for a in actors:
                for key in ('头部','左足','右足'):
                    v=world_to_camera_view(s,cam,V(a['joints'][key]))
                    assert v.z>.02 and .02<v.x<.98 and .026<v.y<.98,(n,d,key,v)
def camp(s,m):
    g=foliage('山口')
    art=mats()
    col=getcol(s,'island.ravine')
    knots=m['山坳实测边线'];ys,ll,rr=zip(*knots)
    def coast(y,east):return np.interp(y,ys,rr if east else ll)
    u=random.uniform;random.seed(203583)
    # 西侧裸岩缝、东侧临谷的灌丛，避开实测折线及两处替身。
    for j in range(520):
        y=u(-177,-119.69)
        east=j%3!=0
        x=coast(y,east)
        if east:
            xx=x+u(.707,3.474)
            if abs(y+161)<.91 and xx<-31.245:continue
            g.bush(xx,y,-.087,u(.26,1.16),u(.2,.581))
            if j%11==0:
                g.woodlot(x+u(3.481,4.79),y,-.154,u(2.35,5.4),False,True)
        else:
            g.bush(x-u(.518,1.045),y,-.096,u(.276,1.365),u(.153,.472))
        if j%2==0:
            center=coast(y,True)+u(.938,3.548);sz=u(.23,.938)
            g.geo.rock(random.choice(art['rock']),(center,y,-.261),(sz*.819,sz,sz*.821),13,8,.286)
    # 从真实陡壁上沿向溪谷扯出细藤。叶子随枝弯曲，留出行走净高。
    wall=surface([o for o in objects(s,'island.ravine')if title(o) in ('峡谷壁与林木','溪石与岩层')])
    for i in range(610):
        y=u(-170.4,-136)
        x=coast(y,False);z=u(.18,4.476)
        hit=wall.ray_cast((x+1.113,y,z),(-1,0,0),2.6)[0]
        if not hit:continue
        if hit.x>x-.074:continue
        start=hit-V((.032,0,.012))
        for k in range(random.randint(5,15)):
            p=start+V((u(-.043,.068),u(-.058,.073),u(-.154,-.033)))
            if p.z<.035 or p.x>coast(p.y,False)-.037:break
            g.geo.rod(g.wood[0],start,p,.0032,.0024,5)
            for v in (-1,1):
                g.leaves.leaf(random.choice(g.tree),p,V((u(.01,.07),v*u(.031,.139),u(-.066,.098))),u(.012,.047),.007)
            start=p
    unpack(g.geo,col,'island.ravine','山口深坡 · 藤木')
    unpack(g.leaves,col,'island.ravine','叶片 · 林梢细枝')
    # 登陆浅滩旁不以规则修剪的齐边灌木代替水边杂草。
    for tag in ('outside.ferns','outside.reeds'):
        for o in objects(s,tag):
            if not o.name.startswith('蕨叶'):continue
            if -210<o.location.y<-186 or (-166<o.location.y<-122):
                o.scale*=u(.364,1.077)
    # 林间弯坡碎石，新增部分全部放在路肩外。
    for j in range(585):
        y=u(-207.45,-191.461)
        side=random.choice((-1,1));a=u(1.336,5.227)
        x=-33.673+side*a
        if a<2.03 and -205.3<y<-203.6:continue
        if j%7==0 and a>2.342:
            r=u(.124,.631);g.geo.rock(random.choice(art['rock']),(x,y,-.163),(r*.867,r*.97,r*.63),12,7,.284)
        for _ in range(8):g.grass(x+u(-.147,.147),y+u(-.117,.107),-.034,4,.091,u(.053,.249))
    c=getcol(s,'island.pebble')
    unpack(g.geo,c,'island.pebble','岸边碎石 · 登埠')
    unpack(g.leaves,c,'island.pebble','草丛 · 露草与碎石')
def patch(s,m):
    g=foliage('桃溪')
    u=random.uniform;random.seed(8054)
    col=getcol(s,'forest.garden')
    # 低枝由实树已生成的干梢生出。分枝拉开到 2.2 米以上，低层只在根侧装饰。
    for i,t in enumerate(m['木干修整']):
        x,y,z=t['root']
        if not(-43<x<-23 and -57<y<-41 or -13<x<18 and -80<y<-47):continue
        base=V((x,y,z));current=V(t['tip'])
        if current.z<2.258:continue
        for j in range(6):
            seed=i*1.19+j*2.4
            start=base.lerp(current,u(max(.753,2.131/current.z),1))
            start.z=max(2.153,start.z)
            size=u(1.194,2.454)
            end=start+V((size*cos(seed),size*sin(seed),u(.297,1.43)))
            mid=start.lerp(end,.627)+V((u(-.258,.179),u(-.193,.211),.143))
            g.geo.rod(g.wood[0],start,mid,.0389,.0221,8);g.geo.rod(g.wood[0],mid,end,.0221,.0114,7)
            for n in range(13):
                angle=u(seed-1.84,seed+1.71)
                dy=u(.362,.849)
                q=start.lerp(mid,n/4)if n<=4 else mid.lerp(end,(n-4)/8)
                b=q+V((dy*cos(angle),dy*sin(angle),u(-.135,.623)))
                b.z=max(2.156,b.z)
                g.geo.rod(g.wood[0],q,b,.0122,.0033,5)
                for j1 in range(17):
                    ang=u(angle-1.512,angle+1.622)
                    p=q.lerp(b,u(.263,1.008))
                    if j1%3==0:
                        g.leaves.leaf(random.choice(g.tree),p,V((cos(ang),sin(ang),u(-1,.673)))*.163,.034,.014)
                    else:
                        t1=u(.033,.071);normal=V((cos(ang),sin(ang),u(-.43,.934))).normalized()
                        r=normal.orthogonal().normalized();w=normal.cross(r);mat=random.choice(g.peach)
                        for n1 in range(5):
                            a=n1*tau/5+seed;d=r*cos(a)+w*sin(a)
                            g.leaves.leaf(mat,p,(d+normal*.41)*t1,t1*.512,.0035)
    unpack(g.geo,col,'forest.garden','桃溪横枝')
    unpack(g.leaves,col,'forest.garden','叶片 · 桃溪疏影')
    # 围水区的草坡有远有近。石缝只生碎叶，主水岸不加直角驳岸。
    earth=surface([o for o in objects(s,'forest.ponds')if title(o)=='池岸地面'])
    drift=finish('林间浅泥 · 褐叶',['322015','694836','997242','C5955B'],7.4,294,.0008,(.48,.73))
    count=0
    for i in range(24144):
        if i<7644:x,y=u(-41.5,-27),u(-56.2,-46.3)
        elif i<15691:x,y=u(-8.63,16),u(-76,-59)
        else:x,y=u(2.38,6.85),u(-71,-66.83)
        p=earth.ray_cast((x,y,.584),(0,0,-1),.648)[0]
        if p is None:continue
        f=noise.fractal(V((x*1.45,y*1.62,1.568)),.634,2.121,5)
        if f<-.103 and random.random()<.763:continue
        if i%4==0:
            angle=u(0,tau);dz=V((0,0,1));d=V((cos(angle),sin(angle),0))*u(.027,.083)
            w=dz.cross(d)*.313;q=p+dz*.0012
            g.leaves.face(drift if i%16==0 else random.choice(g.peach),q-d,q+w,q+dz*.0043,q-w)
            g.leaves.face(drift if i%16==0 else random.choice(g.peach),q+d,q-w,q+dz*.0043,q+w)
        if f>.053 or random.random()<.364:
            if min((x-a)**2+(y-b)**2 for a,b in ((3.54,-67.559),(-.73,-64.959),(1.1,-64.959)))<.19:continue
            g.grass(x,y,p.z+.006,5,.041,u(.023,.112))
        count+=1
    unpack(g.leaves,col,'forest.garden','浅草 · 灰青与落花')
    return count
def install(s,m):
    k=span(s,m)
    framing(s,m);camp(s,m)
    near=patch(s,m)
    distant=farshore(s)
    atmos(s,-.047)
    m['林岸雨后']=dict(短桥栏归并=k,苔草=near,远景树=distant)
    s['岛岸实测']='从栈桥入岛，沿山口抵石堤。洞天引桥使用地图17内侧的唯一栏板，18图的下承仅接至界处。桥头二人前后可错身，池畔衣物归小桩。'
    bpy.context.view_layer.update()
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        install(s,m)
        persist(folder,k,s,m)
