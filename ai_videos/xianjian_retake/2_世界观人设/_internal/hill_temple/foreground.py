"""查实际渲染中的斑点和潜在悬空面。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from walkcheck import *
def inspect(site,version,*queries):
    bpy.ops.wm.open_mainfile(filepath=str(HERE/version/(site+'.blend')),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    deps=bpy.context.evaluated_depsgraph_get()
    for query in queries:
        key,*centers=query.split('/')
        cam=s.objects[key];M=cam.matrix_world
        h=cam.data.sensor_width/cam.data.lens
        for pair in centers:
            x,y=map(float,pair.split(','))
            box={}
            for dx in range(-4,5):
                for dy in range(-4,5):
                    vx=x+.003*dx;vy=y+.003*dy
                    d=M.to_quaternion()@V(((vx-.5)*h,(.5-vy)*h*.5625,-1))
                    hit,q,n,idx,obj,mat=s.ray_cast(deps,M.translation,d,distance=1650)
                    if not obj:continue
                    box.setdefault(obj.name,[]).append([list(q),idx])
            r={n:(len(lst),lst[0])for n,lst in box.items()};stamp(key,pair,r)
            path=WORK/site/version/(key+'_'+pair+'.json')
            dump(path,box)
if __name__=='__main__':inspect(*sys.argv[sys.argv.index('--')+1:])
