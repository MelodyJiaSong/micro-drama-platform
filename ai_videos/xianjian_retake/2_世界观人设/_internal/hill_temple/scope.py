"""读取候选工程实际视线首交点，追踪远山截面与草叶。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from walkcheck import *
def cross(file,keys):
    bpy.ops.wm.open_mainfile(filepath=str(HERE/file))
    s=bpy.context.scene;deps=bpy.context.evaluated_depsgraph_get()
    for k in keys:
        lens=s.objects[k]
        d=np.array(lens.matrix_world.to_quaternion().to_matrix())
        pos=lens.matrix_world.translation
        sg=36/lens.data.lens
        triples=[]
        for y in [.29,.39,.433,.469,.486,.512,.543,.585,.64,.699]:
            for x in [.152,.275,.586,.666,.708,.745,.789,.815,.879,.945,.972]:
                vec=V(d@np.array([(x-.5)*sg,(.5-y)*sg*(9/16),-1])).normalized()
                hit,q,normal,index,ob,mat=s.ray_cast(deps,pos,vec,distance=1100)
                triples.append([x,y,ob.name if ob else None,[round(v,3)for v in q],index])
        dump(WORK/Path(file).stem/Path(file).parent.name/('cross_'+k+'.json'),triples)
if __name__=='__main__':cross(*(lambda a:(a[0],a[1:]))(sys.argv[sys.argv.index('--')+1:]))

