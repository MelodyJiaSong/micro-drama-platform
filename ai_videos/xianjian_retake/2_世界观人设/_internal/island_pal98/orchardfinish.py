"""桃林、短桥及九池树桩。取桃树已有根与天然分枝，插入精细花枝和林下层。"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from gorge import *
from distant import repair
from niche import cam
from bankside import cloth
from supports import surface,cast_visible,gap
from math import sin,cos,pi,tau,sqrt
from collections import Counter
def sprigs(s):
    old=objects(s,'forest.bud')
    clusters=[o for o in old if title(o)=='山桃盛放']
    assert len(clusters)>2000
    r=random.Random(334341);u=r.uniform
    tones=[make_foliage('花信'+str(j),t)for j,t in enumerate([
        ['A7484B','D89588','EBC5B6','F4DECD'],['AC4858','D47A83','EF9F99','FFCFBC'],['94383F','D4726E','F6B0AB','FCD6CC'],
        ['B44450','DE947D','EBB4A5','FAD9C8'],['232518','38542C','6C813F','ABAA60'],['1E2719','3A4429','5E7236','88973B']])]
    wood=finish('桃枝 · 芽鞘',['240E0B','321F11','5E3927','8A6351'],3.62,248,.00093,(.53,.74))
    center=finish('桃红花药',['7B262D','9E3943','E29749','FDE97B'],27.1,362,.00021,(.451,.632))
    tones += [wood,center]
    def twig(j,strong):
        points=[];faces=[];ids=[]
        def polygon(k,*v):
            h=len(points);points.extend(v);faces.append(tuple(range(h,h+len(v))));ids.append(k)
        def stick(a,b,ra,rb):
            d=(b-a).normalized();x=d.orthogonal().normalized();y=x.cross(d)
            v=[x*cos(i*tau/6)+y*sin(i*tau/6)for i in range(7)]
            for f,g in zip(v,v[1:]):polygon(6,a+f*ra,b+f*rb,b+g*rb,a+g*ra)
        def petal(p,d,x,width,z,k,leaf=False):
            def pos(t,a):
                return p+d*t+x*(width*a)+z*(.064*t*t+.076*a*a-.046*sin(3*t))
            a0,b0=p,p
            for t,w in ([(.366,.788),(.584,1),(.886,.482),(1,0)]if leaf else[(.373,.673),(.731,1),(.973,.528)]):
                a,b=pos(t,w),pos(t,-w)
                if a0==b0:polygon(k,p,a,b)
                elif a==b:polygon(k,a0,a,b0)
                else:polygon(k,a0,a,b,b0)
                a0,b0=a,b
            if not leaf:polygon(k,a0,pos(.904,0),b0)
        for l in range(6 if strong else 5):
            spin=j+l*tau/5+u(-.48,.48)
            pole=V((cos(spin),sin(spin),u(-.36,.92)))
            a=V();b=pole*u(.115,.24);c=b+(pole+V((u(-.28,.38),u(-.3,.33),u(.06,.55))))*u(.114,.251)
            stick(a,b,.009,.0054);stick(b,c,.00565,.0024)
            for k in range(10 if strong else 7):
                alpha=k*2.36+spin
                base=a.lerp(b,(k+1)/5)if k<4 else b.lerp(c,(k-3)/(6 if strong else 3))
                normal=V((cos(alpha),sin(alpha),u(-.627,.752))).normalized()
                end=base+normal*u(.028,.089)
                stick(base,end,.00297,.0011)
                if k%3==0:
                    leaf=(normal+V((.163,-.069,.22))).normalized()*u(.077,.139)
                    axis=leaf.orthogonal().normalized()
                    petal(base,leaf,axis,.021,leaf.cross(axis),r.choice((4,5)),True)
                if k%2==0 and not strong:continue
                v=normal.to_track_quat('Z','Y')
                size=u(.017,.0365)
                col=r.randrange(4)
                for q in range(5):
                    a1=(q+k*.22)*tau/5
                    d=v@V((cos(a1),sin(a1),u(.101,.399)))*size
                    petal(end,d,normal.cross(d).normalized(),size*u(.461,.618),normal*size,col)
                for q in range(4 if strong else 1):
                    a1=q*tau/4
                    e=v@V((cos(a1),sin(a1),0));perp=normal.cross(e)
                    polygon(7,end+perp*.002,end+e*size*.242+normal*.0105,end-perp*.002)
        geo=bpy.data.meshes.new('桃花簪 · '+str(j));geo.from_pydata(points,[],faces)
        for mat in tones:geo.materials.append(mat)
        geo.polygons.foreach_set('material_index',np.array(ids,dtype='i'))
        geo.polygons.foreach_set('use_smooth',np.ones(len(ids),dtype=bool));geo.update()
        return geo
    variants=[twig(i,i<8) for i in range(19)]
    hero=0
    for o in clusters:
        x,y,z=o.location
        near=(abs(x+34)<4.8 and -66<y<-40)or(abs(x-1.7)<8 and -74<y<-56)
        o.data=r.choice(variants[:8]if near else variants[8:])
        o.scale*=u(.92,1.36)
        hero+=near
    print('桃枝',len(clusters),hero,flush=True)
    return dict(花枝=len(clusters),近景=hero,母枝=len(variants))
def trunk(s,m,r):
    art=mats()
    u=r.uniform
    bark=finish('老桃心木',['160E0A','30251D','5A4431','947955'],1.83,179,.00208,(.51,.701),(2.54,2.71,.473),moss='455927')
    pieces=[];original=0
    for o in objects(s,'forest.garden'):
        if title(o)=='山桃':
            original+=sum(len(f.vertices)==10 for f in o.data.polygons)
            pieces+=repair(o,bark,-1000)
    assert original==6*len(pieces) and len(pieces)==143,(original,len(pieces))
    m['木干修整']=pieces
    print('桃木',len(pieces),flush=True)
    herbs=[];turf=[]
    for a in pieces:
        x,y,_=a['root']
        if not (-41<x<14 and -78<y<-33):continue
        for _ in range(47):
            t=u(0,tau);w=u(.128,.537)
            herbs.append((x+w*cos(t),y+w*sin(t),.002,u(.106,.31)))
    mesh=objects(s,'forest.ponds')
    lawn=[finish('薄草 · 湿土'+str(i),t,.937,148,.00463,(.392,.714),(1.21,1.07,1),moss='617633')for i,t in enumerate([
        ['1C2B19','34412A','515D39','707143'],['29231C','59442F','776553','938971'],['14271A','3A4C28','6E7E3E','7B8246']])]
    for o in mesh:
        if o.type!='MESH' or not o.name.startswith('池岸地面'):continue
        for slot in o.material_slots:
            mat=slot.material
            key=mat.name if mat else ''
            slot.link='OBJECT';slot.material=lawn[1 if any(w in key for w in ('泥','路','石','岩','灰'))else 2 if key.endswith(('1','3'))else 0]
        for f in o.data.polygons:
            if f.normal.z<.77:continue
            x,y,z=o.matrix_world@f.center
            if not(-46<x<17 and -78<y<-35):continue
            if (abs(x+34.45)<1.18 and y<-38)or abs(x-4.59)<1.24 and -70.86<y<-66.79:continue
            if any((p['origin'][0]-x)**2+(p['origin'][1]-y)**2<.349 for p in m['rehearsal'] if p['area']in ('forest','spark','willow')):continue
            for _ in range(r.randint(0,6)):
                turf.append((x+u(-.27,.27),y+u(-.29,.29),z+.003,u(.046,.149)))
    col=getcol(s,'forest.garden')
    for i in range(0,len(herbs+turf),2100):crevice(col,'forest.garden',art['grass'],(herbs+turf)[i:i+2100],54138+i)
    print('草丛',len(herbs),len(turf),flush=True)
    return bark
def folded(s,m):
    # 使衣物远离小桩表皮。原搭衣长度保留，布的两个下垂边随木桩的实测横断面出让。
    post=next(o for o in objects(s,'forest.stump')if o.name.startswith('搭衣小桩'))
    old=objects(s,'forest.robe')
    wood=[o for o in objects(s,'forest.stump')if o.name.startswith(('搭衣小桩','不平断面','老根与常春藤'))]
    tree=surface(wood)
    col=old[0].users_collection[0];col.hide_viewport=False;bpy.context.view_layer.update()
    report={}
    for i,robe in enumerate(sorted(old,key=lambda q:'靛'in q.name)):
        mat=finish('桩上衣物'+str(i),(['8D8067','D3CAB4','EEE1CC','FFFBED'],['151D31','243759','495673','687AA2'])[i],5.2,1138,.00031,(.561,.83),(1.1,1.66,1.06))
        put(robe,mat)
        cen=centre(post);g=robe.data
        im=robe.matrix_world.inverted()
        for v in g.vertices:
            p=robe.matrix_world@v.co
            side=1 if p.y>=cen.y else -1
            if p.z<.701+i*.009:
                start=V((p.x,cen.y+side*1.62,p.z))
                a=tree.ray_cast(start,(0,-side,0),1.65)[0]
                if a:
                    spot=side*(a.y-cen.y)
                    p.y=cen.y+side*max(abs(p.y-cen.y),spot+.017+.013*i+.004*cos(p.z*61+p.x*32))
            start=V((p.x,p.y,1.5))
            a=tree.ray_cast(start,(0,0,-1),1.24)[0]
            if a and p.z>.566:
                p.z=max(p.z,a.z+.0075+.014*i+.0038*cos(p.x*83+p.y*17))
            v.co=im@p
        g.update()
        bpy.context.view_layer.update()
        report[robe.name]=len(surface([robe]).overlap(tree))
    print('衣木重叠诊断',report,flush=True)
    m['搭衣量测']=report
    col.hide_viewport=True;bpy.context.view_layer.update()
def willow(s,m,bark,r):
    col=getcol(s,'forest.stump')
    W=Work(col,'forest.stump')
    pending=[o for o in objects(s,'forest.stump')if '老根与常春藤'in o.name]
    remove(pending)
    wood=finish('年轮',['21110B','543822','9C7B51','BA9A6A'],6.13,231,.0016,(.384,.72),(1.23,1.1,.44),moss='615431')
    for ob in objects(s,'forest.stump'):
        if ob.type!='MESH':continue
        put(ob,wood if title(ob)=='不平断面'else bark)
        for p in ob.data.polygons:p.use_smooth=True
    vine=[make_foliage('藤蔓'+str(i),t)for i,t in enumerate([['0F2119','294129','4B6B38','739849'],['162218','3A5429','708747','B2AF5E'],['222819','323516','5D693E','7A893F']])]
    u=r.uniform;data=[]
    for i,(u0,v0,h,rr) in enumerate([(124.91,53.44,.902,.526),(124.55,55.99,.681,.373)]):
        x,y,z=place(17,u0,v0)
        def vec(a):return V((cos(a),sin(a),0))
        def at(a,d,z):return V((x,y,z))+vec(a)*d*rr
        for j in range(15):
            a=j*tau/15+u(-.132,.124)
            drift=u(-.16,.16)
            q=[at(a,.719,h*.58),at(a,.955,h*.382),at(a+drift*.37,1.054,h*.194),at(a+drift,1.274,.054),at(a+drift*1.3,1.452,-.033)]
            if not i and cos(a)<-.2:q=[at(a,.738,h*.565),at(a,.912,h*.359),at(a,1.062,.132),at(a,1.251,.045),at(a,1.29,-.033)]
            knots=sweep(q,5)
            W.tube('老根与常春藤',knots,[rr*(.204+.031*sin(u0*.2)-.17*(j/(len(knots)-1))**1.624) for j in range(len(knots))],bark,n=15)
        for j in range(11 if not i else 6):
            a0=u(0,tau)
            if i and abs(sin(a0))>.67:continue
            q=[]
            for k in range(29):
                t=k/28;v=.964-.879*t
                a=a0+.238*sin(4.34*t+a0)+.231*t
                dx=.888+.32*(1-v)**3+.06*sin(7*a)+.034*cos(19*a+v)+.023*sin(31*a-2*v)
                dy=.917+.3*(1-v)**2+.067*cos(5*a)+.039*cos(19*a+v)+.018*sin(31*a-2*v)
                p=V((x+rr*cos(a)*(dx+.019),y+rr*sin(a)*(dy+.021),v*(h+.054*sin(4*a)+.031*cos(9*a))-.021))
                q.append(p)
                if k%3!=1:continue
                d=vec(a);b=vec(a+pi/2)*(-1 if k%2 else 1);l=u(.077,.123)
                tip=p+d*l*.664+b*l*.693+V((0,0,-l*.721))
                vv=[p];ff=[]
                for z0 in range(1,11):
                    s0=z0/11;ax=p.lerp(tip,s0)+V((0,0,.0215*sin(pi*s0)))
                    w=sin(pi*s0)**.63*(1+sin(9*s0)*.187)*l*.451
                    side=(b*.53-d*.574)*w
                    ix=len(vv);vv.extend((ax+side,ax+V((0,0,.006)),ax-side))
                    if ix==1:ff.extend([(0,1,2),(0,2,3)])
                    else:ff.extend([(ix-3,ix-2,ix+1,ix),(ix-2,ix-1,ix+2,ix+1)])
                vv.append(tip);ff.extend([(28,29,31),(29,30,31)])
                W.mesh('叶片 · 老根与常春藤',vv,ff,r.choice(vine),True)
            W.tube('常春藤细茎',q,.0047,r.choice(vine),7)
        data.append([x,y,h,rr])
    m['实桩']=data
    bpy.context.view_layer.update()
    folded(s,m)
def shoes(s,m):
    deck=surface([o for o in objects(s,'forest.ponds')if o.name.startswith('池岸地面')])
    output={}
    with cast_visible(s):
        for zone in ('forest','willow','spark'):
            cast=objects(s,'blocking.'+zone)
            for role in [a for a in m['rehearsal']if a['area']==zone]:
                nodes=[o for o in cast if o.type=='MESH'and o.active_material and o.active_material.name==role['colour']]
                feet=[o for o in nodes if o.name.startswith(('左足','右足'))]
                if len(feet)!=2:continue
                diff=.00017-min(gap(o,deck)['distance']for o in feet)
                if abs(diff)>.044:continue
                for o in nodes:o.location.z+=diff
                role['origin'][2]+=diff
                for v in role['joints'].values():v[2]+=diff
                bpy.context.view_layer.update()
                output.update({o.name:gap(o,deck)['distance']for o in feet})
    print('岸边足底',output,flush=True);m['岸边足底']=output
def framed(s,m):
    for n,eye,look,lens in [
      ('forest_front',(-34.61,-63.312,1.527),(-34.52,-53.206,.91),25.8),
      ('forest_reverse',(-34.46,-50.11,1.654),(-34.628,-59.08,.871),31.05),
      ('forest_side',(-28.056,-60.241,1.397),(-34.71,-59.25,.681),22.29),
      ('forest_wide',(-30.221,-65.911,2.967),(-34.78,-57.185,.886),20.28),
      ('spark_front',(-.75,-68.75,1.586),(-.064,-64.533,.845),27.42),
      ('spark_reverse',(-.134,-61.15,1.497),(-.056,-65.739,.926),29.53),
      ('spark_side',(-3.71,-65.12,1.451),(2.551,-64.909,.826),31.4),
      ('spark_wide',(-3.147,-68.696,2.33),(.177,-64.761,.74),20.47),
      ('willow_front',(2.244,-71.264,1.476),(5.103,-68.126,.633),28.7),
      ('willow_reverse',(6.581,-65.802,1.624),(4.351,-68.614,.683),27.73),
      ('willow_side',(1.314,-68.672,1.428),(4.707,-68.726,.607),28.34),
      ('willow_wide',(1.82,-72.22,2.212),(5.613,-68.233,.614),21.94)]:
        camera(s,m,n,eye,look,lens)
    camera(s,m,'forest_plan',(-34.59,-57.48,53),(-34.59,-57.48,0),32,37.71)
    camera(s,m,'spark_plan',(-.01,-64.74,44),(-.01,-64.74,0),32,15.29)
    cam(s,m,'course_fork',(-34.411,-47.043,1.571),(-33.774,-43.755,1.232),31,like='forest_front')
    cam(s,m,'course_root',(3.205,-70.944,1.044),(4.482,-69.235,.543),44,like='willow_front')
    cam(s,m,'course_bark',(3.485,-68.972,1.023),(4.571,-67.891,.675),51,like='willow_front')
def work(s,m):
    r=random.Random(4792)
    timber=trunk(s,m,r)
    m['花枝实测']=sprigs(s)
    willow(s,m,timber,r)
    granite=[finish('短桥石'+str(i),t,2.641,226,.00286,(.278,.544),(1,1.41,1),moss='405333',damp=True) for i,t in enumerate([['1A221F','535344','8C8B79','BEB6A2'],['232F2A','57564C','848479','AFA287'],['333C36','6A685B','B5B2A3','CCBEA0']])]
    for o in objects(s,'forest.approach'):
        if o.type=='MESH':put(o,r.choice(granite))
    for o in objects(s,'forest.gully'):
        if title(o)=='池缘卵石':
            put(o,finish('池石',['171F1E','3A4338','5D685D','949175'],3.34,284,.0049,(.286,.692),(1,1,1.46),moss='435A2B',damp=True))
            for f in o.data.polygons:f.use_smooth=True
    for o in s.objects:
        if o.type=='LIGHT'and o.data.type=='SUN':
            o.data.angle=.496;o.data.energy*=.614
    col=getcol(s,'forest.garden')
    area(s,col,'池西阴天',(1.311,-66.82,6.1),(4.341,-68.644,.24),(14,14),1328,(.937,.945,1))
    area(s,col,'林间漫射',(-32.6,-54.73,6.7),(-34.45,-55.38,.17),(13.82,22.1),2211,(1,.91,.819))
    s.view_settings.exposure+=.607
    framed(s,m);shoes(s,m)
def drape(s,m):
    cloth(s,m,'island_robe')
    for d in ('front','reverse','side','wide','plan'):
        src='willow_'+d;k='robe_'+src
        c=s.objects[src]
        ob=s.objects.get(k)
        if ob is None:
            ob=c.copy();ob.data=c.data.copy();ob.name=k
            c.users_collection[0].objects.link(ob)
        ob.matrix_world=c.matrix_world
        ob.data.lens=c.data.lens;ob.data.ortho_scale=c.data.ortho_scale
        m['cameras'][k]=dict(m['cameras'][src],camera=k)if 'camera'not in m['cameras'][src]else{**m['cameras'][src],'camera':k}
    s.name=m['site']='island_robe'
    s.camera=s.objects['robe_willow_front']
    s['状态说明']='小桩上搭着月白衣和靛蓝披帛，地形、树根及坐标保持不变。'
    bpy.context.view_layer.update()
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        if k=='island':
            _,m,s=load(src,k);work(s,m)
        else:
            _,m,s=load(ver,'island');drape(s,m)
        persist(folder,k,s,m)
