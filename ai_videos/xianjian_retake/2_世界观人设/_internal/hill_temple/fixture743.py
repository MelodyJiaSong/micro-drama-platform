"""在保留原件的前提下为山神庙补西墙木件，细化真实近景。全部操作在副本上。"""
import sys, shutil, datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
from walkcheck import sha, bbox, check
from finish import unwrap, simple
from sash730 import recess, texture_check
from math import atan
D=HERE/'m11'
E=HERE/'evidence/resume743'
AREA='shrine_hall'
POINT='西墙矮方木件'
PREV='dc60d9b1083904358bb6e6340d70d9add6a282875decfbe9aed7d690c8c4b329'
def spline(a,steps=5):
    pts=list(map(V,a))
    out=[]
    for i in range(len(pts)-1):
        p,r=pts[i],pts[i+1]
        b,c=pts[max(i-1,0)],pts[min(i+2,len(pts)-1)]
        for j in range(steps):
            t=j/steps
            out.append(tuple(.5*(2*p+(r-b)*t+(2*b-5*p+4*r-c)*t**2+(3*p-b-3*r+c)*t**3)))
    return out+[tuple(pts[-1])]
def sweep(g,curve,n=10,sub=5):
    vals=spline(curve,sub)
    g.branch([q[:3]for q in vals],[q[3]for q in vals],n)
def carve(ob,selector):
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    raw=[a for a in bm.verts if selector(a.index,a.co)]
    assert raw,ob.name
    changed=len(raw)
    bmesh.ops.delete(bm,geom=raw,context='VERTS')
    bm.normal_update()
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return changed
def item(g,name,mat,group,lod=1,role='prop',bevel=0,smooth=False,origin=None):
    ob=g.item(name,mat,group,lod,role,bevel,smooth,origin)
    if 'PBR/米'in MAT[mat]:unwrap(ob.data,MAT[mat]['PBR/纹理轴'])
    return ob
def surface(x,y):
    hits=[]
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or ob.get('功能')!='floor' or '朱砖'not in ob.name:continue
        local=ob.matrix_world.inverted()@V((x,y,.04))
        hit,q,_,_=ob.ray_cast(local,V((0,0,-1)),distance=.08)
        if hit:hits.append(((ob.matrix_world@q).z,ob.name))
    assert hits,(x,y)
    return max(hits)
def stand(state,layout,anchors):
    x,y=-5.092,6.159
    rot=rotation(-.065)
    def p(a,b,c):return V((x,y,0))+rot@V((a,b,c))
    group=bpy.data.objects['横倒残灯 · 稻黄'].users_collection[0]
    z=.225
    g=Geo()
    for side in (-1,1):
        g.box(p(side*.0879,0,z-.018),(.174,.393,.036),rot)
    top=item(g,POINT+' · 双拼板','顺木',group,2,bevel=.0048,origin=(x,y,0))
    top['实机']='S12 地图019。倒灯与断栅间可见平顶、矮足，未证明用途。'
    top['定位依据']='实机 (38,6) 不通行。四周可走格、灯与折栏的先后关系共同约束。'
    g=Geo();rim=Geo();studs=Geo();legs=[]
    for s in [-1,1]:
        g.box(p(.129*s,0,.174),(.022,.32,.066),rot)
        rim.box(p(0,.150*s,.174),(.268,.026,.066),rot)
        g.box(p(.138*s,0,.078),(.017,.316,.019),rot)
        for t in (-1,1):
            foot=p(.138*s,.158*t,0)
            foot.z=surface(foot.x,foot.y)[0]-.00035
            legs.append(list(foot))
            g.box(p(.138*s,.158*t,(.208+foot.z)/2),(.041,.044,.208-foot.z),rot)
            studs.pole(p(.138*s,.158*t,.221),p(.138*s,.158*t,.2255),.005,n=11)
            studs.pole(p(.138*s,.171*t,.174),p(.138*s,.181*t,.174),.004,n=10)
    item(g,POINT+' · 方足与横撑','深木',group,2,bevel=.003,origin=(x,y,0))
    item(rim,POINT+' · 牙条','横木',group,1,bevel=.0028,origin=(x,y,0))
    item(studs,POINT+' · 木销','黄褐木',group,0,'inlay',.0006,origin=(x,y,0))
    pos=[x,y,z]
    layout[AREA]['anchors'][POINT]=[top.name,*pos]
    anchors[AREA][POINT]=dict(object=top.name,anchor=pos,gap_m=0.)
    grid=load_grid(AREA);assert [38,6]in grid['blocked']
    assert all(list(t) in grid['seen'] for t in [(38,5),(39,6),(38,8)])
    state['wood']=dict(object=top.name,at=pos,size=[.3498,.393,.225],supports=legs,
          game=[38,6],reason='实机西侧矮小方木件紧邻墙脚，短脚承托，落在横倒灯笼和折栏之间。外观据画面。尺寸、木销、接榫及板缝为复原设计。')
def handles(state):
    h=bpy.data.objects['三足香炉 · 铜锈']
    gp=h.users_collection[0]
    assert len(h.data.vertices)==1348
    assert (h.location-V((-.301,3.47,0))).length<.0001
    # 保持双耳在炉肩及耳端的铸点，重制中间弧线。
    assert all(.34<v.co.z<.65 and abs(v.co.x)>.17 for v in list(h.data.vertices)[1152:])
    assert carve(h,lambda i,q:i>=1152)==196
    points=[(.208,.38,.023),(.235,.404,.028),(.257,.441,.023),(.271,.49,.019),(.279,.545,.0195),(.295,.572,.020),(.318,.579,.018),(.334,.571,.016),(.339,.555,.012)]
    g=Geo();trim=Geo()
    for side in [-1,1]:
        curve=[(float(h.location.x)+side*x,float(h.location.y),z,r) for x,z,r in points]
        sweep(g,curve,20,6)
        trim.ball((float(h.location.x)+side*.215,float(h.location.y),.381),(.032,.04,.044),n=28)
    a=item(g,'三足香炉 · 旋铸双耳','铜锈',gp,2,smooth=True,origin=tuple(h.location))
    item(trim,'三足香炉 · 铸接','青铜',gp,1,smooth=True,origin=tuple(h.location))
    state['handles']=dict(part=a.name,ringsPerSide=49,spokes=20,oldRings=7,oldSpokes=14)
def tablets(state):
    ob=bpy.data.objects['三层龛架与双牌位 · 尘金']
    gp=ob.users_collection[0]
    assert len(ob.data.vertices)==80
    # 匾字独立保留，左右小牌不臆造姓名。在旧金面刻卷云、花心和双道细边。
    assert all(1.34<q.co.z<1.61 and 11.096<q.co.y<11.11 for q in ob.data.vertices)
    bpy.data.objects.remove(ob,do_unlink=True)
    curls=Geo();frame=Geo();dark=Geo()
    for s in [-1,1]:
        x=-.94+.925*s
        for d in [-1,1]:
            frame.box((x+.072*d,11.11,1.49),(.008,.016,.368))
            frame.box((x,11.11,1.49+.184*d),(.152,.016,.009))
            frame.box((x+.031*d,11.102,1.483),(.0028,.006,.315))
            dark.box((x+.082*d,11.13,1.711),(.012,.082,.041))
        for j in range(3):
            z=1.395+j*.087
            for n in range(6):
                t=n*tau/6
                curls.ball((x+.015*sin(t),11.100,z+.019*cos(t)),(.006,.0028,.010),Euler((0,t,0)),n=12)
            curls.ball((x,11.099,z),(.006,.004,.006),n=12)
        for d in [-1,1]:
            sweep(curls,[(x+d*u,11.10,1.483+h,.0016)for u,h in [(0,-.148),(.015,-.126),(.024,-.088),(.014,-.057),(.002,-.043),(.023,-.023),(.026,0),(.013,.036),(.004,.044),(.022,.069),(.022,.099),(.017,.117),(0,.148)]],7,3)
        frame.box((x,11.143,1.732),(.182,.088,.024))
        for t in [-1,1]:
            dark.spar((x+t*.103,11.145,1.713),(x,11.145,1.782),.022,.082)
        dark.box((x,11.15,1.268),(.23,.151,.039))
    item(frame,'木牌细框','黄褐木',gp,1,bevel=.0012)
    item(dark,'双牌托座与山尖','深木',gp,1,bevel=.002)
    g=item(curls,'褪金卷草花心纹','尘金',gp,0,'inlay',smooth=True)
    state['tablets']=dict(count=2,pattern=g.name,notes='原像素不足以辨认小木牌刻纹，不补人名。倒匾原有独立四字保留。')
def effigy(state,layout):
    src=bpy.data.objects['红衣陶塑 · 红陶']
    gp=src.users_collection[0]
    origin=tuple(src.location)
    def p(u,v,w):return tuple(src.location+V((u,v,w)))
    for n in ['红衣陶塑 · 碗','红衣陶塑 · 黑漆']:
        ob=bpy.data.objects[n]
        assert ob.users_collection[0]==gp
        bpy.data.objects.remove(ob,do_unlink=True)
    # 保留烛托、红冠、原有的衣冠主体及半跏小像轮廓，重新捏制面相与手部。
    clays={'素胎面彩':('7e5341','dcaf82',38,.83,.00053),
           '乌褐描髹':('180f0b','4a332a',39,.79,.00035),
           '须发灰棕':('3f3025','886c54',24,.78,.00043),
           '瓦红剥彩':('581c12','b45433',37,.82,.00084),
           '褐釉衣缘':('361913','7a3f28',33,.79,.00042)}
    for name,(a,b,f,r,w)in clays.items():
        assert name not in MAT
        simple(name,a,b,f,r,0,w)
    src.data.materials[0]=MAT['瓦红剥彩']
    coat=bpy.data.objects['红衣陶塑 · 褐陶']
    coat.data.materials[0]=MAT['褐釉衣缘']
    # 减少原袖口与衣身交叠的锐边，重新收拢袖边。
    assert len(coat.data.vertices)==516
    # 深色衣领的三环、每侧袖口的两圈和衣摆细折按联通块区分。
    bm=bmesh.new();bm.from_mesh(coat.data)
    candidates=set(bm.verts)
    removed=0
    while candidates:
        v=candidates.pop();s={v};queue=[v]
        while queue:
            t=queue.pop()
            for e in t.link_edges:
                q=e.other_vert(t)
                if q in candidates:s.add(q);candidates.remove(q);queue.append(q)
        if len(s)==36 and max(t.co.z for t in s)<.28:
            bmesh.ops.delete(bm,geom=list(s),context='VERTS')
            removed+=1
    assert removed==2,removed
    bm.normal_update();bm.to_mesh(coat.data);bm.free();coat.data.update()
    flesh=Geo();ink=Geo();ash=Geo();rufous=Geo();seam=Geo();gilt=Geo()
    def stroke(g,row,ns=9,rate=5):
        sweep(g,[(*p(a,b,c),d)for a,b,c,d in row],ns,rate)
    def dot(g,a,b,c,r,rot=None,n=18):
        g.ball(p(a,b,c),r,rot,n=n)
    def bell(x,z,a,b):
        return exp(-.5*((x/a)**2+(z/b)**2))
    def mask(x,z):
        h=(z-.475)/.114
        width=.092*(1-.10*max(0,-h))
        curve=sqrt(max(.001,1-h*h-(x/width)**2))
        return -.005-.083*curve
    def shape(x,z):
        a=abs(x)
        return (+.008*bell(a-.035,z-.486,.021,.010)
                -.005*bell(a-.036,z-.505,.026,.011)
                -.007*bell(a-.044,z-.462,.019,.015)
                -.003*bell(a-.021,z-.444,.018,.018)
                -.012*bell(x,z-.477,.009,.027)
                -.015*bell(x,z-.461,.013,.009)
                -.0025*bell(x,z-.431,.026,.009))
    def skin(x,z):return mask(x,z)+shape(x,z)
    n=96
    for i in range(65):
        ang=(i+.022)/64.044*pi
        h=-cos(ang);r=sin(ang)
        for j in range(n):
            t=j*tau/n
            x=.092*r*cos(t)*(1-.10*max(0,-h)); z=.475+.114*h
            y=-.005+.083*r*sin(t)
            if sin(t)<0:y+=shape(x,z)*min(1,(-sin(t)/.32)**2)
            flesh.v.append(p(x,y,z))
    flesh.join(0,n,65,caps=True)
    for s in [-1,1]:
        dot(flesh,.086*s,-.009,.464,(.016,.016,.033),n=24)
        dot(ash,.091*s,-.022,.465,(.005,.002,.015),n=16)
        dot(flesh,.0105*s,-.0938,.458,(.008,.006,.006))
        dot(ash,.008*s,-.099,.456,(.004,.002,.0017))
        for pts,g in [
          ([(.011,.500,.001),(.021,.504,.0033),(.041,.508,.0036),(.055,.506,.0021),(.066,.500,.0003)],ink),
          ([(.014,.482,.0004),(.024,.486,.0021),(.038,.487,.0023),(.051,.485,.0017),(.059,.486,.0003)],ink),
          ([(.016,.482,.0005),(.026,.481,.0014),(.035,.481,.0016),(.05,.484,.0004)],ash),
          ([(.013,.478,.0002),(.027,.474,.0018),(.045,.474,.0023),(.053,.479,.0004)],flesh),
          ([(.008,.515,.0002),(.020,.516,.0008),(.040,.517,.0003)],ash)]:
            stroke(g,[(s*x,skin(s*x,z)-.0011,z,thick)for x,z,thick in pts],8,5)
        dot(ink,.033*s,skin(.033,.484)-.0013,.484,(.004,.002,.0034))
        dot(ash,.032*s,skin(.033,.484)-.003,.4845,(.0011,.0007,.001))
        dot(flesh,.035*s,-.146,.192,(.046,.023,.024),Euler((0,s*.09,0)),n=26)
        for t in range(4):
            z=.181+.006*t
            stroke(flesh,[(s*.043,-.16,z,.004),(s*.027,-.166,z+.002,.005),(s*.005,-.161,z+.001,.004)],9,4)
        dot(flesh,.036*s,-.164,.203,(.022,.009,.009),Euler((0,s*.28,0)))
        for t in range(2):
            v=-.108-t*.012
            seam.spin(p(s*(.105-t*.006),v,.201-t*.004),
                [(.064,-.012),(.068,-.006),(.070,.003),(.068,.009),(.057,.012)],40,along((0,0,0),(-s*.023,-.038,-.011)),False)
        for t in (0,1,2):
            stroke(seam,[(s*(.109+.010*t),-.049,.334-t*.007,.0006),
                   (s*(.148+.012*t),-.083,.296-t*.013,.0025),
                   (s*(.148+.011*t),-.112,.255-t*.01,.0021),
                   (s*(.142+.002*t),-.116,.237-t*.009,.0008)],9,5)
        for t in range(3):
            stroke(ash if t!=1 else ink,[(s*.002,-.098,.45+t*.002,.003),
                (s*.017,-.098,.448-t*.004,.005),(s*.035,-.093,.441-.003*t,.0046),
                (s*.047,-.084,.435-.004*t,.0038),(s*.060,-.071,.429-.009*t,.0007)],9,6)
        for t in (0,1):
            stroke(seam,[(s*.10,-.056,.550+.006*t,.0004),(s*.066,-.081,.55+.006*t,.0012),(0,-.096,.55+.006*t,.0006)])
        for t in range(4):
            stroke(gilt,[(s*.013,-.118,.165-t*.003,.0002),(s*.04,-.148,.152-.003*t,.0011),(s*.08,-.157,.15-t*.003,.0004)],6,4)
    # 胡须沿下颌逐渐收口，须丛表面凹凸由同一个截面决定，线脚与胎体相交。
    shape0=[(.010,-.134,.285,.002),(.006,-.132,.301,.012),(-.002,-.120,.342,.029),
           (-.001,-.106,.376,.042),(0.,-.090,.404,.052),(0.,-.076,.429,.051),(0.,-.071,.447,.039)]
    rows=spline(shape0,6)
    j0=len(ink.v)
    for i,(x,y,z,w) in enumerate(rows):
        for j in range(64):
            t=tau*j/64;noise=.026*sin(14*t+i*.115)+.019*sin(9*t-i*.028)
            ink.v.append(p(x+w*cos(t)*(1+noise),y+w*.64*sin(t)*(1+noise),z))
    ink.join(j0,64,len(rows),caps=True)
    for j in range(15):
        d=(j-7)/7;t=-pi*.5+d*1.31
        strand=[]
        for i,(x,y,z,w) in enumerate(rows[1+int(abs(d)*6)+j%3:30-j%4]):
            a=t+.075*sin(.16*i+.43*j)
            strand.append((*p(x+w*cos(a),y+w*.64*sin(a),z),.00024+min(.0014,.00014*i)))
        ash.branch([v[:3]for v in strand],[v[3] for v in strand],6)
    stroke(seam,[(-.023,-.095,.432,.0006),(0,-.099,.429,.002),(.023,-.095,.432,.0006)])
    # 瓦红官帽、陶花钮与衣缘的局部残金。
    for t in (-1,1):
        stroke(gilt,[(t*.076,-.075,.534,.001),(t*.048,-.095,.535,.0015),(0,-.104,.535,.0014)],7,5)
        stroke(rufous,[(t*.049,-.081,.568,.0004),(t*.030,-.078,.607,.0022),(t*.006,-.042,.631,.0007)])
    dot(gilt,0,-.089,.598,(.009,.002,.012),n=18)
    for name,mat,meshdata in [('陶像面部与双手','素胎面彩',flesh),('面部描线与胡须','乌褐描髹',ink),
                     ('陶像灰髯与眼眶','须发灰棕',ash),('帽上泥条','瓦红剥彩',rufous),
                     ('褐釉袖缘与衣纹','褐釉衣缘',seam),('冠饰点金','尘金',gilt)]:
        item(meshdata,name,mat,gp,1,smooth=True,origin=origin)
    for k in ['temple',AREA]:
        layout[k]['materials']=sorted(set(layout[k]['materials'])|set(clays))
    state['clay']=dict(at=origin,eyes='泥胎连面，眉骨、眼窝、鼻梁与颧骨为连续曲面，瞳与眉为褐彩。',materials=clays,beardRows=len(rows),face=[n,65],cuffs=removed)
def validate(src,state,layout):
    sc=bpy.context.scene
    assert sc.camera.name=='temple_front' and sc.frame_current==1
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.users)
    bpy.context.view_layer.update()
    skirt=recess()
    old=load(src/'west.json')
    assert skirt==old['skirt']
    pbr=texture_check()
    assert not pbr['missing']and pbr['border']==old['pbr']['border']
    for key,rec in layout[AREA]['anchors'].items():
        assert rec[0] in bpy.data.objects,key
    item0=state['wood']
    top=bpy.data.objects[item0['object']]
    assert top.get('功能')=='prop'
    # 在原物件与台面间实际测量，检验四只木脚及板面的承托。
    measurements=[]
    for x,y,z in item0['supports']:
        h,name=surface(x,y)
        legs=bpy.data.objects[POINT+' · 方足与横撑']
        local=legs.matrix_world.inverted()@V((x,y,-.04))
        hit,q,_,_=legs.ray_cast(local,V((0,0,1)),distance=.08)
        foot=(legs.matrix_world@q).z
        assert hit and abs(foot-z)<.00001 and -.0005 < foot-h<=0,(x,y,h,foot,name)
        measurements.append(dict(paving=name,pavement=round(h,6),foot=round(foot,6),gap=round(foot-h,6)))
    return dict(pbr=pbr,skirt=skirt,floor=measurements,woodBounds=bbox(top))
def main(trial):
    assert trial.isalnum() and trial.isascii()
    orig=E/'pre_fixture'
    src=orig if (orig/'temple.blend').is_file() else D
    target=WORK/'west743'/trial
    target.mkdir(parents=True,exist_ok=True)
    project=target/'temple.blend'
    assert not project.exists()
    prev=load(src/'west.json')
    assert sha(src/'temple.blend')==prev['project']==PREV==load(E/'fixtures_before.json')['sha']
    audit=E/'west_wood'
    log=load(audit/'walk.json')
    assert len(log)==13 and all(r['map']==12 and sha(audit/r['frame'])==r['sha256']for r in log)
    assert prev['script']==sha(HERE/'sash730.py')
    state=dict(before=PREV,script=sha(Path(__file__)),survey=sha(E/'fixtures_before.json'),raw=sha(audit/'walk.json'),gamePid=load(audit/'session.json')['pid'],time=datetime.datetime.now().astimezone().isoformat())
    layout=load(src/'temple_layout.json');anchors=load(src/'temple_anchors.json')
    bpy.ops.wm.open_mainfile(filepath=str(src/'temple.blend'),load_ui=True,use_scripts=False)
    MAT.update({m.name:m for m in bpy.data.materials})
    bpy.context.view_layer.update()
    stamp('补木件')
    stand(state,layout,anchors)
    stamp('炉耳')
    handles(state)
    stamp('神牌')
    tablets(state)
    stamp('泥塑')
    effigy(state,layout)
    first=validate(src,state,layout)
    dump(target/'temple_layout.json',layout)
    dump(target/'temple_anchors.json',anchors)
    for part in ('included','cues'):
        filename='temple_'+part+'.json'
        shutil.copyfile(src/filename,target/filename)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(project),compress=True,relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(project),load_ui=False,use_scripts=False)
    second=validate(src,state,layout)
    assert first==second
    state['opened']=second
    state.update(project=sha(project),layout=sha(target/'temple_layout.json'))
    dump(target/'fixture.json',state)
    # 增量链分别保存旧门窗制作、之后的近景修订和本版重开时实际复测。旧版原件不动。
    west=dict(source=prev['source'],script=prev['script'],initial=prev['project'],opening=sha(src/'west.json'),
            removed=prev['removed'],lighting=prev['lighting'],surface=prev['surface'],pbr=second['pbr'],
            skirt=second['skirt'],fixture=sha(target/'fixture.json'),project=state['project'],time=state['time'])
    dump(target/'west.json',west)
    stamp('复开完成',state['project'])
    check('temple',target)
    report=load(target/'temple_walk.json');old=load(src/'temple_walk.json')
    assert report['temple']==old['temple'] and not report['issues'],report['issues']
    for name in ('standing','neighbours','blocked','grid'):
        assert report[AREA][name]==old[AREA][name]
    assert load(target/'shrine_hall_landings.json')==load(src/'shrine_hall_landings.json')
    stamp('格点及通道复核',report[AREA]['extrema'])
if __name__=='__main__':main(sys.argv[-1])
