"""铜炉的泥芯、失蜡纹饰和西殿材质。"""
from niche import *
import random
from math import atan2
from mathutils import geometry
from stonefinish import rgb

def sweep(keys,steps=5):
    out=[];p=list(map(V,keys))
    for j in range(len(p)-1):
        a,b,c,d=[p[min(max(i,0),len(p)-1)]for i in (j-1,j,j+1,j+2)]
        for k in range(steps):
            t=k/steps;out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c-a+d)*t*t*t))
    return out+[p[-1]]
def burner(s,m):
    part='palace.pot';old=objects(s,part)
    pot=s.objects['敞口炉身']
    W=Work(pot.users_collection[0],part)
    patina=finish('炉 · 沉铜与孔雀石',['141813','423D2D','715D41','948464'],4.73,335,.00042,(.28,.65),metal=.645,coat=.072,moss='426C57')
    worn=finish('炉 · 打磨高点',['251C13','6B4F35','9A754A','C0A374'],11.15,448,.00021,(.213,.53),metal=.83)
    recessed=finish('炉 · 漆黑凹口',['0D1110','1F201B','394338','68624F'],9.38,640,.00031,(.47,.86),metal=.458,moss='343F36')
    dis=[]
    for obj in old:
        if obj.name.startswith('炉耳'):dis.append(obj)
        elif obj.name.startswith('香灰'):pass
        else:put(obj,worn if obj.name.startswith(('耳','错铜线','三角雷纹'))else patina)
    bpy.data.batch_remove(ids=dis)
    cen=V((-4.2,15.1984,0))
    # 兽首、三爪、卷眉和颊侧鬃毛，和原三支铜足相接。
    for j,a in enumerate((pi,-pi/3,pi/3)):
        radial=V((cos(a),sin(a),0));side=V((-sin(a),cos(a),0));normal=V((0,0,1))
        def point(x,y,z):return cen+radial*x+side*y+normal*z
        def ell(name,c,r,mat,tilt=0,turn=0):return W.ell(name,point(*c),r,mat,(0,tilt,a+turn),n=26,l=15)
        def line(name,vs,r,mat):
            ps=sweep([point(*p)for p in vs])
            if type(r) is tuple:r=[r[0]+(r[1]-r[0])*i/(len(ps)-1)for i in range(len(ps))]
            return W.tube(name,ps,r,mat)
        ell('兽额',( .341,0,.174),(.055,.067,.066),patina,-.27)
        ell('颌',( .365,0,.123),(.037,.039,.024),patina)
        ell('眉桥',(.382,0,.17),(.026,.021,.038),worn,.42)
        ell('螭鼻',(.401,0,.153),(.016,.029,.013),worn)
        line('口裂',[(.381,-.031,.146),(.398,-.019,.136),(.4,0,.133),(.398,.019,.136),(.381,.031,.146)],.0039,recessed)
        for d in (-1,1):
            ell('眼窝',(.381,d*.032,.179),(.011,.02,.012),recessed,.095,d*.355)
            ell('兽目',(.388,d*.031,.1805),(.007,.0092,.0077),worn,0,d*.45)
            ell('鼻孔',(.414,d*.013,.153),(.0049,.0063,.0043),recessed)
            ell('唇珠',(.392,d*.02,.146),(.0125,.019,.012),patina,0,d*.14)
            line('卷眉',[(.38,d*.012,.19),(.391,d*.023,.194),(.387,d*.044,.2),(.370,d*.058,.211),(.358,d*.054,.219),(.36,d*.046,.211)],(.009,.0021),worn)
            line('短须',[(.397,d*.012,.145),(.399,d*.03,.143),(.38,d*.049,.157),(.359,d*.061,.143),(.362,d*.059,.137)],(.0046,.0018),worn)
            for i in range(4):
                z=.219-i*.021
                line('颊鬃',[(.359,d*.045,z),(.352,d*.063,z+.006),(.334,d*.077,z+.003),(.311,d*.073,z-.019),(.316,d*.067,z-.023)],(.0082,.002),worn if i==1 else patina)
            for k in range(3):
                line('前额火纹',[(.385,d*(.009+.012*k),.196),(.374,d*(.008+.009*k),.214),(.352,d*(.013+.009*k),.232)],(.0037,.0014),worn)
        for t in (-1,0,1):
            ell('趾垫',(.334-.009*abs(t),.041*t,.033),(.047,.023,.032),patina,.17,t*.23)
            line('铜爪',[(.343,t*.044,.053),(.36,t*.047,.047),(.381-.008*abs(t),t*.052,.028),(.384-.012*abs(t),t*.054,.008)],(.012,.003),worn)
    # 双耳先外翻后内卷，滚边沿中轴收进末端。
    for d in (-1,1):
        def arc(k):return cen+V((0,d*k[0],k[1]))
        path=sweep([arc(p)for p in ((.338,.413),(.391,.45),(.415,.53),(.407,.614),(.434,.68),(.484,.701),(.502,.684),(.49,.656),(.464,.659),(.466,.674))],10)
        radii=[.019+.008*(1-i/(len(path)-1))+.005*cos(pi*i/(len(path)-1)) for i in range(len(path))]
        W.tube('炉耳',path,radii,patina,n=24)
        for sign in (-1,1):
            W.tube('耳缘铜线',[p+V((sign*r*.95,0,0))for p,r in zip(path,radii)],.0033,worn)
        for t in [10,13,15,38,41,44]:
            p=path[t];u=(path[t+1]-path[t]).normalized();n=V((1,0,0))
            W.tube('耳箍',[p+(n*cos(i*tau/26)+u.cross(n)*sin(i*tau/26))*radii[t]for i in range(26)],.0028,worn,n=7,loop=True)
    # 灰面打破平整高光，用不规则烧结细块和少许炭屑。
    rng=random.Random(247)
    grey=finish('冷灰细炭',['161714','302F27','7F7D73','BFB59B'],62,811,.00037,(.65,.94))
    for i in range(112):
        a=rng.random()*tau;r=.256*sqrt(rng.random());l=.001+rng.random()**3*.008
        o=W.ell('香灰细块',cen+V((cos(a)*r,sin(a)*r,.422)),(l,l*.64,l*.56),grey,(0,rng.uniform(-.44,.44),a),n=8,l=5)
    bpy.context.view_layer.update()
    m['炉形']=dict(center=list(cen),ears=[0,1,0],feet=[180,-60,60],extents=bounds(objects(s,part)),summary='向西一足、东南东北各一足，双耳沿南北向，香灰无烟。')
    cam(s,m,'course_bronze',(-2.71,14.623,.512),(-4.16,15.225,.339),38)
    cam(s,m,'course_claw',(-3.488,14.463,.209),(-4.025,14.937,.157),54)
    print('三足炉',m['炉形'],flush=True)
def pavement(s,area,tile,gap,newmat):
    tiles=objects(s,area+'.floor')
    joints=finish('石地接缝 · 含积尘',['161616','3B3833','504C46','756D65'],24,286,.00044,(.63,.9))
    count=0
    for o in tiles:
        if o.name.startswith('石地衬层'):put(o,joints);continue
        if o.type!='MESH' or not o.name.startswith('整铺砂岩'):continue
        put(o,newmat)
        for i in (0,1):
            if o.dimensions[i]>gap*80:o.scale[i]*=(1-gap/o.dimensions[i])
        count+=1
    return count
def carpet(s):
    rug=finish('朱毯 · 踩绒与经纬',['250919','5A1720','82262A','B34134'],3.71,590,.0009,(.67,.91),(1.2,2.45,1))
    fine=finish('红垫 · 织纬',['3D1120','752327','9D3A33','C76A49'],5.71,675,.0012,(.63,.91),(1.2,2.45,1))
    braid=finish('毯缘 · 旧金丝',['4D311F','754E2F','9E7649','BFA485'],13,610,.00052,(.49,.79),metal=.19)
    for o in objects(s,'palace.kneel')+objects(s,'palace.rug'):
        put(o,braid if o.name.startswith(('手缝滚边','毯竖边','毯横边'))else rug if o.name.startswith('绒毯')else fine)
    W=Work(s.objects['绒毯'].users_collection[0],'palace.rug')
    for sign in (-1,1):
        for b in [.115,.156]:
            W.box('暗花缘经',(-6.16+sign*(1.404-b),15.4,.01665),(.008,6.173-2*b,.0006),braid,0)
            W.box('暗花缘纬',(-6.16,15.4+sign*(3.0865-b),.01665),(2.808-2*b,.008,.0006),braid,0)
        for along in (0,1):
            radius=1.27 if along==0 else 2.953
            run=2.94 if along==0 else 1.26
            N=round(2*run/.078)
            def point(i):
                t=i/(4*N)
                u=sign*(radius+.0125*sin(tau*N*t));v=-run+2*run*t
                return (-6.16+(v if along else u),15.4+(u if along else v),.0167)
            W.tube('毯缘回纹',[point(i)for i in range(4*N+1)],.00165,braid,n=6)
    for q in [rug,fine]:
        bs=next(a for a in q.node_tree.nodes if a.type=='BSDF_PRINCIPLED')
        if bs.inputs.get('Sheen Weight'):bs.inputs['Sheen Weight'].default_value=.33
    bpy.context.view_layer.update()
def staining(s,m):
    # 遇袭后的脚底印分为前掌与跟部，薄水膜跟随石板，位置两侧错开。
    rng=random.Random(1608)
    dark=finish('潮迹 · 石地薄水',['312E2C','575149','706954','8A8575'],14.2,317,.00014,(.19,.52),coat=.39,damp=True)
    W=Work(s.objects['敞口炉身'].users_collection[0],'palace.floor')
    traces=[]
    for sign in (-1,1):
        for i in range(7):
            x=-3.87+i*.541+sign*.15;y=15.26+sign*(.982+.119*i)+(-1)**i*.083
            if i==5 and sign>0:continue
            turn=Matrix.Rotation(pi+sign*.172+(-1)**i*.116,3,'Z')
            for dx,a,b in ((-.072,.039,.036),(.059,.064,.044)):
                outline=[]
                for k in range(25):
                    t=tau*k/25;d=rng.uniform(.782,1.153)
                    outline.append(V((x,y,.00019))+turn@V((dx+a*d*cos(t),b*d*sin(t),0)))
                W.mesh('未干履印',outline,[tuple(range(len(outline)))],dark)
            traces.append([round(x,5),round(y,5)])
    m['湿履位置']=traces
def hall_finish(s,m,after):
    slabs=finish('殿 · 暖灰石板',['3D3A32','807564','AEA08C','CEC3B1'],1.97,217,.00069,
        (.298,.505)if after else (.42,.68),(1,1.221,1.683),coat=.147 if after else .035,damp=after)
    walls=finish('殿 · 石青立板',['252422','544F48','716C62','99938C'],1.66,177,.00088,(.51,.78),(1.73,1.73,.851))
    carving=finish('殿 · 阴面细石',['242420','3F3C34','615D53','7D776E'],2.15,211,.00142,(.513,.763))
    n=pavement(s,'palace',1.28,.0039,slabs)
    for o in objects(s,'palace.walls')+objects(s,'palace.doors')+objects(s,'palace.altar'):
        if o.type!='MESH' or not o.material_slots:continue
        mat=o.material_slots[0].material
        if not mat:continue
        if '石青' in mat.name:put(o,walls)
        elif any(k in mat.name for k in ('砌口','台基','框线')):put(o,carving)
    # 微暖主光保留细金反射，雨前受袭的相对照度下降。
    for o in s.objects:
        if o.type!='LIGHT' or o.data.type!='AREA':continue
        if not (-13<o.location.x<13 and -1<o.location.y<21.6):continue
        factor=.84 if o.name.startswith(('龛前','侧缝顶光'))else .97
        if after:factor*=.566
        o.data=o.data.copy()
        o.data.energy*=factor
        o.data.color=(.635,.816,.909) if after else (.997,.933,.835)
    if after:staining(s,m)
    carpet(s)
    print('石地、毯和反光',n,after,flush=True)
