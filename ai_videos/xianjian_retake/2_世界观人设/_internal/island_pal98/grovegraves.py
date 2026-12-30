"""首访、葬后同源。根据宫后反复接近的格子补树木，保留清晰覆土坡面与通行地。"""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(__file__))
from embankment import *
from supports import surface
from projectwalk import orchard
from habitat import Grove
from math import sin,cos,tau
from bpy_extras.object_utils import world_to_camera_view
def moss(s,m):
    olds=[]
    for o in list(objects(s,'tomb.tuft')):
        if o.name.startswith(('野草 · 护岸短莎','叶片 · 覆冢细草','湿苔 · 覆土泥粒')):olds.append(o)
        elif o.name.startswith('野草 · 弯尖叶') and max((o.matrix_world@V(b)).z for b in o.bound_box)>.15:olds.append(o)
    remove(olds)
    print('撤去过密罩草',len(olds),flush=True)
    old=finish('陈土 · 迎阴草绒',['423322','594834','796044','948053'],5.431,214,.0036,(.528,.799),(1.38,1.27,2.11),moss='6B7C36')
    wet=finish('旧冢 · 湿苔',['33371D','52572E','6D7E37','919852'],8.11,323,.0028,(.54,.726),(1.32,1.12,1.718))
    fresh=[finish('新冢 · 黄土'+str(i),t,4.267,371,.0049,(.532,.78),(.82,1.116,2.38))for i,t in enumerate([
        ['492C20','6F4933','876342','AA8559'],['492F20','69492C','93704C','A47951'],['412A24','684638','835C3D','99744D']])]
    bark=finish('湿枯叶',['462A17','704834','975F2D','C59455'],8.43,227,.0004,(.44,.665))
    grass=[make_foliage('陵上细蕨'+str(i),t)for i,t in enumerate([
        ['27321C','394C22','637638','93A254'],['3C3612','524F24','7F8537','A29247'],['243418','3D561C','607A3B','8C9D62']])]
    bodies=sorted([o for o in s.objects if o.name.startswith('覆土')and o.get('part','').startswith('tomb.grave')],key=lambda o:o.name)
    assert len(bodies)==len(m['mounds'])
    marks={}
    for o in bodies:
        idx=int(o.get('part')[-1])
        rng=random.Random(24000+idx);random.seed(310+idx);u=rng.uniform
        soil=old if not idx else rng.choice(fresh)
        if o.data.users>1:o.data=o.data.copy()
        o.data.materials.clear();o.data.materials.append(soil)
        if not idx:o.data.materials.append(wet)
        c=o.users_collection[0];g=Earth(None)
        x,y=m['mounds'][idx][2:4]
        # 不动墓丘边缘和碑的落点。在坡肩上增加自然压实纹和出土高差。
        def field(q):
            return noise.fractal(q*4.6,.686,2.02,5)+.326*cos(9.844*q.x-7.735*q.y)+.16*sin(33*q.y)
        matrix=o.matrix_world.copy();inv=matrix.inverted()
        for pt in o.data.vertices:
            q=matrix@pt.co
            if q.z<.044 or (q.y-y<-.54 and abs(q.x-x)<.236):continue
            h=field(q);w=min(1,(q.z-.044)*4.67,max(0,(.49-q.z)*12.47))
            q.z+=w*.0192*h
            pt.co=inv@q
        o.data.update()
        for f in o.data.polygons:
            f.use_smooth=True
            q=matrix@f.center
            f.material_index=int(not idx and field(q)>-.067)
        cast=surface([o])
        grit=leaves=blades=0
        skip=0
        for j in range(2850 if not idx else 1590):
            a=u(x-.57,x+.57);b=u(y-.74,y+.74)
            if b-y<-.566 and abs(a-x)<.237:continue
            q,n,k,_=cast.ray_cast((a,b,2),(0,0,-1),2.1)
            if q is None or q.z<-.008 or abs(n.z)<.147:continue
            if n.z<0:n=-n
            w=field(q)
            r=u(.0045,.0231)
            if j%3==0:
                g.rock(wet if not idx and w>-.164 else rng.choice(fresh) if idx else old,q-n*r*.245,(r,r*u(.68,1.5),r*u(.41,.78)),7,5,.296);grit+=1
            if w>.16 and rng.random()<(.27 if idx else .69):
                for z in range(rng.randint(2,5)):
                    az=u(0,tau);d=V((cos(az),sin(az),0))*u(.014,.034)
                    e=V((0,0,u(.006,.024)))+n*u(.003,.014)
                    r=V((-sin(az),cos(az),0))*u(.0009,.0023);h=q-n*.0013
                    g.face(rng.choice(grass),h-r*.56,h+r*.51,h+d*.416+e*.822+r,h+d+e,h+d*.416+e*.822-r);blades+=1
            if rng.random()<(.0192 if not idx else .0126):
                az=u(0,tau);d=V((cos(az),sin(az),0))
                d=(d-d.dot(n)*n).normalized()*u(.014,.036)
                a1=d.cross(n)*.41
                t=q+n*.0018
                g.face(bark,t-d,t+a1,t+n*.0032);g.face(bark,t-d,t+n*.0032,t-a1)
                g.face(bark,t+n*.0032,t+a1,t+d);g.face(bark,t+n*.0032,t+d,t-a1);leaves+=1
        unpack(g,c,'tomb.tuft','草冢 · 碎土苔叶')
        marks[o.name]=dict(pea=grit,shortGrass=blades,leaves=leaves,layers=['陈土','绒苔']if idx==0 else['新土'])
    m['覆土地被']=marks
    print('坡面',marks,flush=True)
def copse(s,m):
    random.seed(19823);u=random.uniform
    c=s.objects['墓园草地'].users_collection[0]
    col='tomb.memorial'
    trunk=finish('墓间清疏小树',['281807','40291C','58432F','866340'],1.37,222,.00199,(.523,.812),(2.389,2.433,.378),moss='473D29')
    shades=[make_foliage('春梢'+str(i),t)for i,t in enumerate([
        ['152419','2F3F21','55642F','707B43'],['122215','354B1B','4A6633','839456'],['243019','39441F','606D3D','777D3F']])]
    bloom=[make_foliage('林花'+str(i),t)for i,t in enumerate([['8C4B4E','BB6D6A','D68876','F0B395'],['D7A18C','E7BDAC','E8CCC0','FFF6DD']])]
    start=['west275','west389']
    truth=[json.loads((D/'traversal'/k/'survey.json').read_bytes())for k in start]
    assert all(z['map']==20 for z in truth)
    blocked=[(65,-24),(78,-20),(56,-17),(60,-21),(69,-27)]
    flowers=[(76,-26),(81,-23),(82,-22),(75,-25)]
    bvh=surface([s.objects['墓园草地']])
    logs=[]
    # 实机沿途的细树树冠略高于演员。平面图的碑顶和正侧向剧照视线均须可见。
    for i,(a,b)in enumerate(blocked+flowers):
        assert all([a,b]in z['blocked']and [a,b]not in z['seen']for z in truth),(a,b)
        x,y=orchard(a,b)
        root=bvh.ray_cast((x,y,1),(0,0,-1),1.99)[0]
        assert root,(x,y)
        tree=i<len(blocked)
        e=Earth(None);spray=Earth(None)
        logs.append(dict(cell=[a,b],base=list(root),label='细树'if tree else'花灌木'))
        if tree:
            # 参照实机中位置相邻的树干直径，成年树在外围。低处六条支根由落点向土中收。
            swing=u(0,tau);a0=u(-.014,.014)
            h=u(2.978,3.865)
            k0=root-V((0,0,.124))
            for n in range(6):
                t=n*tau/6+swing
                e.rod(trunk,root+V((0,0,.116)),root+V((.217*cos(t),.192*sin(t),-.027)),.048,.009,9)
            for n in range(15):
                f=(n+1)/15
                d=.024*sin(3.47*f)+f**3*.269*sin(6.16*f)
                k1=root+V((d*cos(swing)+a0*f,d*sin(swing),h*f))
                r0=.086-.057*n/15+.032*int(n==0)
                e.rod(trunk,k0,k1,r0,.0865-.057*f,17)
                if k1.z>2.139:
                    for j in range(2):
                        p=swing+n*2.371+j*3.21
                        tip=k1+V((cos(p),sin(p),u(.192,.714)))*u(.543,.96)
                        joint=k1.lerp(tip,.66)+V((u(-.079,.079),u(-.075,.075),u(.016,.119)))
                        e.rod(trunk,k1,joint,r0*.69,.021,9);e.rod(trunk,joint,tip,.022,.0093,8)
                        for t in range(5):
                            u0=u(0,tau)
                            bud=joint.lerp(tip,t*.246)
                            tw=bud+V((cos(u0),sin(u0),u(.27,1.17)))*u(.156,.427)
                            e.rod(trunk,bud,tw,.01,.003,6)
                            for m1 in range(19):
                                ang=u0+u(-1.414,1.414)
                                at=bud.lerp(tw,u(0,1.2));l=u(.072,.148)
                                # 留出向下看碑的窄缝，避开旧墓与七碑。
                                if any((at.x-x0)**2+(at.y-y0+.657)**2<.126 for _,_,x0,y0 in m['mounds']):continue
                                spray.leaf(random.choice(shades),at,V((cos(ang),sin(ang),u(-.31,.81)))*l,l*.236,.0135)
                k0=k1
        else:
            for z in range(35):
                p=u(0,tau);sz=u(.048,.214)
                tip=root+V((cos(p)*sz,sin(p)*sz,u(.32,.67)))
                e.rod(trunk,root-V((0,0,.043)),tip,.0127,.0034,6)
                for n in range(39):
                    t=u(0,tau);q=root.lerp(tip,u(.146,1.12))
                    spray.leaf(random.choice(shades),q,V((cos(t),sin(t),u(.16,.79)))*.099,.024,.006)
                if z%4!=0:continue
                hue=random.choice(bloom)
                for n in range(5):
                    t=n*tau/5+p
                    spray.leaf(hue,tip,V((cos(t),sin(t),u(.28,.77)))*.031,.014,.006)
        out=unpack(e,c,col,('树干 · 绕行' if tree else '花丛 · 树枝')+str(i))
        logs[-1]['objects']=[v.name for v in out]
        unpack(spray,c,'tomb.edge',('林隙 · 嫩叶'if tree else'林隙 · 繁花')+str(i))
    m['后园阻挡']=logs
    print('实走遮挡',[(x['cell'],x['label'])for x in logs],flush=True)
def recheck(s,m):
    d=[]
    for t in m['后园阻挡']:
        bvh=surface([s.objects[n]for n in t['objects']])
        q=V(t['base'])
        hits=[]
        for z in ([.222,.741,1.203,1.652]if t['label']=='细树'else[.103,.246]):
            p=q+V((0,0,z))
            f=bvh.find_nearest(p,.172)[0]
            assert f is not None,(t,z)
            hits.append(round((f-p).length,6))
        d.append(dict(**t,probes=hits))
    return d
def passage(s,m,routes,body,report):
    # 宫后两档都在 56,-17 受树阻。沿两个相邻格列分别从树北、树南走，保留被挡直线对照和完整网格测试。
    report['实机阻挡']=recheck(s,m)
    surveys=[json.loads((D/'traversal'/p/'survey.json').read_bytes())for p in ('west275','west389')]
    result=[]
    for name,pairs,step,r in routes:
        if name!='西墓道':
            result.append((name,pairs,step,r));continue
        assert len([p for p in pairs if tuple(p[0])==(-11.11,34.35)])==1
        rec=body.route(pairs,step,r,False)
        assert rec['events'] and set(rec['events'])=={m['后园阻挡'][2]['objects'][0]},rec
        report['西墓道直线反例']=rec
        for v in (-16,-18):
            cells=[[u,v]for u in range(54,59)]
            assert all(a in survey['seen']for a in cells for survey in surveys)
            via=[orchard(*a)for a in cells]
            test=[]
            for a,b in pairs:
                if tuple(a)!=(-11.11,34.35):
                    test.append((a,b));continue
                points=[a]+via+[b]
                test.extend(zip(points,points[1:]))
            key='西墓道'if v==-16 else '西墓道北绕'
            report.setdefault('西行折线',{})[key]={'grid':cells,'points':via}
            result.append((key,test,step,r))
    return result

if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        moss(s,m);copse(s,m)
        bpy.context.view_layer.update()
        recheck(s,m)
        c=s.objects['墓园草地'].users_collection[0]
        area(s,c,'雨歇树隙 · 东',(3.384,36.112,3.182),(.912,37.98,.287),(3.763,2.746),253,(.979,.992,.919))
        area(s,c,'雨歇树隙 · 西',(-9.98,37.24,5.36),(-6.39,39.73,.344),(11.2,4.71),811,(1,.918,.814))
        s['墓道与后园']='西侧绕行和花丛依第22章275档与第23章389档二次定位。首访一座南向旧碑。葬后旧墓不变，原有树木之间增加七处新土。'
        persist(folder,k,s,m)
