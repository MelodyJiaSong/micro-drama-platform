"""PAL S8 西侧中窗、香炉风化与日照复查。原始工程只读，按同实例保存。"""
import sys,shutil,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
from finish import unwrap,simple,linear
from slab730 import check as texture_check
from walkcheck import sha
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
SRC=HERE/'m10'
DST=HERE/'m11'
X=-3.185
def remove_boards(obj,choose):
    assert obj.matrix_world==Matrix.Identity(4)
    m=obj.data
    assert len(m.vertices)%8==0
    take=[]
    for ix in range(0,len(m.vertices),8):
        v=[p.co.copy() for p in m.vertices[ix:ix+8]]
        x,y,z=sum(v,V((0,0,0)))/8
        if abs(x-X)<.33 and choose(y,z):take.extend(range(ix,ix+8))
    bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table()
    try:
        bmesh.ops.delete(bm,geom=[bm.verts[j]for j in take],context='VERTS')
        bm.to_mesh(m);m.update()
    finally:bm.free()
    return len(take)//8
def splinter(g,profile,y,depth):
    n=len(profile)
    vs=[(X+x,y+side*depth/2,z)for side in (-1,1)for x,z in profile]
    fs=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    for ix in range(n):
        j=(ix+1)%n
        fs.append((ix,ix+n,j+n,j))
    g.add(vs,fs)
def rebuild():
    # 表层沿第一、二处暗缘分别断裂，深处有背木。缺口是否看透原画无法判定。
    wall=bpy.data.objects['西间三扇裙板 · 原木']
    rail=bpy.data.objects['西间三扇裙板 · 横木']
    group=wall.users_collection[0]
    a=remove_boards(wall,lambda y,z:z<1.04)
    b=remove_boards(rail,lambda y,z:min(abs(z-.322),abs(z-.876))<.002)
    stamp('取下正中破损段',a,b)
    assert (a,b)==(6,4),(a,b)
    mat=simple('腐木内层','130f0a','382a1e',26,.83,0,.004)
    backing=Geo().box((X,.064,.51),(.678,.034,.992)).item('西中窗 · 朽木内层',mat,group,2,'wall',.002)
    backing['依据']='S8 西中扇可见上下暗缘。穿透与否无直接证据，按内层尚存复原。'
    # 拆出的五块木板各自留出有厚度且不齐的断口。
    s=Geo();r=random.Random(20381)
    heights=[[.984,.982,.859,.612,.657],[.68,.473,.674,.48,.557],[.68,.54,.641,.683,.738],[.693,.836,.777,.935,1.003],[1.003]*5]
    for j,Z in enumerate(heights):
        left=(j-2)*.135-.067
        points=[(left+.134*i/4,h)for i,h in enumerate(Z)]
        mid=left+.067
        s0=.292 if j!=2 else .342
        splinter(s,[(left,s0),(left+.134,s0),*reversed(points)],-.007,.0686)
        if j in (0,1,2,3):
            top=[(x,min(1.001,h+.18+r.uniform(.004,.136)))for x,h in points]
            if j==0:top=[(points[-2][0],.893),(points[-1][0],.912)]
            if j==3:top=[(points[0][0],.934),(points[1][0],.99)]
            splinter(s,top+[(top[-1][0],1.005),(top[0][0],1.005)],-.007,.0686)
    outline=[(-.394,.011),(-.191,.011),(-.102,.072),(-.076,.046),(.011,.171),(.039,.204),(.054,.146),(.079,.219),(.114,.112),(.139,.138),(.19,.031),(.249,.011),(.394,.011),(.394,.298),(-.394,.298)]
    splinter(s,outline,-.01,.109)
    e=s.item('西中窗 · 上下断口',bpy.data.materials['原木'],group,2,'wall',.0017)
    unwrap(e.data,'Z')
    h=Geo()
    for y in (-.057,.089):
        h.box((X,y,.322),(.727,.045,.072))
        for x,z,t in [(-.285,.878,.157),(.259,.877,.207)]:
            h.box((X+x,y,z),(t,.044,.056))
    o=h.item('西中窗 · 断横木',bpy.data.materials['横木'],group,2,'wall',.0019)
    unwrap(o.data,'X')
    return [a,b]
def recess():
    deps=bpy.context.evaluated_depsgraph_get()
    objects=[ob for ob in bpy.context.scene.objects if ob.type=='MESH' and ob.name.startswith(('西中窗 · ','西间三扇裙板 · ','西间直棂 · '))]
    assert all(o.matrix_world==Matrix.Identity(4)for o in objects)
    trees=[(ob.name,BVHTree.FromObject(ob,deps))for ob in objects]
    def cast(x,z):
        hits=[]
        for name,bv in trees:
            hit=bv.ray_cast((x,-.26,z),(0,1,0),.6)
            if hit[0]is not None:hits.append((round(float(hit[0].y),6),name))
        return min(hits,default=(None,'空'))
    samples=[[round(X+q,4),z,*cast(X+q,z)]for q in [-.27,-.185,-.085,0,.045,.085,.14,.255]for z in [.075,.143,.21,.61,.68,.79,.92]]
    image={}
    for key,c in [('西外',X-.782),('西中',X),('西内',X+.782)]:
        rows=[]
        for height in range(99,1,-1):
            row=''
            for n in range(-32,33):
                y,name=cast(c+n*.01,height*.01)
                row+=(' 'if y==None else '+'if '朽木' in name else '.')
            rows.append(row)
        image[key]=dict(dark=sum(s.count('+') for s in rows),outline=rows)
    assert image['西中']['dark']>400 and image['西外']['dark']==image['西内']['dark']==0
    for z in [.075,.79]:
        assert any(row[1]==z and '朽木'in row[-1] for row in samples),z
    return dict(sample=samples,area=image)
def patina():
    # 由青绿整片改为氧化铜褐底，局部褪成暗绿，口沿留磨光。
    info={}
    for name,cold,mid,high in [('铜锈','263b32','5a523c','8b7549'),('青铜','3c382c','726043','9c865c'),('稻黄','554730','877050','b3945e'),('尘金','443728','8b714b','b5a071')]:
        m=bpy.data.materials[name]
        ramp=next(n.color_ramp for n in m.node_tree.nodes if n.type=='VALTORGB')
        assert len(ramp.elements)==2
        ramp.elements[0].color=linear(cold);ramp.elements[1].color=linear(high)
        ramp.elements.new(.465).color=linear(mid)
        m.diffuse_color=linear(mid)
        info[name]=[cold,mid,high]
        if name=='铜锈':
            bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bs.inputs['Metallic'].default_value=.59
            pat=next(n for n in m.node_tree.nodes if n.type=='TEX_NOISE' and n.label=='污痕与旧色')
            pat.inputs['Scale'].default_value=18.3
    return info
def grade(scene,layout):
    scene.frame_set(1)
    scene.view_settings.look='None'
    before={}
    for name,ratio in {'殿心回光':1.37,'青砖返照':1.36,'破瓦漫射':1.14,'幔侧返光':1.27,'后案间接光':1.16}.items():
        lamp=bpy.data.objects[name].data
        before[name]=lamp.energy
        lamp.energy=lamp.energy*ratio;lamp.keyframe_insert(data_path='energy',frame=48)
    scene.frame_set(49)
    night={k:bpy.data.objects[k].data.energy for k in before}
    scene.frame_set(1)
    morning={k:bpy.data.objects[k].data.energy for k in before}
    assert all(morning[k]>before[k]>night[k]for k in before)
    cam=bpy.data.objects['temple_front']
    q=layout['temple']['views']['front']
    cam.location=(.949,-10.84,1.548);cam['落点']=[-.94,2.22,1.928]
    cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(V(cam['落点'])-cam.location).to_track_quat('-Z','Y')
    cam.data.lens=18.1
    q.update(eye=list(cam.location),target=list(cam['落点']),lens=18.1)
    scene.camera=cam
    for n,v in {'temple_front':-.15,'temple_reverse':-1.1,'temple_wide':-.26,'temple_side':-.15,'temple_plan':-.08,'shrine_hall_front':1.34,'shrine_hall_side':1.33,'shrine_hall_reverse':1.17,'shrine_hall_wide':1.33,'shrine_hall_plan':1.34}.items():
        bpy.data.objects[n]['曝光']=v
    scene.view_settings.exposure=cam['曝光']
    bpy.context.view_layer.update()
    view={label:list(world_to_camera_view(scene,cam,V(p))) for label,p in [('井',(-13.94482,5.57959,.41951)),('东台角',(7.448,-1.7,0)),('西台角',(-7.404,-1.7,0)),('脊',(0,5.77,5.855))]}
    assert all(.003<v[0]<.997 and .005<v[1]<.995 and v[2]>0 for v in view.values()),view
    return dict(previous=before,morning=morning,night=night,front=view,profile=scene.view_settings.look)
def main():
    src=SRC/'temple.blend';dest=DST/'temple.blend';DST.mkdir(exist_ok=True)
    assert not dest.exists()
    prior=sha(src);assert prior==load(SRC/'slabs_uv.json')['project']
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)
    sc=bpy.context.scene;sc.frame_set(1);bpy.context.view_layer.update()
    layout=load(SRC/'temple_layout.json')
    result=dict(source=prior,script=sha(Path(__file__)),game=[sha(HERE/'evidence/resume730/stone'/p)for p in ['001.png','022.png','023.png']],time=datetime.datetime.now().astimezone().isoformat())
    result['removed']=rebuild()
    result['surface']=patina()
    result['lighting']=grade(sc,layout)
    result['skirt']=recess()
    stamp('西中窗暗缺',result['skirt']['area']['西中']['dark'],'前向覆盖',result['lighting']['front'])
    result['pbr']=texture_check()
    assert not result['pbr']['missing']
    assert result['pbr']['border']==load(SRC/'slabs_uv.json')['reopened']['border']
    for n in ('anchors','cues','included'):
        f=SRC/f'temple_{n}.json'
        if (DST/f.name).exists():assert (DST/f.name).read_bytes()==f.read_bytes()
        else:shutil.copyfile(f,DST/f.name)
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE'and im.users)
    dump(DST/'temple_layout.json',layout)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=True,use_scripts=False)
    bpy.context.view_layer.update()
    assert recess()==result['skirt'] and texture_check()==result['pbr']
    result['project']=sha(dest)
    dump(DST/'west.json',result)
    stamp('保存、复开',result['project'])
if __name__=='__main__':main()
