"""M019 可走区内遗物。文字仅把本机字体转换成字形网格，不分发字体文件。"""
from timber import *
FOYER=IN+'/05 · 香炉与残灯'
FENCE=IN+'/06 · 断栅'
THATCH=IN+'/07 · 秸秆和积尘'
def wording(group,string,pos,width,height,rot,material,tag,lod=0):
    data=bpy.data.curves.new(tag,'FONT')
    font=bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf',check_existing=True)
    data.font=font;data.body=string;data.align_x='CENTER';data.align_y='CENTER';data.extrude=.001;data.resolution_u=5
    data.materials.append(MAT[material])
    ob=link(tag,data,group,pos,lod,'inlay')
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    lo=np.min([q.co[:] for q in mesh.vertices],axis=0);hi=np.max([q.co[:] for q in mesh.vertices],axis=0)
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.curves.remove(data)
    if font.users==0:bpy.data.fonts.remove(font)
    a=link(tag,mesh,group,pos,lod,'inlay')
    for v in mesh.vertices:
        v.co=(V((width*(v.co.x-(lo[0]+hi[0])/2)/(hi[0]-lo[0]),height*(v.co.y-(lo[1]+hi[1])/2)/(hi[1]-lo[1]),v.co.z)))
    a.rotation_euler=rotation(rot).to_euler()
    return a
def plaque():
    # 斜倒在地，以一段断枋承托，两个相邻阻挡格内。
    p=V((-4.172,4.918,.202))
    rot=Euler((.762,0,1.511)).to_matrix()
    def at(a,b,h):return p+rot@V((a,b,h))
    q=Geo().box(p,(1.122,.51,.051),rot).item('倒匾暗底','黑漆',FOYER,2,'prop',.012)
    anchor('shrine_hall','倒匾',q,at(0,0,.027))
    g,out=batch(FOYER,1,'prop',.0035)
    for s in (-1,1):
        g('深木').box(at(s*.534,0,.031),(.051,.514,.029),rot)
        g('深木').box(at(0,s*.229,.032),(1.028,.048,.027),rot)
        g('尘金').box(at(s*.496,0,.027),(.007,.41,.005),rot)
        g('尘金').box(at(0,s*.199,.026),(.997,.007,.006),rot)
        g('原木').spar((-4.381,4.918+s*.371,0),at(s*.369,.115,-.026),.042,.067)
    out('匾框与断撑')
    wording(FOYER,'有求必應',at(0,0,.027),.873,.205,rot,'尘金','原图辨读 · 有求必應')
    r=random.Random(24)
    g=Geo()
    for j in range(270):
        g.box(at(r.uniform(-.477,.47),r.uniform(-.172,.172),.0285),(r.uniform(.002,.024),r.uniform(.001,.011),.0014),rot)
    g.item('失金','黑漆',FOYER,0,'inlay')
def lamps():
    for center,s,name in [((-5.016,2.429,.182),0,'门旁残灯'),((-4.864,5.734,.19),1,'横倒残灯')]:
        p=V(center);rot=Euler((.043+1.515*s,.13,.096-.721*s)).to_matrix()
        def world(a,b,c):return p+rot@V((a,b,c))
        g,out=batch(FOYER,1,'prop',smooth=True)
        qs=24
        for j in range(qs):
            ang=tau*j/qs
            rad=lambda k:.123+.051*cos(pi*(k/10-.5))
            def pt(h,k):return world(cos(h)*rad(k),sin(h)*rad(k),k*.0288-.144)
            points=[pt(ang,j)for j in range(11)]
            if s==0 or j not in [4,5,6,7]:
                g('稻黄').branch(points,[.0034]*11,4)
            for k in range(10):
                if (s==1 and ((j-6)**2+(k-4)**2)<13)or (s==0 and (j in (0,1) and k in (5,6,7))):continue
                g('旧纸').add([pt(ang,k),pt(ang+tau/qs,k),pt(ang+tau/qs,k+1),pt(ang,k+1)],[(0,1,2,3)])
        for z in (-.151,.151):
            g('褪朱木').spin(world(0,0,z),[(.125,-.019),(.129,.019),(.098,.022),(.095,-.019),(.125,-.02)],36,rot,False)
        ob=out(name)[0];anchor('shrine_hall',name,ob,p)
def censer():
    x=-.301;y=3.47
    g,out=batch(FOYER,2,'prop',smooth=True)
    body=g('铜锈');lining=g('青铜')
    def p(a,b,c):return (x+a,y+b,c)
    body.spin(p(0,0,0),[(.105,.148),(.172,.158),(.233,.199),(.26,.264),(.251,.348),(.22,.392),(.196,.426),(.189,.447),(.217,.47),(.219,.485),(.192,.486),(.174,.46),(.189,.402),(.213,.351),(.23,.313),(.209,.244),(.15,.207),(.071,.195)],56,flutter=.013)
    for t in (0,2*pi/3,4*pi/3):
        def pt(r,z):return p(r*sin(t),-r*cos(t),z)
        body.branch([pt(.215,.029),pt(.196,.068),pt(.181,.149),pt(.176,.209)],[.042,.036,.039,.057],12)
        lining.ball(pt(.218,.027),(.041,.052,.026),t,12)
        lining.ball(pt(.191,.162),(.057,.04,.065),t,14)
    for s in (-1,1):
        handle=[p(s*w,0,h)for w,h in [(.209,.38),(.242,.415),(.265,.451),(.276,.549),(.297,.576),(.33,.579),(.339,.555)]]
        body.branch(handle,[.024,.029,.021,.019,.021,.018,.013],14)
        lining.ball(handle[-1],(.016,.014,.017))
    for z,r in ((.312,.253),(.33,.252),(.404,.215),(.421,.209),(.484,.219)):
        lining.spin(p(0,0,z),[(r,-.006),(r+.005,0),(r,.007)],56,caps=False)
    lining.spin(p(0,0,.277),[(.215,0),(.209,.032),(.112,.036)],40)
    for j in range(22):
        t=j*tau/22
        lining.ball(p(.26*sin(t),-.26*cos(t),.286),(.008,.007,.009),n=7)
    items=out('三足香炉',(x,y,0))
    anchor('shrine_hall','香炉',items[0],p(0,0,.485))
    Geo().spin(p(0,0,.338),[(.21,-.016),(.211,.002),(.139,-.001),(.035,.007)],50).item('积灰','泥灰',FOYER,1,'prop',smooth=True)
def fence():
    g,out=batch(FENCE,2,'prop',.004)
    r=random.Random(1841)
    for j,x in enumerate([-5.298,-3.88,-2.55,-.53]):
        h=r.uniform(.79,.93)
        if j==3:h=.207
        g('褪朱木').box((x,7.957,h*.5),(.101,.108,h),(0,r.uniform(-.064,.064),0))
        g('深木').box((x,7.956,h-.014),(.121,.121,.057))
    for j in range(22):
        if j in (2,3,7,11,12,13,14,16,18):continue
        x=-5.13+j*.208;h=r.uniform(.672,.72)
        if j in (8,9):h*=r.uniform(.28,.49)
        if j>=15:h*=r.uniform(.068,.187)
        g('褪朱木').box((x,7.957,h/2+.102),(.042,.055,h),(0,r.uniform(-.12,.125),0),[0]*4+[r.uniform(-.027,.02)for _ in range(4)])
    for q0,q1 in [((-5.33,.136),(-2.55,.113)),((-2.57,.112),(-.49,.108)),((-5.31,.79),(-3.88,.729)),((-3.88,.726),(-2.55,.488)),((-2.59,.487),(-2.02,.133)),((-1.79,.119),(-.48,.196))]:
        a,b=q0;c,d=q1
        g('褪朱木').spar((a,7.919,b),(c,7.919,d),.061,.066)
        g('铁').pole((a,7.88,b),(a,7.884,b),.008,n=8)
    for j in range(14):
        x=r.uniform(-2.12,-1.94)
        g('原木').pole((x,7.923,.131+(-2.02-x)*.657),(x+r.uniform(0,.108),7.933,.123),r.uniform(.003,.007),.0014,5)
    items=out('破栅')
    anchor('shrine_hall','断栅',items[0],(-.53,7.952,.196))
def dry_grass():
    r=random.Random(2829)
    # 靠墙鼓起，中间铺薄层。没有在游戏可走区暗加硬碰撞。
    hubs=[(-4.441,9.426,1.08,2.1,2137),(-4.355,6.926,1.012,1.07,1150),(4.68,3.885,.939,1.896,2100),(4.724,5.53,.802,1.452,1420),(4.85,8.838,.704,1.023,1261),(-4.838,.983,.654,.938,580)]
    for i,(x,y,sx,sy,n) in enumerate(hubs):
        g,out=batch(THATCH,0,'soft')
        def ground(x,y):
            k=(5.38-abs(x))
            peak=math.exp(-((y-4.81)/1.81)**2)if x>0 else math.exp(-((y-9.3)/1.835)**2)
            return .008+(.351+.368*peak)*max(0,1-k*.65)**1.53*(.728+.152*sin(x+y*3.6)+.107*sin(y*1.26))+.008*sin(x*1.6)**2
        for j in range(int(n*1.545)):
            u,v=x+sx*r.uniform(-1,1),y+sy*r.uniform(-1,1)
            if abs(u)>5.378 or not .33<v<11.193:continue
            theta=r.uniform(-pi,pi);w=r.uniform(.073,.348);a=w*cos(theta);b=w*sin(theta)
            u0=clip(u-a,-5.416,5.416);u1=clip(u+a,-5.416,5.416);v0=clip(v-b,.22,11.22);v1=clip(v+b,.22,11.22)
            z0=ground(u0,v0);z1=ground(u1,v1)
            z=.5*(z0+z1)+r.random()**2*.027
            mat=r.choice(['草梗','稻黄','草梗','枯叶'])
            g(mat).branch([(u0,v0,z0*r.uniform(.51,1.13)),(u,v,z),(u1,v1,z1*r.uniform(.41,1.13)+r.random()**11*.125)],[.00264,.00351,.0023],3,False)
        items=out('墙脚稻秸 '+str(i+1))
        if i in (0,2):anchor('shrine_hall','西北草堆' if i==0 else '东墙草堆',items[0],(x,y,ground(x,y)))
    # 网线在木缝之间拉实，沿墙面凹处垂坠
    g=Geo()
    for s in [-1,1]:
        a=V((-5.423,.178 if s==1 else 11.33,2.897));c=a+V((.12,.146*s,-.212))
        edges=[a+V((.853,0,0)),a+V((.723,0,-.401)),a+V((.213,0,-.575)),a+V((0,0,-.682)),a+V((0,.371*s,-.674)),a+V((0,.671*s,-.229)),a+V((0,.836*s,0)),a+V((0,.117*s,0)),a+V((.15,0,0))]
        for e in edges:g.pole(c,e,.00083,.0006,4,False)
        for q in range(2,9):
            pts=[c+(e-c)*(.091*q+r.random()*.025)for e in edges]
            for u,v in zip(pts,pts[1:]):
                if r.random()>.81:continue
                g.branch([u,(u+v)*.5-V((0,0,.019)),v],[.00051]*3,3,False)
    web=g.item('积尘蛛丝','蛛丝',THATCH,0,'inlay')
    anchor('shrine_hall','蛛网',web,(-5.303,11.184,2.685))
    g=Geo()
    for k in range(68):
        x=r.uniform(-5,5);y=r.uniform(.36,10.9);a=r.uniform(0,tau)
        for j in range(r.randint(1,4)):
            u=x+cos(a)*r.uniform(.013,.124);v=y+sin(a)*r.uniform(.011,.12)
            g.spar((x,y,.0012),(u,v,.0011),r.uniform(.0012,.0035),.00075)
            x,y=u,v;a+=r.uniform(-1.3,1.5)
    g.item('朱砖龟纹','黑漆',THATCH,0,'inlay')
def build_relics():
    plaque();lamps();censer();fence();dry_grass()
    stamp('室内陈设')
