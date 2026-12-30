"""在内存中打开 m08。补回正面、侧面第二排台石并复测，保留原件及全部原位标记。"""
import sys,datetime,hashlib,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timber import *
from walkcheck import sha
from mathutils.bvhtree import BVHTree
from collections import Counter
OLD=HERE/'m08'
DEST=HERE/'m09'
W,E,S,N=stone_apron()
def clear_protrusions():
    # 只剪除新增石台中会冒出的地面小草与原浅盘周围的草。按连通分量移除，不留下悬叶。
    result={}
    for ob in list(bpy.context.scene.objects):
        if ob.type!='MESH' or ob.hide_render or ob.get('功能')not in ('soft','litter','roots'):continue
        if any(k in ob.name for k in ('跪垫','蛛网','稻秸','稻草','黄帷','残灯','流苏')):continue
        corners=[ob.matrix_world@V(p)for p in ob.bound_box]
        x0,y0,z0=map(min,zip(*corners));x1,y1,z1=map(max,zip(*corners))
        apron=(x0<E and x1>W and y0<N and y1>S and z1>-.05 and z0<.6)
        vase=(x0<50.65 and x1>48.84 and y0<-43.33 and y1>-44.82 and z1>-5.35 and z0<-4.36)
        if not (apron or vase):continue
        m=ob.data
        xyz=np.empty(len(m.vertices)*3,dtype=np.float32)
        m.vertices.foreach_get('co',xyz)
        M=np.asarray(ob.matrix_world,dtype=float)
        x,y,z=(M[:3,:3]@xyz.reshape(-1,3).T+M[:3,3:4])
        mask=(x>W-.04)&(x<E+.04)&(y>S-.04)&(y<N+.04)&(z>-.075)&(z<.68)
        mask&=((x<-6.12)|(x>6.12)|(y<-.74)|(y>12.00))
        mask|=((((x-49.2)**2+(y+44.5)**2 < .32**2)|((x-50.3672)**2+(y+43.6456)**2<.155**2)) & (z>-5.37)&(z<-4.56))
        if not mask.any():continue
        if m.users>1:
            # 共用草木保持原网格，只改变台边相交的单株，不能连带其他地点。
            assert ob.get('功能')in ('soft','litter','roots')
            assert not any(k.startswith('定位·')for k in ob.keys())
            result[ob.name]=dict(old=len(mask),removed=len(mask),role=ob.get('功能'),shared=m.users)
            bpy.data.objects.remove(ob,do_unlink=True)
            continue
        edges=np.empty(len(m.edges)*2,dtype=np.int32);m.edges.foreach_get('vertices',edges)
        left,right=edges.reshape(-1,2).T
        while True:
            cut=mask[left]!=mask[right]
            if not cut.any():break
            mask[left[cut]]=True;mask[right[cut]]=True
        count=int(mask.sum())
        result[ob.name]=dict(old=len(mask),removed=count,role=ob.get('功能'))
        if count==len(mask):
            assert not any(k.startswith('定位·')for k in ob.keys())
            bpy.data.objects.remove(ob,do_unlink=True)
        else:
            bm=bmesh.new()
            try:
                bm.from_mesh(m)
                bmesh.ops.delete(bm,geom=[v for v in bm.verts if mask[v.index]],context='VERTS')
                bm.to_mesh(m);m.update()
            finally:bm.free()
    return result
def extend():
    r=random.Random(76313);floor=bpy.data.objects['台基填芯']
    old=load(OLD/'temple_layout.json')
    anchor_record=load(OLD/'temple_anchors.json')
    assert [floor.name,*anchor_record['temple']['低台基']['anchor']]==old['temple']['anchors']['低台基']
    assert floor.matrix_world==Matrix.Identity(4)
    # 原件台内芯保持厚度，地坪延至外圈石下，锚点重取于正中外缘。
    west,east,south,north=W+.024,E-.024,S+.024,N-.024
    for p in floor.data.vertices:
        p.co.x=west if p.co.x<0 else east
        p.co.y=south if p.co.y<5.6 else north
    floor.data.update()
    anchor=[0.,round(south,5),-.153]
    floor['定位·低台基']=anchor
    old['temple']['anchors']['低台基']=[floor.name,*anchor]
    bpy.context.view_layer.update()
    bm=BVHTree.FromObject(floor,bpy.context.evaluated_depsgraph_get())
    diff=bm.find_nearest(V(anchor))[3]
    assert diff<.001
    anchor_record['temple']['低台基']=dict(object=floor.name,anchor=anchor,gap_m=round(diff,7))
    for mat in ['旧石','崖石','苔','泥灰']:MAT[mat]=bpy.data.materials[mat]
    group=floor.users_collection[0]
    g,out=batch(group,3,'floor',.007)
    # 原有 16x17 铺台包络外续一圈。整块石面取毫米级微差，避免新旧表面相叠。
    xs=[W]+[-6.4+j*.8 for j in range(17)]+[E]
    ys=[S]+[-.916+j*.77 for j in range(18)]+[N]
    tiles=[]
    for i,(a,b)in enumerate(zip(xs,xs[1:])):
        for j,(c,d)in enumerate(zip(ys,ys[1:])):
            if i not in (0,len(xs)-2) and j not in (0,len(ys)-2):continue
            mat=r.choice(['旧石','旧石','旧石','崖石'])
            x=(a+b)*.5;y=(c+d)*.5
            chip(g(mat),x,y,-.079+r.uniform(-.0005,.0006),b-a-.006,d-c-.006,.153,r.uniform(.012,.051),r)
            tiles.append([i,j,a,b,c,d,mat])
    assert len(tiles)==70
    out('青灰石铺台续边')
    # 石缝里是夯灰，避免踏入石块间的深空隙。
    g,out=batch(group,2,'floor',.003)
    for a,b,c,d in [(W,E,S,-.916),(W,E,12.174,N),(W,-6.4,-.916,12.174),(6.4,E,-.916,12.174)]:
        g('泥灰').box(((a+b)*.5,(c+d)*.5,-.086),(b-a-.046,d-c-.046,.13))
    out('新排石缝夯灰')
    # 原有石脚苔藓随外缘外移，位置沿每一斑块刚性平移。
    for o in bpy.data.objects:
        if not o.name.startswith('石脚潮痕 · '):continue
        m=o.data
        assert len(m.vertices)%24==0 and o.matrix_world==Matrix.Identity(4)
        for ix in range(0,len(m.vertices),24):
            a=[m.vertices[i]for i in range(ix,ix+24)]
            c=sum((v.co for v in a),V())/len(a)
            ds=[(abs(c.x+6.399),V((W+.004-c.x,0,0))),(abs(c.x-6.399),V((E-.004-c.x,0,0))),(abs(c.y+.914),V((0,S+.004-c.y,0))),(abs(c.y-12.155),V((0,N-.004-c.y,0)))]
            delta=min(ds,key=lambda b:b[0])[1]
            for v in a:v.co+=delta
        m.update()
    return old,anchor_record,tiles
def run():
    src=OLD/'temple.blend'
    assert sha(src)=='4c1cfce125d70dd68d4c4427fe406969ea4441c6e39d4362043ffe95b04bbbc4'
    path=DEST/'temple.blend';assert not path.exists()
    walk=HERE/'evidence/resume730/stone/walk.json'
    assert len(load(walk))==25 and all(sha(walk.parent/x['frame'])==x['sha256']for x in load(walk))
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)
    bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
    record=dict(source=sha(src),method=sha(Path(__file__)),walk=sha(walk),time=datetime.datetime.now().astimezone().isoformat(),sides=[W,E,S,N],
       measured='S8 南界 v13→14、东界 u84→85、西南 u69；北缘东端 v4→3 可见，屋后被屋顶遮蔽部分由可见两端外推。实机没有给出现实米制单位。')
    record['groundCover']=clear_protrusions()
    stamp('清理穿出、遮蔽的草木',len(record['groundCover']))
    layout,anchors,tiles=extend();record['added']=tiles
    bpy.context.view_layer.update()
    common=set(layout['temple']['anchors'])&set(layout['shrine_hall']['anchors'])
    assert common=={'东门柱','西门柱','东三格窗','西三格窗'}
    record['facade']={}
    for area,row in layout.items():
        for landmark,(ob,*point)in row['anchors'].items():
            target=bpy.data.objects[ob]
            if landmark in common:
                side='庙外' if area=='temple' else '殿内'
                tag=side+'·'+landmark
                assert ob==layout['shrine_hall']['anchors'][landmark][0]
                # 门窗共一实物，分别保存面向两侧的坐标。旧同名属性保留殿内值。
                if '柱' in landmark:
                    tree=BVHTree.FromObject(target,bpy.context.evaluated_depsgraph_get())
                    near=tree.find_nearest(target.matrix_world.inverted()@V(point))
                    fitted=[round(x,6)for x in target.matrix_world@near[0]]
                    assert math.dist(fitted,point)<.006
                    point=fitted
                    row['anchors'][landmark]=[ob,*point]
                    anchors[area][landmark].update(anchor=point,gap_m=0.)
                record['facade'][tag]=dict(object=ob,point=point)
                target['定位·'+tag]=point
                if area=='shrine_hall':target['定位·'+landmark]=point
                assert math.dist(point,target['定位·'+tag])<.0001
                continue
            assert math.dist(point,target['定位·'+landmark])<.0001,(area,ob,landmark)
    bpy.context.scene['外坪和殿内']='同一门面。门柱和格窗的定位分别查「定位·庙外·…」「定位·殿内·…」，无前缀的同名旧点对殿内。'
    for suffix in ('cues','included'):
        f=OLD/f'temple_{suffix}.json';target=DEST/f.name
        if target.exists():assert target.read_bytes()==f.read_bytes()
        else:shutil.copyfile(f,target)
    dump(DEST/'temple_layout.json',layout)
    dump(DEST/'temple_anchors.json',anchors)
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE'and im.users)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
    record['project']=sha(path)
    dump(DEST/'terrace.json',record)
    stamp('台外石实物',len(tiles),'新工程',record['project'])
if __name__=='__main__':run()
