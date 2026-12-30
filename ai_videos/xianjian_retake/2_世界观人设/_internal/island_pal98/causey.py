"""在已合并的全景工程中同样修改共享湖面。核验轮廓、模型和基础网格。"""
import sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
from ravine import *
from rowlock import geometry
def install(s,m,k,source,srcmeta,names,shared):
    from sacred_stone import finish as complete_lake
    actual=complete_lake(s,m,k)
    print('核对湖面',actual['指纹'],shared['指纹'],flush=True)
    assert actual==shared
    m['水阵远景']=dict(工程=srcmeta['project'],方位='18图初态。17图引桥栏石只取本岛的一套。',**actual)
    assert field(s)==srcmeta['水陆共景']
    fg,stone=rockset()
    bank=fitted_coast(s,m,fg)
    print('海石',bank,flush=True)
    esc=escarpment(s,m,stone)
    print('山径',esc,flush=True)
    air=gradients(s,m)
    floorprint(s,m)
    assert field(s)==shared
    m['溪谷与港湾']=dict(礁滩=bank,谷口=esc,远景材质=air,谷侧处理='保护实走东缘外七十厘米及原入口，浅坡顺树身下沉。左壁岩缝生蕨。')
    bpy.context.view_layer.update()
    return m['溪谷与港湾']


if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    source=D/'shoal09/maze.blend'
    srcm=json.loads((D/'shoal09/maze_scout.json').read_bytes())
    shared=srcm['水陆共景']
    for k in keys:
        _,m,s=load(src,k)
        what=install(s,m,k,source,srcm,None,shared)
        print('装配',k,what,flush=True)
        geometry(s,m)
        persist(folder,k,s,m)
