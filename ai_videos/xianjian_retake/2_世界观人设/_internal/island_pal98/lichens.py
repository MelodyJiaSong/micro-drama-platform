"""旧冢湿苔与宫后墙脚。首访、葬后在同一墙线内补至地坪的埋石。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from monsoonwoods import *
from wallfoot import bounds
from grovegraves import recheck
from levels import D,persist,load
from mathutils import Vector as V

def block(col,name,mat,x0,x1,y0,y1,z0,z1,part='tomb.soil'):
    v=[(x,y,z) for z in(z0,z1)for x,y in[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
    fs=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i)for i in range(4)]
    g=bpy.data.meshes.new(name)
    g.from_pydata(v,[],fs);g.update()
    o=bpy.data.objects.new(name,g);col.objects.link(o)
    o['part']=part;o.data.materials.append(mat)
    return o

def profile(s):
    out={}
    bases=sorted([o for o in s.objects if o.name.startswith('北院埋石')],key=lambda o:o.name)
    assert len(bases)==5
    for nm in ['北壁','池后石壁','丹房西墙','池东石壁']:
        p=bounds(s.objects[nm])
        test=[]
        for i in range(61):
            u=i/60
            a,b=((u,.5) if p[1]-p[0]>p[3]-p[2]else(.5,u))
            x=p[0]*(1-a)+p[1]*a
            y=p[2]*(1-b)+p[3]*b
            hits=[]
            for o in bases:
                lo,hi,near,far,e,f=bounds(o)
                if lo<=x<=hi and near<=y<=far and abs(f-p[4])<.00005 and e<-.1:
                    hit=o.ray_cast((x,y,.2),(0,0,-1),distance=1)
                    assert hit[0]and abs(hit[1].z-p[4])<.00005,(nm,x,y,hit)
                    hits.append([o.name,e,f])
            assert hits,(nm,x,y)
            test.append(hits[0])
        out[nm]=dict(stations=len(test),stones=sorted({x[0]for x in test}),lip=max(x[2]for x in test),base=min(x[1]for x in test))
    print('墙下支承',out,flush=True)
    return out

def shade(mt,factor):
    t=mt.node_tree
    bs=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not bs:return
    slot=bs.inputs['Base Color']
    n=t.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY'
    n.location=(bs.location.x-198,bs.location.y+121)
    n.inputs[0].default_value=1.;n.inputs[2].default_value=(*factor,1)
    if slot.is_linked:t.links.new(slot.links[0].from_socket,n.inputs[1])
    else:n.inputs[1].default_value=slot.default_value[:]
    t.links.new(n.outputs[0],slot)

def adjust(s,m):
    c=s.objects['墓园草地'].users_collection[0]
    stone=finish('北院墙下花岗石',['20231B','2F3627','555A48','777A69'],4.18,124,.0035,(.422,.757),(1,1,2.74),moss='465523')
    scan(stone,'mossy_rock',.71,.537,.447,.0132,(.712,.837,.809))
    for i,(a,b,d,e)in enumerate([
        (-10.023,.054,31.78,32.258),(.054,10.023,32.276,32.747),(-10.023,-9.623,26.26,31.78),
        (9.623,10.023,26.26,32.276),(-.355,.054,32.258,32.747)]):
        block(c,'北院埋石'+str(i),stone,a,b,d,e,-.243,0)
    bpy.context.view_layer.update()
    m['北院承台']=profile(s)
    for mt in list(bpy.data.materials):
        if not mt.use_nodes:continue
        label=mt.name
        if '湿卵石'in label:
            scan(mt,'coast_sand_rocks_02',.82,.198,.367,.0046,(.687,.753,.728))
            shade(mt,(.514,.558,.528))
        elif any(t in label for t in ('墓间清疏小树','潮湿纵裂树皮','深褐树皮')):
            scan(mt,'bark_brown_02',.754,1.042,.599,.0094,(.76,.856,.806))
        elif '陈土 ·'in label:
            scan(mt,'forest_ground_04',.725,.545,.846,.0118,(.793,.767,.676))
            shade(mt,(.844,.744,.728))
        elif '旧冢 ·'in label:
            scan(mt,'sparse_grass',.58,.512,.799,.0166,(.847,.947,.759))
        elif '新冢 ·'in label:
            scan(mt,'forest_ground_04',.713,.588,.751,.012,(1.03,.813,.681))
            shade(mt,(.823,.821,.772))
        elif '背阴草场'in label or '林下湿叶'in label or '草甸青灰'in label:
            scan(mt,'forest_ground_04',.768,.86,.719,.0098,(.669,.872,.692))
            shade(mt,(.735,.793,.683))
        elif '受雨外墙'in label:shade(mt,(.53,.614,.571))
    s.view_settings.exposure-=.325
    for ob in s.objects:
        if ob.type!='LIGHT' or ob.data.type!='AREA':continue
        k=ob.name
        if k in ('墙下回光','背阴树隙','林道回光','墓前天光','后园树影','山间散射'):
            ob.data.energy*=.51 if k in ('墙下回光','墓前天光') else .714
            ob.data.color=(.797,.938,.999)
        elif k.startswith('雨歇树隙'):ob.data.energy*=.848
        elif k=='碑侧拂光':ob.data.energy*=1.12
        elif k=='林隙冷光':ob.data.energy*=1.38
    f=bpy.data.materials.new('后园 · 薄雾');f.use_nodes=True
    nodes=f.node_tree.nodes;links=f.node_tree.links;nodes.clear()
    entry=nodes.new('ShaderNodeOutputMaterial');entry.location=(310,0)
    fog=nodes.new('ShaderNodeVolumeScatter');fog.inputs['Density'].default_value=.0177
    fog.inputs['Anisotropy'].default_value=.317
    fog.inputs['Color'].default_value=(.681,.811,.88,1)
    links.new(fog.outputs[0],entry.inputs['Volume'])
    air=block(c,'后园 · 空气层',f,-17.984,17.933,32.805,48.19,-.124,11.38,'tomb.edge')
    air.display_type='WIRE';air['介质']='低密度水雾，仅体散射，无表面'
    bpy.context.view_layer.update()
    s['北院承台']='后墙底沿零标高，后檐地面低于地坪，五段埋石抵地。树丛与墓排位置不动。'
    recheck(s,m)

if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        adjust(s,m);persist(folder,k,s,m)
