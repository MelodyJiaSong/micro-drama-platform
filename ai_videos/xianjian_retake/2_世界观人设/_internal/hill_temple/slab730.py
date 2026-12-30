"""补上新加石圈的米制 UV。旧工程只读。开档后验证所有用外部图的 PBR 材质。"""
from pathlib import Path
import sys,datetime,shutil,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from finish import unwrap,bpy,np
from spatial import HERE,dump,load
from walkcheck import sha
PRE=HERE/'m09'
OUT=HERE/'m10'
def geometry(m):
    v=np.empty(len(m.vertices)*3,'f')
    i=np.empty(len(m.loops),'i')
    m.vertices.foreach_get('co',v)
    m.loops.foreach_get('vertex_index',i)
    return hashlib.sha256(v.tobytes()+i.tobytes()).hexdigest()
def check():
    result={'objects':0,'meshes':0,'materials':{},'missing':[],'border':{}}
    done=set()
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH':continue
        me=ob.data
        if not me.polygons or not any(a and 'PBR/米' in a for a in me.materials):continue
        result['objects']+=1
        if me in done:continue
        done.add(me)
        result['meshes']+=1
        for mat in me.materials:
            if mat and 'PBR/米' in mat:
                if mat.name not in result['materials']:
                    imgs=[n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE']
                    assert len(imgs)>=4 and all(a and a.packed_file for a in imgs)
                    result['materials'][mat.name]={'size':mat['PBR/米'],'axis':mat['PBR/纹理轴'],'channels':[a.name for a in imgs]}
        if not me.uv_layers or not me.uv_layers.active:
            result['missing'].append(ob.name)
        elif ob.name.startswith('青灰石铺台续边'):
            uv=me.uv_layers.active
            arr=np.empty(2*len(me.loops),'f');uv.data.foreach_get('uv',arr);arr=arr.reshape(-1,2)
            assert np.isfinite(arr).all() and min(np.ptp(arr,axis=0))>1 and uv.active_render
            # 续边的顶面是水平整石，XY 与展开坐标直接同值。
            faces=[f for f in me.polygons if f.normal.z>.999]
            error=max((abs(float(arr[ix][axis]-me.vertices[me.loops[ix].vertex_index].co[axis]))for f in faces for ix in f.loop_indices for axis in [0,1]),default=1.)
            assert error<1e-5
            result['border'][ob.name]=dict(uv=uv.name,xyError=error,uvDigest=hashlib.sha256(arr.tobytes()).hexdigest(),
                topSurfaces=len(faces),geometry=geometry(me),ranges=[arr.min(0).tolist(),arr.max(0).tolist()])
    return result
def main():
    src=PRE/'temple.blend';dest=OUT/'temple.blend';OUT.mkdir(exist_ok=True)
    assert not dest.exists()
    source=sha(src);assert source==load(PRE/'terrace.json')['project']=='843febdc4006e020f97b2f02896493ffe1eca4d50b90318ea38d472bfd7ce498'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)
    bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
    prior=check()
    print('米制贴图缺坐标',prior['missing'],flush=True)
    assert len(prior['missing'])==2 and all(name.startswith('青灰石铺台续边')for name in prior['missing'])
    for ob in prior['missing']:
        me=bpy.data.objects[ob].data
        g=geometry(me);unwrap(me,me.materials[0]['PBR/纹理轴']);me.update()
        assert geometry(me)==g
    after=check();assert not after['missing'] and len(after['border'])==2
    print('展开实测',after['border'],flush=True)
    for n in ('layout','cues','anchors','included'):
        f=PRE/('temple_'+n+'.json');target=OUT/f.name
        if target.exists():assert target.read_bytes()==f.read_bytes()
        else:shutil.copyfile(f,target)
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE'and im.users)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=True,use_scripts=False)
    bpy.context.view_layer.update()
    reread=check();assert reread==after
    p=sha(dest)
    proof=dict(original=source,project=p,fix=sha(Path(__file__)),unwrap=sha(HERE/'finish.py'),inspected=datetime.datetime.now().astimezone().isoformat(),missingBefore=prior['missing'],reopened=reread)
    dump(OUT/'slabs_uv.json',proof)
    print('已复开',p,reread['meshes'],'个米制网格，贴图坐标缺失',reread['missing'],flush=True)
if __name__=='__main__':main()
