"""地表、山井、支路陈设、路牌与采药特写。"""
from atelier import *
from relics import wording
EARTH='01 · 山道和地貌'
PORCH='40 · 庙坪与盘道'
TRAIL='10 · 土径'
PLANT='11 · 采药处'
def variable(m,name,arr):
    a=m.attributes.new(name,'FLOAT','POINT')
    a.data.foreach_set('value',np.asarray(arr,'f'))
def base_land(k):
    src=surface(k)
    y,x=np.indices(src.h.shape,dtype='f')
    x=src.x0+x*src.step;y=src.y0+y*src.step
    coords=np.stack((x,y,src.h),axis=2).reshape(-1,3)
    dy,dx=np.gradient(src.h,src.step)
    stone=np.clip((np.hypot(dx,dy)-.58)/.92,0,1)
    stone=np.maximum(stone,np.clip((src.d-.2)/1.35,0,.7))
    for part,group,name,role in [(1,EARTH,'主地表','ground'),(2,'02 · 相邻地形（联看时关）','边界外延','border'),(3,'06 · 镇西接景（接镇时关）','镇西退景','town_distant')]:
        n=src.h.shape[1]
        ids=(np.arange(len(coords)).reshape(src.h.shape)[:-1,:-1])[src.kind==(1 if part==3 else part)]
        if k=='hill' and part in [1,3]:
            beyond=(coords[ids,0]+src.step*.5>TOWN[0]+1.04)&(np.abs(coords[ids,1]-TOWN[1])<9.)
            ids=ids[beyond if part==3 else ~beyond]
        if not len(ids)or part==3 and k!='hill':continue
        # 井筒穿过地表，留实孔。
        if k=='temple':
            a,b=xy('temple',58.408,8.599)
            keep=np.hypot(coords[ids,0]+.5*src.step-a,coords[ids,1]+.5*src.step-b)>.53
            ids=ids[keep]
        quads=np.stack((ids,ids+1,ids+n+1,ids+n),axis=-1)
        kept,order=np.unique(quads.ravel(),return_inverse=True)
        o=mesh(name,coords[kept],order.reshape(-1,4),'泥路与高草',group,3,role,smooth=True)
        variable(o.data,'泥迹',src.w.ravel()[kept]);variable(o.data,'石崖',stone.ravel()[kept])
        if part==1:
            if k=='temple':
                for label,u,v in [('井前小径',60,13),('门前草地',77,15),('下山口',104.5,12.5),('使者来处',102,12),('下层盘道',92,44)]:
                    anchor(k,label,o,loc(k,u,v))
            else:
                for label,u,v in [('镇口',176.5,64),('庙口',17.5,4.5),('分岔',151,60),('左下路',141,65),('右上路',151,52),('高草坳',75,26),('山腰',94,-21),('西崖',64,47),('过山脊',44,1)]:anchor(k,label,o,loc(k,u,v))
    stamp(k,'地表')
def course(g,center,lo,hi,n,mat,r,inner,outer,shift):
    x,y,h=center
    for j in range(n):
        a=shift+(j+.018)*tau/n;b=shift+(j+.978)*tau/n
        p=g(r.choice(mat))
        start=len(p.v);outRad=outer+r.uniform(-.012,.01);inRad=inner+r.uniform(-.008,.009)
        for z in [lo,hi]:
            for k in range(4):
                ang=a+(b-a)*k/3
                p.v.append((x+outRad*cos(ang),y+outRad*sin(ang),h+z+r.uniform(-.004,.005)))
            for k in reversed(range(4)):
                ang=a+(b-a)*k/3
                p.v.append((x+inRad*cos(ang),y+inRad*sin(ang),h+z+r.uniform(-.004,.005)))
        p.join(start,8,2,caps=True)
def well():
    r=random.Random(8786)
    x,y,z=loc('temple',58.408,8.599)
    group=PORCH+'/井'
    g,out=batch(group,2,'wall',.008)
    for j in range(15):
        a=.369-j*.165
        course(g,(x,y,z),a-.162,a,11,['崖石','旧石','崖石'],r,.449,.641 if j<4 else .715,j*.3066)
    course(g,(x,y,z),.365,.508,9,['旧石','旧石','崖石'],r,.408,.688,.15)
    body=out('井石错缝',(x,y,z))
    anchor('temple','石井',body[0],(x,y,z+.504))
    Geo().spin((x,y,z-1.022),[(.474,-.698),(.472,0),(.407,.001)],64).item('井水','潭水',group,2,'water')
    Geo().spin((x,y,z),[(.551,-2.037),(.551,-1.87)],36).item('井底','片岩',group,1,'wall')
    g,out=batch(group,1,'inlay',smooth=True)
    for j in range(235):
        ang=r.random()*tau;rad=r.uniform(.631,.639)
        h=r.uniform(.02,.48)
        if sin(ang*12)+cos(h*24+ang*4)<-.4:continue
        for k in range(9):
            a=ang+.028*sin(k)
            g('苔').ball((x+cos(a)*rad,y+sin(a)*rad,z+h+.009*cos(k)),(r.uniform(.001,.004),r.uniform(.002,.014),r.uniform(.001,.009)),a,5,2,.41)
    out('井口苔斑')
def southern():
    group=PORCH+'/下环古木'
    x,y,z=loc('temple',137.197,65.475)
    g,out=batch(group,1,'prop',.006)
    g('横木').box((x,y,z+.393),(.487,.435,.056))
    for a in [-1,1]:
        g('深木').box((x,y+.147*a,z+.296),(.392,.043,.129))
        for b in [-1,1]:
            u=x+.198*a;v=y+.17*b;h=at('temple',u,v)
            g('深木').spar((u,v,h-.012),(x+.166*a,y+.144*b,z+.382),.052,.052)
    obj=out('树下矮几',(x,y,z))[0]
    anchor('temple','矮几',obj,(x,y,z+.42))
    x,y,z=loc('temple',137.459,65.932)
    vase=Geo().spin((x,y,z-.005),[(.054,0),(.074,.031),(.073,.073),(.063,.095),(.024,.14),(.018,.219),(.027,.224),(.028,.235),(.013,.236),(.012,.194)],39).item('细颈白瓶','陶白',group,1,'prop',smooth=True)
    anchor('temple','白瓶',vase,(x,y,z+.233))
    x,y,z=loc('temple',136,67)
    plate=Geo().spin((x,y,z),[(.084,0),(.157,.012),(.187,.035),(.181,.042),(.116,.024),(.03,.016)],42,(.094,.012,0)).item('地上浅盘','深木',group,1,'prop',smooth=True)
    anchor('temple','浅盘',plate,(x,y,z+.03))
    x,y,z=loc('temple',136,65);origin=V((x,y,z))
    g,out=batch(group,2,'trunk',smooth=True)
    main=[(0,0,-.15),(.065,.027,.14),(-.03,.05,1.194),(-.068,.087,1.85),(-.166,.04,2.374),(.147,.139,2.973),(.104,.165,3.389)]
    g('树皮').branch([origin+V(p)for p in main],[.206,.144,.096,.075,.065,.043,.021],11)
    r=random.Random(87)
    for i in range(9):
        p=origin+V(main[3+i%3]);a=r.uniform(0,tau);ex=V((cos(a),sin(a),.6))
        q=p+ex*r.uniform(.421,.95);h=q+.47*ex+V((0,0,.248))
        g('树皮').branch([p,q,h],[.051,.032,.012],9)
        for j in range(3):
            d=h+V((r.uniform(-.34,.34),r.uniform(-.25,.25),r.uniform(.07,.34)))
            g('树皮').pole(h,d,.013,.002,6)
            if i%3==1:
                for n in range(14):g('青冈叶').leaf(d,V((r.uniform(-.103,.14),r.uniform(-.112,.14),r.uniform(-.083,.1))),.036,.021,roll=r.uniform(-.4,.6))
    obj=out('下环半枯树')[0]
    anchor('temple','枯木',obj,(x,y,z))
def signs():
    # 图 7 可读路牌在 (17,1) 旁；迎行人方向作透视修整。
    group=TRAIL+'/山口木牌'
    x,y,z=loc('hill',17.03,1.753)
    a=1.03
    rot=Euler((.02,-.043,a)).to_matrix()
    g,out=batch(group,2,'prop',.007)
    g('原木').box((x,y,z+.814),(.084,.11,1.986),rot)
    middle=V((x,y,z+1.142))+rot@V((0,-.078,0))
    g('深木').box(middle,(.403,.047,1.038),rot)
    g('横木').box(middle+rot@V((0,0,.533)),(.526,.213,.057),rot)
    for j in [-1,1]:g('原木').box(middle+rot@V((j*.176,-.029,0)),(.016,.011,.982),rot)
    body=out('十里坡木牌',(x,y,z))[0]
    anchor('hill','路牌',body,middle)
    for j,word in enumerate('十里坡'):
        locc=middle+rot@V((0,-.026,(1-j)*.282))
        wording(group,word,locc,.208,.214,rot@Matrix.Rotation(pi/2,3,'X'),'尘金','路标 · '+word,1)
def flower(geo,locc,hue,scale,r):
    x,y,z=locc;z+=scale*.006
    geo('蕊黄').ball((x,y,z),(.006*scale,.006*scale,.004*scale),n=6,m=3)
    for j in range(5):
        a=j*tau/5+r.uniform(-.18,.18)
        geo(hue).leaf((x,y,z),(.016*scale*cos(a),.016*scale*sin(a),r.uniform(.001,.01)*scale),.0053*scale,.0017*scale,.31,r.uniform(-.35,.35))
def herb(name,u,v):
    p=loc('hill',u,v)
    purple=name=='龙涎草'
    group=PLANT+'/'+name
    r=random.Random(u)
    g,out=batch(group,1,'soft',smooth=True)
    for m in range(3 if purple else 4):
        a=m*2.39;rho=r.uniform(.016,.179)
        x=p[0]+rho*cos(a);y=p[1]+rho*sin(a);z=at('hill',x,y)-.023
        h=(.497 if purple else .617)*r.uniform(.729,1.04)
        tip=V((x+.078*cos(a),y+.065*sin(a),z+h))
        g('新枝').branch([(x,y,z),(x-.021,y+.021,z+.34*h),tip],[.0067,.005,.0027],7)
        for j in range(7):
            ang=j*2.41+a
            pt=V((x,y,z)).lerp(tip,r.uniform(.24,.754))
            le=r.uniform(.094,.185)
            end=(le*cos(ang),le*sin(ang),r.uniform(-.044,.078))
            g(r.choice(['黄绿叶','青冈叶'])).leaf(pt,end,.041,.036,.255,r.uniform(-.27,.44))
            g('新禾').branch([pt,pt+V(end)*.48+V((0,0,.034)),pt+V(end)],[.0013,.001,.0003],4)
        for j in range(6 if purple else 10):
            ang=j*2.431
            if purple:
                delta=V((.044*cos(ang),.044*sin(ang),r.uniform(.008,.051)))
                g('新枝').pole(tip,tip+delta,.00136,.00085,5)
                flower(g,tip+delta,'药紫',1.58,r)
            else:
                pos=tip-V((0,0,.11*j/11));delta=V((.039*cos(ang),.038*sin(ang),.054))
                g('朱叶').leaf(pos,delta,.016,.009,.21,ang)
                flower(g,pos+delta,'朱叶',.596,r)
    objects=out(name,p)
    anchor('hill',name,objects[0],(p[0],p[1],p[2]+(.312 if purple else .469)))
def story_props(key):
    if key=='temple':well();southern()
    else:
        signs()
        from blade import dew
        dew()
        for name,(u,v) in CULTIVARS.items():herb(name,u,v)
    stamp('路标与实机物件')
