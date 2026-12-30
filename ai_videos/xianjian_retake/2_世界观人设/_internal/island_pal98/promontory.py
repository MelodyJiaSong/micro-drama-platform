"""同步山口两侧实物及群山。湖阵已合并，按工程重开指纹验收。
工程内始终是可编辑实物，保存前删除代入过程中没被实际引用的数据。"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from cloudbank import finish_light
from fenlight import field
from levels import load,persist,D
import bpy
def high(s):
    return [o for o in s.objects if o.get('part')=='outside.mount'and o.type=='MESH']
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    _,parent,shore=load('shoal08','maze')
    v=parent['水陆共景']
    assert field(shore)==v
    names=[o.name for o in high(shore)]
    for key in keys:
        _,m,s=load(src,key)
        prior=m['水阵远景']
        assert field(s)['指纹']==prior['指纹']
        old=high(s);col=old[0].users_collection[0]
        bpy.data.batch_remove(ids=old);bpy.data.orphans_purge(do_recursive=True)
        finish_light(s)
        with bpy.data.libraries.load(str(D/'shoal08/maze.blend'),link=False)as(a,b):
            assert set(names)<=set(a.objects)
            b.objects=names.copy()
        for o in b.objects:col.objects.link(o)
        bpy.context.view_layer.update()
        actual=field(s)
        print('山口衔接',actual,v,flush=True)
        assert actual==v
        m['水阵远景']=dict(工程=parent['project'],方位=prior['方位'],**v)
        m['南岸收口']=parent['南岸收口']
        persist(folder,key,s,m)
