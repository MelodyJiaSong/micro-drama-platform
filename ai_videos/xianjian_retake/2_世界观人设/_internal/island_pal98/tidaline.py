"""水阵中近景。使实走格心叶背入水，每格用实面复测，保持所有叶片及渡口原世界坐标。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from ford import *
from embankment import ribs,depth
def lake(s,m):
    sea=next(o for o in objects(s,'outside.ocean')if title(o)=='外海及莲湖')
    def field(x,y,z):
        orig=depth(x,y)
        blend=np.clip(np.minimum(np.minimum((y+123.8)/4.14,(-y-48.97)/5.216),np.minimum((x+83.21)/6,(-x-1.056)/4.316)),0.,1.)
        blend=blend*blend*(3-2*blend)
        # 约 1.8 毫米的坡间纹波。湖外渐变回原海平面，不在山道制造新的水面。
        return blend*(-.0875+.0021*np.cos(.814*x-.663*y)+.00073*np.sin(x+2*y)-(-.40+orig))
    def sculpt(o,water=False):
        if o.type!='MESH':return
        if o.data.users>1:o.data=o.data.copy()
        v=np.empty((len(o.data.vertices),3),np.float32);o.data.vertices.foreach_get('co',v.ravel())
        mat=np.asarray(o.matrix_world);w=v@mat[:3,:3].T+mat[:3,3]
        z=w[:,2];x=w[:,0];y=w[:,1];delta=field(x,y,z)
        if water:
            scale=np.clip(delta/.107,0,1)
            offset=z-(-.40+depth(x,y))
            z-=.993*scale*offset
        z+=delta
        b=np.asarray(o.matrix_world.inverted())
        o.data.vertices.foreach_set('co',np.ascontiguousarray(w@b[:3,:3].T+b[:3,3],np.float32).ravel())
        o.data.update()
    sculpt(sea,True)
    for o in objects(s,'maze.flora'):
        if o.type!='MESH':continue
        if len(o.data.vertices)>1045 or o.dimensions.x>1.:sculpt(o)
        else:
            c=centre(o)
            o.location.z+=float(field(c.x,c.y,c.z))
    bpy.context.view_layer.update()
    m['湖岸复原']['水位说明']='阵心和叶列约低于基准 87.5 毫米，阵外渐退，原海面不变。'
    m['湖岸复原']['water']=.3125
def waterline(s,m):
    sea=next(o for o in objects(s,'outside.ocean')if title(o)=='外海及莲湖')
    water=surface([sea])
    gaps=[];immersion=[];fails=[]
    for cell,o in sorted(plan(s).items()):
        p=o.matrix_world@o.data.vertices[0].co
        b=o.matrix_world@o.data.vertices[-1].co
        h=water.ray_cast((p.x,p.y,.48),(0,0,-1),1.23)[0]
        assert h,(o.name,cell)
        gap=p.z-h.z;wet=h.z-b.z
        gaps.append(gap);immersion.append(wet)
        if gap<.0001 or wet<.0001:fails.append([cell,round(gap,5),round(wet,5)])
    out=dict(samples=len(gaps),freeboard=[min(gaps),max(gaps)],immersion=[min(immersion),max(immersion)],miss=fails)
    print('叶心水线',len(gaps),out['freeboard'],out['immersion'],fails[:4],flush=True)
    assert not fails,(len(fails),fails[:6])
    return out
def tablets(s,m,k):
    a=s.objects.get('arrays_ferry')or s.objects['arrays_west']
    if not s.objects.get('arrays_ferry'):
        b=a.copy();b.data=a.data.copy();b.name='arrays_ferry';a.users_collection[0].objects.link(b)
        m['cameras']['arrays_ferry']=dict(m['cameras'][a.name],camera='arrays_ferry')
    sights(s,m,k)
    if k=='mercy':
        # 南北轴保持，西侧东侧台旁不设人工平台。远岸只沿实机舞台之外增补。
        x,y=-65.085,-74.059
        for name,eye,aim,lens in [
            ('mercy_front',(x-.063,y-6.986,1.383),(x,y,1.008),30.73),
            ('mercy_reverse',(x+.606,y+7.173,1.442),(x,y,1.069),32.03),
            ('mercy_side',(x+6.84,y+.334,1.309),(x,y,1.08),31.164),
            ('mercy_wide',(x-2.42,y-9.126,2.381),(x+2.422,y+.104,.854),29.16)]:
            camera(s,m,name,eye,aim,lens)
        camera(s,m,'course_grace',(x+.382,y-2.795,2.228),(x,y,1.972),32.21)
        camera(s,m,'mercy_plan',(x+1.913,y-.486,46),(x+1.913,y-.486,0),32,9.86)
        # 225档实走看到的题字、冠、手势、脚下基座均保留。清风与天地反光与台岸合一。
        for mat in list(bpy.data.materials):
            if '水际观音'in mat.name:scan(mat,'mossy_rock',.347,.57,.837,.00318,(.942,.948,.946))
            if '莲台洗石'in mat.name:scan(mat,'coast_sand_rocks_02',.577,.198,.526,.0067,(.78,.831,.833))
        for ob in s.objects:
            if ob.type=='LIGHT' and ob.name.startswith('莲池 · 云隙'):ob.data.energy*=.651
def apply(s,m,k):
    random.seed(347262)
    if k=='mercy':
        links(s,m,k);wetrock(s)
        m['岸上远树']=farshore(s)
        # 前版已经完成阴天设色。只保留一层天光处理。
        atmos(s,.113)
    tablets(s,m,k)
    lake(s,m)
    m['水面格心']=waterline(s,m)
    random.seed(17375);m['湖岸复原']['ribs']=ribs(s,True)
    bpy.context.view_layer.update()
    print('叶脉与投影',m['湖岸复原']['ribs'],examine_ford(s,m,k)['pads'],flush=True)
    s['实测水线']='逐格复核叶心上面高于水面、背部低点浸水，叶缘交错，保持行走高度。'
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        apply(s,m,k)
        persist(folder,k,s,m)
