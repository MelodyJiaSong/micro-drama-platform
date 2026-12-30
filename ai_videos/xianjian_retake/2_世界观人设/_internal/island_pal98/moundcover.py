"""按各墓草坡真实网格的射线命中铺置短草、草籽和湿泥。刻字和墓位不改。"""
import random,math,sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
import bpy
from supports import surface
from stonefinish import finish
from littoral import crevice,unpack,Earth,V,objects,world
from niche import Work
def bank(s,m):
    rng=random.Random(1899);u=rng.uniform
    random.seed(2739)
    roots=[o for o in s.objects if o.name.startswith('覆土') and o.get('part','').startswith('tomb.grave')]
    assert len(roots)==len(m['mounds']),[o.name for o in roots]
    shaders=[finish('冢沿细草'+str(i),palette,4.761,281,.00074,(.46,.81),(2.66,2.42,1.34))for i,palette in enumerate([
        ['141810','363E28','687548','949456'],['1C2614','3A4D2A','587134','839348'],
        ['1A1811','33452B','535C2F','92743E'],['142011','2A4026','526231','748447']])]
    soil=[finish('秋草泥团'+str(i),palette,4.66,211,.00197,(.39,.68),(1.34,1.2,2.65),damp=True)for i,palette in enumerate([
        ['201B16','332C22','4A4436','726554'],['161C11','29361F','4D592E','69793C']])]
    records={}
    for o in sorted(roots,key=lambda o:o.name):
        c=o.users_collection[0]
        cast=surface([o])
        a,b=zip(*[(q.x,q.y) for q in world(o)])
        samples=12520 if o.get('part')=='tomb.grave0'else 5130
        tufts=[];e=Earth(None)
        for j in range(samples):
            x=u(min(a),max(a));y=u(min(b),max(b))
            pt,n,k,_=cast.ray_cast((x,y,2),(0,0,-1),2.12)
            if pt is None or pt.z<-.008 or abs(n.z)<.138:continue
            f=.536+.265*math.cos(x*11.451+.443)*math.cos(y*18.219)+.138*math.sin(y*36.432+x*11.324)
            if rng.random()<f:tufts.append((x,y,pt.z-.0015,u(.017,.096)))
            if j%4==1:
                r=u(.005,.0268)
                e.rock(soil[1 if rng.random()<f else 0],(x,y,pt.z-r*.231),(r,.73*r,.57*r),6,4,.34)
        veg=crevice(c,'tomb.tuft',shaders,tufts,980+int(o.get('part')[-1]))
        assert veg>250
        unpack(e,c,'tomb.tuft','湿苔 · 覆土泥粒')
        records[o.name]=dict(shortGrass=veg,cast=samples)
    m['覆土地被']=records
    print('射线落草',records,flush=True)
    bpy.context.view_layer.update()
