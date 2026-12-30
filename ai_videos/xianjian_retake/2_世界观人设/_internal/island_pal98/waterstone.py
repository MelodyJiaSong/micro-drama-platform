"""以 225 号存档的叶路为准。莲座满雕、朝东摩崖小字、石台和睡莲材质。"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from gorge import *
from niche import sculpture,cam
from supports import touch,cast_visible,surface
from mathutils.bvhtree import BVHTree
import math,random,bpy
def pond(s):
    gray=[finish('濡石'+str(i),t,3.63,211,.0024,(.31,.63),(1.3,1.2,2.1),moss='656331',damp=True)for i,t in enumerate([
        ['222B29','454940','828173','B4AD99'],['131F1E','3A413D','646B62','8F927A'],['162422','313F39','58614B','848F7B'],['242626','454C48','79786D','9C9D91']])]
    greens=[make_foliage('睡莲'+str(i),t)for i,t in enumerate([['1F321C','324E1B','697836','8C9541'],['172D23','30472D','686A30','93933C'],['12201E','375831','5C7538','777D4A'],['19241C','3C5236','6C8036','929B59']])]
    amber=[finish('渡叶'+str(i),t,8.36,161,.0004,(.335,.54),coat=.16)for i,t in enumerate([['381710','79361F','9F582D','B68543'],['311518','5F2D24','8E4E27','B3782F']])]
    rand=random.Random(318835);ticks=[]
    for o in s.objects:
        part=o.get('part','');n=title(o)
        if o.type!='MESH':continue
        if n in ('台心','八边包石','八角台身','石阵心','护缘条石','下缘湿脚','伸台线','丁砌踏梁','武士足下踏方','淹水错缝','侧护足线') and part.startswith('maze.'):
            put(o,rand.choice(gray))
        elif part in ('maze.ferry','maze.green') and n in ('浮行叶','接驳赭叶'):
            put(o,rand.choice(greens if n=='浮行叶' else amber))
            q=tuple(o.get('cell',()))
            if len(q)==2 and q[1]==-11 and 40<=q[0]<=51:
                o['layout_ref']=o.get('layout_ref')or'读字叶 %d,%d'%q
                ticks.append((list(q),o.name,list(o.location)))
            # 保留原来的落脚面及叶脉。叶背随半径向水下收拢，形成软薄的外沿。
            size=len(o.data.vertices)
            div=(size-2)//8
            if div in (24,37) and div*8+2==size:
                if o.data.users>1:o.data=o.data.copy()
                for j,d in enumerate((.008,.025,.047,.124)):
                    for i in range(div):
                        p=o.data.vertices[1+(j+4)*div+i].co
                        p.z+=.025+.248*(1-(1,.926,.70,.228)[j]**6)-d
                o.data.vertices[size-1].co.z=-.179
                o.data.update()
    print('像东通路',sorted(ticks),flush=True)
    return sorted(ticks)
def scripture(s,m):
    col=getcol(s,'maze.mercy')
    W=Work(col,'maze.mercy')
    x,y,z=V(s.objects['莲座底.007'].location)
    stone=finish('台心细青石',['42413C','66695F','949483','BBB6A0'],5.7,316,.00094,(.44,.61),damp=True)
    soot=finish('阴刻中苔黑',['101916','1F241C','354130','515343'],9,330,.0007,(.55,.68))
    # 读字点在东面。题记与莲座一体，字宽与刻深均为实景推断。
    cx=x+.404;cz=z+.142
    panel=W.box('座东石额',(cx-.073,y,cz),(.146,.474,.093),stone,.0031)
    panel['layout_ref']='莲台题字底'
    c=bpy.data.curves.new('题字字模','FONT')
    c.font=bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf')
    c.body='苦海無涯 回頭是岸';c.align_x='CENTER';c.align_y='CENTER';c.size=.06;c.extrude=.001;c.resolution_u=10
    label=bpy.data.objects.new('题字字模',c);col.objects.link(label)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    g=bpy.data.meshes.new_from_object(label.evaluated_get(dg),depsgraph=dg)
    bpy.data.objects.remove(label,do_unlink=True)
    points=[v.co.copy()for v in g.vertices]
    lo,hi=[[op(p[k]for p in points)for k in range(3)]for op in (min,max)]
    assert hi[2]>lo[2] and len(points)>1300,len(points)
    f=.432/(hi[0]-lo[0])
    for p in g.vertices:
        a,b,h=p.co
        p.co=(.007*(h-lo[2])/(hi[2]-lo[2])-.0032,(a-(lo[0]+hi[0])*.5)*f,(b-(lo[1]+hi[1])*.5)*f)
    g.update()
    tool=bpy.data.objects.new('莲台题字',g);col.objects.link(tool);tool['part']='maze.mercy'
    tool.location=(cx,y,cz);tool['layout_ref']='苦海無涯 回頭是岸'
    tool['设计推断']='剧情只说明像上刻字。八字置于莲座东面，字形、刻深和水平排法按东面读字点推定。'
    mod=panel.modifiers.new('石刻','BOOLEAN');mod.operation='DIFFERENCE';mod.object=tool;mod.solver='EXACT'
    bpy.context.view_layer.update()
    baked=bpy.data.meshes.new_from_object(panel.evaluated_get(dg),depsgraph=dg)
    assert len(baked.polygons)>350,len(baked.polygons)
    panel.modifiers.clear();panel.data=baked;put(panel,stone)
    for p in g.vertices:p.co.x=-.00318+(p.co.x+.0032)*.043
    g.materials.append(soot);g.update()
    bpy.context.view_layer.update()
    m['东来题字']=dict(题='苦海無涯 回頭是岸',估计='像身所附文字的具体方向与位置属推断，按实机东方读字点朝东。',原帧=[5519,5542],东面=[cx,y,cz],刻深=.0032,墨层=.000301,面数=len(baked.polygons))
    cam(s,m,'course_letters',(cx+.93,y+.119,cz+.211),(cx,y,cz),57,like='mercy_side',near=.016)
def station(s,m):
    a,=[a for a in m['rehearsal']if a['area']=='mercy']
    shift=V((-65.085,-74.869,.027))-V(a['origin'])
    with cast_visible(s):
        group=objects(s,'blocking.mercy')
        assert len(group)>=20
        for o in group:
            if o.parent not in group:o.location+=shift
        a['origin']=list(V(a['origin'])+shift)
        a['joints']={k:list(V(j)+shift)for k,j in a['joints'].items()}
        bpy.context.view_layer.update()
    m['台前脚底']=touch(s,m,'mercy',True)
def inspect_base(s,m):
    with cast_visible(s):
        floor=[p for p in objects(s,'maze.mercy')if p.name.startswith(('八边包石','八角台身','台心'))]
        foot=[p for p in objects(s,'blocking.mercy')if '足'in p.name]
        assert len(foot)==2 and len(floor)==10,(len(foot),len(floor))
        ground=surface(floor)
        cuts={o.name:len(surface([o]).overlap(ground))for o in foot}
        assert not any(cuts.values()),cuts
    spot=m['东来题字'];x,y,z=spot['东面']
    obj=s.objects['莲台题字']
    assert obj['layout_ref']==spot['题'] and len(s.objects['座东石额'].data.polygons)==spot['面数']
    rays=surface([s.objects['座东石额']])
    ink=surface([obj]);test=[]
    for i in range(240):
        start=(x+.486,y-.221+i*.00185,z+.005)
        dot=ink.ray_cast(start,(-1,0,0),.6)[0]
        if dot is None:continue
        pt=rays.ray_cast(start,(-1,0,0),.6)[0]
        if pt:test.append(round(dot.x-pt.x,6))
    assert len(test)>7 and min(test)>0 and max(test)<.0005,(len(test),test[:8])
    assert m['莲台叶路']
    print('石刻槽底抽测',len(test),min(test),max(test),cuts,flush=True)
    return dict(脚下干涉=cuts,底色入槽=test,莲台叶路=m['莲台叶路'])
def aim(s,m):
    x,y=-65.085,-74.059
    for name,eye,look,lens in [('front',(x,y-5.47,1.524),(x,y,1.274),29),('reverse',(x+.27,y+5.96,1.624),(x,y,1.284),28),('side',(x+6.01,y-.14,1.302),(x,y,1.132),32),('wide',(x-4.084,y-7.156,4.071),(x+2.571,y,.544),24)]:
        camera(s,m,'mercy_'+name,eye,look,lens)
    camera(s,m,'mercy_plan',(x+2.822,y,43),(x+2.822,y,0),32,14.223)
    cam(s,m,'course_grace',(x+.314,y-2.21,2.173),(x,y,2.026),53,like='mercy_front')
    cam(s,m,'course_arrival',(x+1.525,y,1.562),(x,y,.988),22,like='mercy_side')
def assemble(s,m):
    sculpture(s,m,{'maze'})
    m['莲台叶路']=pond(s)
    ridges(s,{})
    station(s,m);scripture(s,m);aim(s,m)
    bpy.context.view_layer.update()
    inspect_base(s,m)
    s['读字点']='第22章 225 号档。经单列浮叶西行到 (41,-11)。台南替身用来检查真人尺度，另设到达主观镜头 course_arrival。'
    s['石刻']='苦海無涯 回頭是岸。石额的材质、文字排法与方位属设计推断。'
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        assemble(s,m)
        persist(folder,k,s,m)
