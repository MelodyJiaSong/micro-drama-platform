"""同一湖面的莲台和阵中透视。用本轮六像在位的母版，只换勘景相机和实机入口，便于双向核查。"""
import sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,persist,D
from memorial import camera
from shoals import feet
from waterstone import inspect_base
from ford import examine_ford
from tidaline import waterline
import bpy
if __name__=='__main__':
    base,ver,k=sys.argv[sys.argv.index('--')+1:]
    assert k=='mercy'
    _,m,s=load(base,'maze')
    template=json.loads((D/'votive11/mercy_scout.json').read_bytes())
    from fenlight import field
    assert field(s)==template['水陆共景']==m['水陆共景']
    for key in ['东来题字','莲台叶路','水面格心','台前脚底','grid','造像细节','莲台东缺口','净瓶与手印','莲台近水伴叶']:
        assert m[key]==template[key],key
    for name,c in template['cameras'].items():
        if name.startswith(('mercy','course_grace','course_arrival','course_letters','arrays_west')):
            o=s.objects[name]
            o.data.type='ORTHO' if c['span'] else 'PERSP'
            o.data.clip_start=c['near']
            camera(s,m,name,c['eye'],c['target'],c['lens'],c['span'])
    s.name='mercy';s['阵与莲台']='采用六像在位的地图 18。西岸远山、守阵人像、渡叶、莲台与水线沿用同一份工程几何。'
    m['site']='mercy'
    m['莲台与守阵同源']=dict(母版=m['project'],阵态=m['石台状态'],相机核对=template['project'])
    bpy.context.view_layer.update()
    m['守阵足位']=feet(s,m,False)
    assert m['水面格心']==waterline(s,m)
    print('莲台、阵心',examine_ford(s,m,k)['pads'],flush=True)
    inspect_base(s,m)
    folder=D/ver;folder.mkdir(exist_ok=True)
    persist(folder,k,s,m)
