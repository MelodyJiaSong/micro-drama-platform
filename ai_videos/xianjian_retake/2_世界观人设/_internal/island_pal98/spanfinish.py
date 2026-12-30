"""莲池长桥。保留每个接缝中心、墩脚和榫位，整桥重做潮痕、植被与石雕。"""
import sys,os,random,math
sys.path.insert(0,os.path.dirname(__file__))
from gorge import *
from niche import sculpture,cam
from math import pi,tau,sin,cos
from distant import repair
from supports import surface
def pads(s):
    mats=[make_foliage('莲叶'+str(i),t)for i,t in enumerate([
        ['111F14','233F1E','576824','879443'],['1F210E','374B27','567143','9A9348'],['10231B','294132','4C623D','788C4C'],['17251E','325022','668036','929C58']])]
    white=[make_foliage('莲花'+str(i),t)for i,t in enumerate([
        ['887663','DECFBB','F3E5DA','FFF5F5'],['BE7869','DEBBAC','E6D5CB','FFFAEA'],['C19F71','D6C991','F8EDD7','FFFFF3']])]
    r=random.Random(28881);u=r.uniform
    ribs=finish('叶脉',['354C1A','606C31','82943A','B9BE78'],13,312,.0003,(.4,.63))
    drops=finish('清晨水滴',['274B36','517441','96B784','DEF3CC'],63,273,.00007,(.054,.206),coat=.61)
    sr=next(n for n in drops.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    sr.inputs['Transmission Weight'].default_value=.81;sr.inputs['IOR'].default_value=1.333
    leaves=0;flowers=0;close=0
    for part in ('stonegate.bridge','lotus.nymphaea'):
        W=Work(getcol(s,part),part)
        for o in list(objects(s,part)):
            name=title(o)
            if name=='莲瓣':
                put(o,r.choice(white))
                for f in o.data.polygons:f.use_smooth=True
                if len(o.data.polygons)<110 and not any(f.type=='SUBSURF'for f in o.modifiers):
                    md=o.modifiers.new('莲瓣脉曲','SUBSURF');md.levels=1;md.render_levels=2
                flowers+=1
                continue
            if name not in ('荷叶','浮叶'):continue
            corners=world(o)
            lo,hi=[[op(a[j] for a in corners)for j in range(3)]for op in (min,max)]
            mid=V(tuple((a+b)*.5 for a,b in zip(lo,hi)))
            if not (.041<hi[0]-lo[0]<1.9 and .041<hi[1]-lo[1]<1.9):continue
            base=V((mid.x,mid.y,min(-.352,mid.z+.006)))
            mat=r.choice(mats)
            hero=-11.1<mid.x<9.2 and -35.9<mid.y<-12.4
            n=65 if hero else 35
            a=u(0,tau);ph=u(0,tau);rr=(hi[0]-lo[0]+hi[1]-lo[1])*.25*u(.928,1.128);squash=u(.856,1.108)
            gap=u(.162,.442);fold=u(.013,.036);ev=u(.002,.012)
            def at(j,t):
                theta=a+(tau-gap)*j/n
                ripple=sin(theta*3+ph)*.071+sin(theta*7-ph)*.035+.013*cos(15*theta-3*ph)
                rad=rr*t*(1+ripple)
                z=ev*(t**1.6)+fold*t**4*(.663+.511*cos(5*theta+ph)+.209*sin(9*theta+ph))+.0021*cos(14*theta)*t
                return base+V((rad*cos(theta),rad*squash*sin(theta),z))
            vv=[base];ff=[]
            bands=(.105,.241,.462,.714,.873,.948,.989,1.) if hero else(.206,.511,.787,.952,1.)
            for k,t in enumerate(bands):
                for j in range(n+1):
                    idx=len(vv);vv.append(at(j,t))
                    if j:ff.append((0,idx-1,idx)if not k else(idx-n-2,idx-1,idx,idx-n-1))
            o.modifiers.clear();o.matrix_world=Matrix.Translation(base)
            replace(o,[v-base for v in vv],ff,mat,True)
            md=o.modifiers.new('叶缘','SOLIDIFY');md.thickness=.0021;md.offset=-1
            leaves+=1
            if hero:
                close+=1
                # 向外细分的叶脉沿卷缘起伏。用同一个批次保存，避免数千个独立对象。
                bl=[];faces=[]
                for i in range(1,n,5):
                    for k,t in enumerate((.064,.237,.461,.716,.842,.958)):
                        p=at(i,t)-base;side=(at(i+1,t)-at(i-1,t)).normalized()*.00136*(1-t*.78)
                        p.z+=.00069
                        j=len(bl);bl+=[p-side,p+side]
                        if k:faces.append((j-2,j,j+1,j-1))
                rb=W.mesh('贴水睡莲 · 主脉',bl,faces,ribs,True);rb.location=base
                if r.random()<.31:
                    for i in range(r.randrange(1,5)):
                        p=at(r.randrange(1,n-1),r.choice(bands[:-1]));size=u(.00146,.0059)
                        W.ell('气泡 · 珠露',p,(size,size,size*.68),drops,n=11,l=7)
    print('睡莲',leaves,close,flowers,flush=True)
    assert leaves>500 and close>9
    return dict(叶=leaves,近叶=close,花瓣=flowers)
def paving(s):
    gray=[finish('长桥 · 湿板'+str(i),t,2.33,174,.0022,(.212,.509),(1.01,1.33,2.17),moss='3A4935',damp=True)for i,t in enumerate([
        ['262D30','515650','969486','B2B5AA'],['232B2B','454B4A','858578','B7AFA0'],['2B2F2A','53594D','888981','ABAC9D'],['222525','4B514F','8B8B7F','ADADA0']])]
    moss=[finish('长桥 · 地衣'+str(i),t,3.5,173,.0037,(.315,.615),(1.27,1.23,2.14),moss='52612D',damp=True)for i,t in enumerate([
        ['101E1D','27352C','596049','839171'],['161D1A','2F3332','414D3E','777466'],['202120','34392F','585A46','99947D']])]
    granite=[finish('长桥 · 栏板'+str(i),t,2.93,260,.0028,(.43,.657),(1.17,1.41,1),moss='4C6032') for i,t in enumerate([
        ['393E3D','76756C','ABABA0','D6CEB5'],['2B3331','6B6C64','A6A99D','BEBEAB'],['454A44','898A7D','B3B0A3','DCD9C9']])]
    r=random.Random(110935);rows=[]
    W=Work(getcol(s,'lotus.design'),'lotus.design')
    for o in list(s.objects):
        if o.type!='MESH' or o.get('part')not in ('stonegate.bridge','lotus.span','lotus.landing','lotus.design'):continue
        n=title(o)
        if n in ('桥身续石','桥面整石','石埠面'):
            put(o,r.choice(gray))
            if n!='石埠面':
                corners=world(o)
                a,b=([op(e[j]for e in corners)for j in range(3)]for op in (min,max))
                rows.append([a,b,o.name])
        if n in ('莲苞柱头','石栏望柱','莲苞托','云栏','栏望柱','桥墩压顶','莲苞压线','复瓣式如意纹 · 勾云'):
            put(o,r.choice(granite))
        if n.startswith(('桥墩错缝','洞天岸基','岸边土层')):put(o,r.choice(moss))
    rows.sort(key=lambda p:p[0][1])
    for (_,a,_),(b,_,_)in zip(rows,rows[1:]):
        if abs(a[1]-b[1])>.061:continue
        y=(a[1]+b[1])*.5;z=a[2]
        # 磨耗处和砌缝的底色都在踏面及其下方。
        W.box('桥面阴刻 · 湿缝',((a[0]+b[0])*.5,y,z-.0058),(a[0]-b[0]-.004,.014,.011),r.choice(moss),.001)
        for side in (-1,1):
            low=3.54+side*r.uniform(.983,1.229)
            for k in range(4):
                dx=r.uniform(-.127,.127)
                W.ell('桥面阴刻 · 碎苔',(low+dx,y+r.uniform(-.026,.026),z-.0008),(r.uniform(.009,.036),r.uniform(.002,.019),r.uniform(.001,.0028)),r.choice(moss),n=10,l=6)
    print('长桥整石',len(rows),flush=True)
    return rows
def trees(s,m):
    stock=finish('岸上桃木',['170D0B','281F17','524132','877465'],1.82,162,.0026,(.51,.736),(1.72,1.91,.398),moss='535E33')
    pieces=[]
    for key,names in [('forest.garden',('山桃',)),('outside.bank',('岸林','林岸远景'))]:
        for o in objects(s,key):
            if not title(o) in names:continue
            pieces+=repair(o,stock,-10000)
    print('岸树连理',len(pieces),flush=True)
    m['岸树接缝']=pieces
def setlights(s):
    # 天空将阴影提成青灰。压低硬影，水面的反射仍由同一片天空形成。
    for o in s.objects:
        if o.type=='LIGHT'and o.data.type=='SUN':
            o.data.angle=max(o.data.angle,.303);o.data.energy*=.754
    s.view_settings.exposure+=.426
    col=getcol(s,'lotus.span')
    area(s,col,'溪面漫反射',(-4.26,-23.5,6.41),(3.6,-25,.4),(22.7,7.61),1270,(.81,.932,1))
    area(s,col,'庭前漫反射',(4.88,-14.58,6.691),(2.9,-9.57,1.12),(8.66,9.38),612,(1,.946,.838))
def angle(s,m):
    for n,eye,target,lens in [
       ('courtyard_side',(-7.35,-14.47,1.65),(1.65,-7.988,1.25),24),
       ('stonepair_wide',(3.59,-16.092,1.76),(3.57,-10.18,1.096),24.57),
       ('stonepair_side',(3.172,-13.752,1.43),(1.84,-10.361,1.11),31.47),
       ('lotusclose_side',(-5.156,-29.83,.272),(3.54,-29.9,.42),31.6),
       ('lotusclose_reverse',(6.972,-26.56,.102),(3.11,-34.47,.382),31.5),
       ('lotusclose_wide',(-6.546,-34.025,1.421),(1.622,-18.57,.803),24.74),
       ('bridgeback_reverse',(3.58,-45.61,1.692),(3.024,-23.98,1.097),30.54)]:
        camera(s,m,n,eye,target,lens)
    camera(s,m,'lotusclose_plan',(-.044,-25.56,64),(-.044,-25.56,0),32,12.98)
    camera(s,m,'lotuslake_plan',(3.54,-26.25,64),(3.54,-26.25,0),32,71.86)
    cam(s,m,'course_pair',(2.144,-12.464,1.421),(1.836,-10.345,1.421),57,like='stonepair_front')
    cam(s,m,'course_pier',(-3.587,-23.789,.194),(2.101,-21.339,-.162),42,like='lotusclose_front')
    cam(s,m,'course_step',(3.951,-24.279,1.346),(3.615,-23.073,.026),37,like='lotuslake_front')
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        sculpture(s,m,{'stonegate','lotus'})
        assert len(m['造像细节'])==4
        m['长桥踏石']=paving(s)
        m['睡莲']=pads(s)
        trees(s,m);ridges(s,{})
        setlights(s);angle(s,m)
        persist(folder,k,s,m)
