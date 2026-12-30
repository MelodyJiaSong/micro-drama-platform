"""山地树相。枝干沿分杈生长，以真实薄面小叶、卷叶和针叶束构造树冠。"""
from landscape import *
from botany import map_material,unwrap_fans,leaves_cluster,needle
WOOD='03 · 乔灌'
THICK=WOOD+'/01 · 高冠乔木'
TAIL=WOOD+'/02 · 岩缝矮林'
BROAD=WOOD+'/03 · 阔叶树'
SPEC={}
def jit(r,s):return V((r.uniform(-s,s),r.uniform(-s,s),r.uniform(-s,s)))
def vec(a,h=.0):return V((cos(a),sin(a),h))
def bend(stem,width,path,radii,n=8,times=2):
    pairs=list(zip(map(V,path),radii))
    for _ in range(times):
        nxt=[pairs[0]]
        for (v,a),(w,b) in zip(pairs,pairs[1:]):
            for t in (.241,.759):nxt.append((v.lerp(w,t),a+(b-a)*t))
        pairs=nxt+[pairs[-1]]
    stem.branch([v for v,a in pairs],[width*a for v,a in pairs],n)
def parts(buf,base,title,items,level,role):
    for key in list(buf):
        g=buf.pop(key)
        if not g.v:continue
        name=title+' · '+key
        m=bpy.data.meshes.new(name);m.from_pydata(g.v,[],g.f);m.update();m.materials.append(MAT[key])
        if hasattr(g,'foliage'):unwrap_fans(m,g.foliage)
        if key!='松针':m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=bool))
        items.append((name,m,level,role))
def scatter(items,group,label,pos,scale,rot,lean=None):
    obs=[]
    for name,m,level,role in items:
        ob=link(label+' · '+name,m,group,pos,level,role)
        ob.scale=(scale,scale,scale) if isinstance(scale,(int,float)) else scale
        ob.rotation_euler=(0,0,rot)if lean is None else (lean[0],lean[1],rot)
        obs.append(ob)
    return obs
def make_broad(index,hero=False,low=False):
    r=random.Random(19074+index);buf={};items=[]
    def g(k):return buf.setdefault(k,Geo())
    if hero:
        # 局部正Y跨过小径上空，枝下净高另测。
        line=[V(p)for p in [(.07,-.096,-.73),(.037,0,.117),(.203,.002,.66),(.07,-.022,1.54),(-.178,.176,2.32),(-.46,.61,3.04),(-.84,1.178,3.758),(-1.088,1.32,4.748),(-1.25,1.534,5.693),(-.85,1.8,6.32),(-.751,2.344,7.712)]]
        rad=[.597,.512,.406,.37,.297,.261,.219,.167,.128,.075,.027]
        bend(g('树皮'),1,line,rad,21)
        for j in range(10):
            a=j*tau/10
            path=[v+vec(a+.084*sin(k))*(rad[k]*.93) for k,v in enumerate(line[:6])]
            bend(g('树皮'),1,path,[.096,.068,.048,.042,.026,.006],8)
    else:
        line=[V((0,0,-.76))]
        for j in range(11):line.append(line[-1]+V((.119*sin(j*.84+index),.175*cos(j*.617+index),.723))+jit(r,.073))
        g('树皮').branch(line,[.318,.25,.207,.198,.176,.15,.128,.105,.085,.058,.037,.009],8)
    parts(buf,None,'主干',items,3,'trunk')
    # 末端小枝在半米空间内逐级分解，不使用几何球叶簇
    def crown(p,d,rad):
        a=atan2(d.y,d.x)
        length=r.uniform(.58,1.04)
        canopy=V((r.uniform(-.074,.074),r.uniform(-.064,.064),r.uniform(.02,.081)))
        n=4 if low else 6 if not hero else 8
        for j in range(n):
            ang=a+tau*j/n
            end=p+length*r.uniform(.49,1.)*vec(ang,r.uniform(-.43,.52))+canopy
            org=p+(end-p)*.41+V((0,0,.099))+jit(r,.043)
            g('树皮').branch([p,org,end],[rad,.009,.0027],4 if low else 5,False)
            mat='青冈叶' if r.random()>.44 else '乌青叶'
            for z in range(9 if low else 12 if not hero else 22):
                v=r.random();base=p.lerp(org,v*2) if v<.5 else org.lerp(end,(v-.5)*2)
                turn=ang+(1 if z%2 else -1)*r.uniform(.36,1.66)
                tip=vec(turn,r.uniform(-.557,.25))*r.uniform(.104,.258)
                if low:tip*=1.716
                if not hero and not low:tip*=1.28
                w=tip.length*r.uniform(.225,.436)
                k=mat if r.random()>.12 else '黄绿叶'
                if hero:leaves_cluster(base,tip,r.uniform(-1.69,1.39),g('实纹青冈'),r)
                else:
                    aside=vec(turn+pi/2,r.uniform(-.56,.56))*w*.692;center=base+.53*tip
                    g(k).add([base,center-aside-tip*.183,base+tip*.79-aside*.57,base+tip,base+tip*.82+aside*.534,center+aside-tip*.204],[(0,1,2,3),(0,3,4,5)])
    def fork(p,d,rad,depth):
        a=atan2(d.y,d.x)
        q=p+.48*d+jit(r,.113)
        end=p+d+V((0,0,.273))+jit(r,.157)
        if hero and rad>.029:bend(g('树皮'),rad,[p,q,end],[1,.77,.436],9,1)
        else:g('树皮').branch([p,q,end],[rad,rad*.77,rad*.436],7 if rad>.055 else 5)
        if depth==0:
            crown(end,d,.013)
            if not low and r.random()>.67:crown(q,d,.016)
        else:
            n=3 if (depth>=2 or hero)else 2
            for i in range(n):
                angle=a+(i-(n-1)/2)*1.09+r.uniform(-.39,.39)
                v=vec(angle,r.uniform(-.27,.81))*d.length*r.uniform(.448,.73)
                fork(q if i==1 and r.random()>.38 else end,v,rad*.56,depth-1)
    initial=6 if hero else 7
    for j in range(10 if not low else 8):
        a=2.3965*j+index*.93
        p=line[min(len(line)-2,initial+j//2)]
        fork(p,vec(a,r.uniform(-.217,.729))*r.uniform(1.387,2.36),r.uniform(.065,.13),2 if hero and j<6 else 1)
    if hero:
        fork(line[5],V((-1.12,2.664,.984)),.171,2)
        fork(line[6],V((1.67,2.22,.59)),.164,2)
        fork(line[4],V((.347,-2.675,2.861)),.122,1)
    parts(buf,None,'层枝',items,1 if not low else 2,'canopy')
    return items
def make_pine(index,low=False):
    r=random.Random(446+index)
    buf={};parts_list=[]
    def g(k):return buf.setdefault(k,Geo())
    lean=r.uniform(-.095,.095)
    path=[V((0,0,-.412))]
    for j in range(14):
        path.append(path[-1]+V((lean+sin(j*.818)*.074,cos(index+j*.71)*.082,.557))+jit(r,.055))
        if j<=4:path[-1]=V((.27*path[-1].x,.27*path[-1].y,path[-1].z))
    g('树皮').branch(path,[.206*(1-j/15)**.85+.002 for j in range(15)],8 if low else 13)
    parts(buf,None,'松干',parts_list,3,'trunk')
    for j in range(18 if not low else 15):
        a=j*2.39+index*.847
        t=6+int(8*j/(18 if not low else 15))
        d=r.uniform(1.686,2.69)*((15-t)/9)**.612
        start=path[t]
        joint=start+vec(a,.003)*d*.423+V((0,0,-.182))+jit(r,.071)
        end=joint+vec(a-.13,r.uniform(.184,.493))*d*.529+jit(r,.198)
        g('树皮').branch([start,joint,end],[.053,.031,.012],6 if not low else 4)
        for k in range(4 if low else 8):
            ang=a+2.417*k
            p=joint.lerp(end,.39+r.random()*.61)
            delta=vec(ang,r.uniform(.28,.87))*r.uniform(.22,.695)
            tip=p+delta
            g('树皮').pole(p,tip,.015,.003,4,False)
            mat=g(r.choice(['松针','松针','乌青叶']))
            n=10 if low else 24
            for m in range(n):
                angle=ang+2.3941*m
                delta=vec(angle,r.uniform(-.534,.956))*r.uniform(.113,.409)
                head=tip+jit(r,.026)
                mid=head+delta*.334
                side=vec(angle+pi/2,r.uniform(-1.07,1.03))*r.uniform(.043,.126)
                # 一丛窄叶束的实体扇，中心支撑，不用面向摄影机的贴片
                if low:
                    needle(head,delta*1.458,r.uniform(-pi,pi),g('实纹松梢'),r)
                else:
                    needle(head,delta*1.255,r.uniform(-pi,pi),g('实纹松梢'),r)
    parts(buf,None,'丛针',parts_list,2,'canopy')
    return parts_list
def oak_roots(p,group):
    """两道板根从土内接青冈树干，转折后渐浅。径面保持原高程。"""
    x,y,z=p
    field=surface('hill')
    r=random.Random(53634)
    g=Geo()
    for j in range(14):
        a=tau*(j+.17)/14
        length=r.uniform(1.219,1.967)
        gain=r.uniform(.81,1.12)
        if j in (2,3):
            length=1.957 if j==2 else 1.868
            gain=1.097
        path=[];width=[]
        for step in range(25):
            v=step/24;d=.134+length*v
            theta=a+.157*sin(v*5.88+j*3.418)+.044*sin(v*16.1+j)
            along=d*sin(theta);across=d*cos(theta)
            if j in (2,3):
                along=d*(.965 if j==3 else .891)
                across=(.018+.369*exp(-2.65*along)-.036*sin(along*7.84) if j==3 else
                        .688*(1-exp(-2.91*along))+.083*sin(5.52*along+.415))
            u=x+across;w=y+along
            height=field.sample(u,w)
            h=(.892*exp(-4.85*(d-.131))-.065*v**2+.009*sin(v*13+j))*gain
            path.append(V((u,w,height+h)))
            width.append((.209*exp(-1.58*d)+.023*(1.-v)+.009)*(1+.071*sin(d*10+j))*gain)
        # 把第一截埋入主干，消除开口。各段沿相邻切线转动，不让粗根出现平切面。
        path[0]=V((x+.134,y,z+1.097))
        g.branch(path,width,18)
        for k in (1,2,3,4):
            pts=[];rads=[]
            for i in range(18):
                angle=k*1.89+.381*sin(.31*i)
                direction=(path[i+1]-path[max(i-1,0)]).normalized()
                side=direction.cross(V((0,0,1))).normalized()
                lift=side.cross(direction)
                pts.append(path[i]+(side*cos(angle)+lift*sin(angle))*width[i]*.946)
                rads.append((.189-.0071*i)*width[i])
            g.branch(pts,rads,7)
        for start in (8,11,15):
            tip=path[start];pts=[tip];rad=[width[start]*.531]
            cur=(path[start+1]-path[start]).normalized()
            turn=(1 if r.random()>.5 else -1)*r.uniform(.34,.96)
            for k in range(1,12):
                angle=atan2(cur.y,cur.x)+turn+.27*sin(k*.86+j)
                u=pts[-1].x+.044*cos(angle);w=pts[-1].y+.044*sin(angle)
                pts.append(V((u,w,field.sample(u,w)+.069*exp(-k*.46)-.00293*k)))
                rad.append(rad[0]*(1-.081*k))
            g.branch(pts,rad,9)
    g.item('岔口青冈 · 盘根','树皮',group,1,'roots',smooth=True)
def roots(site,p,radius,group,r):
    if site=='hill':
        oak_roots(p,group)
        # 保留远林采样序列。
        for _ in range(26):r.random()
        return
    surf=surface(site);x,y,z=p
    g=Geo()
    for j in range(13):
        a=tau*j/13+r.uniform(-.14,.14)
        length=radius*r.uniform(1.29,4.213)
        q=[];rad=[]
        for k in range(8):
            v=vec(a+sin(k*.78)*.229)*(radius*.64+length*(k/7))
            px=x+v.x;py=y+v.y
            h=surf.sample(px,py)
            q.append((px,py,h+radius*(.97*exp(-1.53*k)-.133*k/7)))
            rad.append(radius*(.28*(1.-k/7)**1.8+.027))
        g.branch(q,rad,7)
    g.item('地表根','树皮',group,1,'roots',smooth=True)
def trees(site):
    map_material('pine_tree_01','实纹松梢','344b2a',(1.02,1.13,.87),.24)
    if site=='hill':map_material('tree_small_02','实纹青冈','344c2d',(.78,1.036,.751),.25)
    r=random.Random(65591)
    surf=surface(site)
    if site=='hill':
        tree=make_broad(101,hero=True)
        x,y,z=loc(site,*OLD_OAK)
        obs=scatter(tree,BROAD,'岔口青冈',(x,y,z),1,-.36)
        anchor(site,'岔口老树',obs[0],(x,y,z))
        roots(site,(x,y,z),.51,BROAD,r)
    else:
        pines=[make_pine(n)for n in range(5)]
        for j,p in enumerate(PINES):
            x,y,z=loc(site,*p)
            scale=r.uniform(.673,1.105)
            if j==11:scale=.782
            trees=scatter(pines[j%5],THICK,'疏松%02d'%(j+1),(x,y,z),scale,r.uniform(0,tau))
            roots(site,(x,y,z),.141,THICK,r)
            if p in [(74,25),(94,9),(63,3)]:anchor(site,{(74,25):'崖边松',(94,9):'东松',(63,3):'井后松'}[p],trees[0],(x,y,z))
    stamp('近景树')
    regular=[make_broad(211+i,low=True)for i in range(6)]+[make_pine(8+i,low=True)for i in range(5)]
    # 隔沟看得到庙下层回环的外沿。两个工程采用同一批有根乔木，随接景层一并开关。
    bridge=random.Random(8103)
    off=stage_offset()if site=='temple'else (0.,0.,0.)
    for j in range(206):
        x=bridge.uniform(-32.676,-29.5)-off[0]
        y=bridge.uniform(-35.2,-18.85)-off[1]
        z=surf.sample(x,y)
        turn=bridge.uniform(0,tau)
        size=bridge.uniform(.317,.946)
        # 移除低处枝冠穿过上盘道的树和净距不足五厘米者；两工程同步。
        if j in {26,33,46,66,77,101,102,113,125,126,135,146}:continue
        if surf.sample(x,y,'d')<.786 or z+off[2]<1.34 or z+off[2]>7.4:continue
        if (site=='temple')!=surf.owner(x,y):continue
        group=THICK if site=='temple'else'02 · 相邻地形（联看时关）'
        obs=scatter(regular[j%11],group,'隔沟松林%03d'%j,(x,y,z-.155),size,turn)
        if site=='hill':
            for item in obs:item['功能']='border_plant'
        elif z+off[2]+size*8.55>8.16:
            # 陡坡高冠不能伸入上层步行带
            for item in obs:
                item.scale.x*=.701;item.scale.y*=.701
        if site=='hill' and z+size*8.55>8.16:
            for item in obs:
                item.scale.x*=.701;item.scale.y*=.701
    if site=='hill':
        rr=random.Random(4334)
        for j,(x,y,size) in enumerate([(61.39,-22.196,1.2),(61.71,-28.528,1.466),(63.547,-22.352,1.065),(64.622,-26.972,.814),(66.13,-21.467,1.117),(67.41,-24.901,.86),(68.09,-25.06,.937),(68.49,-18.92,.874),(68.711,-20.337,1.213),(70.627,-24.623,1.035),(70.155,-25.335,.75),(64.557,-20.43,1.16),(55.238,-29.313,1.06)]):
            z=surf.sample(x,y)
            group='06 · 镇西接景（接镇时关）'if x>TOWN[0] else BROAD
            if x<TOWN[0] and surf.sample(x,y,'d')<.66:continue
            obs=scatter(regular[j%6],group,'山口杂木%02d'%j,(x,y,z-.102),size,rr.uniform(0,tau))
            if x>TOWN[0]:
                for o in obs:o['功能']='town_distant'
    for number in range(1270 if site=='temple' else 2060):
        x=r.uniform(surf.x0,surf.x0+surf.step*(surf.shape[1]-1))
        y=r.uniform(surf.y0,surf.y0+surf.step*(surf.shape[0]-1))
        d=surf.sample(x,y,'d')
        if not surf.owner(x,y) or d<1.05 or d>9.3:continue
        if site=='hill' and x>TOWN[0] and abs(y-TOWN[1])<9:continue
        if site=='temple' and (abs(x)<17.7 and -24<y<14.2):continue
        if site=='hill'and (17<x<59 and -35<y<-12 or x<-57 and 17<y<26):continue
        if site=='hill' and x>0 and y<0 and r.random()>.525:continue
        if site=='temple'and y<0 and r.random()>.32:continue
        if site=='temple'and (x>44 and -52<y<-36 or y<0 and x<6 and y>-17):continue
        if site=='hill'and (x>27 and -37<y<-22 or -31<x<-21 and -17<y<-9):continue
        z=surf.sample(x,y)
        if max(abs(surf.sample(x+a,y+b)-z) for a,b in ((.53,0),(0,.53)))>1.54:continue
        sa=r.uniform(.49,1.43)
        if site=='temple':sa*=.872
        if d<1.42:sa=min(.68,sa)
        # 崖底树枝不穿入上方窄路。保留两层表面间净空。
        if d<5.2 and z<max(surf.sample(x+u,y+v) for u,v in [(2,0),(-2,0),(0,2),(0,-2),(3,3),(-3,3),(3,-3),(-3,-3)])-1.48:continue
        obj=scatter(r.choice(regular),THICK,'次生林',(x,y,z-.105),(sa,sa*r.uniform(.792,1.186),sa*r.uniform(.84,1.197)),r.random()*tau,(r.uniform(-.103,.112),r.uniform(-.105,.086)))
    # 两侧高处的青冈群。离开可达边缘后才下树，不在表演区塞树干。
    if site=='hill':
        more=[make_broad(734+j,low=False)for j in range(4)]
        region=random.Random(3199)
        accepted=[]
        for cx,cy,spanX,spanY,number in [(37.9,-13.84,4.8,2.81,67),(48.7,-14.4,2.87,2.126,73),
               (55.657,-17.461,6.3,2.38,107),(61.57,-20.22,2.31,3.42,65),
               (56.351,-31.078,4.731,3.13,63),(41.6,-29.66,4.5,1.93,59),
               (35.03,-38.22,6.661,4.06,57),(30.13,-9.864,6.28,5.74,39)]:
            for j in range(number):
                x=cx+spanX*region.uniform(-1,1);y=cy+spanY*region.uniform(-1,1)
                if not surf.owner(x,y)or surf.sample(x,y,'d')<1.18 or x>TOWN[0]-.38:continue
                if min((math.hypot(a-x,b-y)for a,b in accepted),default=4)<1.897:continue
                z=surf.sample(x,y)
                if max(abs(z-surf.sample(x+u,y+v))for u,v in ((.355,0),(-.355,0),(0,.355),(0,-.355)))>.881:continue
                # 崖下树木要离开上层路。高处向外扑枝，分成两种冠幅。
                if y<-26 and y>-30.2 and 42<x<54:continue
                if y<-26 and surf.sample(x,y,'d')<2.253:continue
                total=region.uniform(.58,.936)if y>-20 else region.uniform(.944,1.353)
                tree=region.choice(more)
                scales=(total*region.uniform(.718,1.032),total*.933,total)
                rot=region.uniform(0,tau);lean=region.uniform(-.162,.162),region.uniform(-.143,.129)
                # 以 m03 的实测树号筛去低坡沿上层伸枝的五棵，保持后续树群的坐标与冠幅。
                if len(accepted)not in (8,13,17,21,25):
                    scatter(tree,BROAD,'青冈高冠%02d'%len(accepted),(x,y,z-.101),scales,rot,lean)
                accepted.append((x,y))
        stamp('候选近冠',len(accepted),'避让上层路',5)
    stamp('远近林分',len(col(THICK).objects))
