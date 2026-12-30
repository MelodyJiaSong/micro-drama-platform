"""用 Blender 的 glTF 导入器回读每一个分级模型，测量路径、门框、接缝。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from walkcheck import *
def check(k,edition):
    base=HERE/edition;folder=base/'levels'/k
    summary=load(folder/'extraction.json')
    assert sha(base/(k+'.blend'))==summary['project']
    layout=load(base/(k+'_layout.json'))
    report={'project':summary['project'],'site':k,'levels':{},'limitations':'LOD1 对位、LOD2 分景、LOD3 地理布置。低级别省略单片瓦和杂草，枝冠取外包体，颜色近似。排演和测量以母工程为准。','errors':[]}
    for level,details in summary['steps'].items():
        if level=='LOD0':
            report['levels'][level]=dict(source=details,opened=sha(base/(k+'_verified.json')),measurement=sha(base/(k+'_walk.json')))
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        file=folder/(level+'.glb');value=sha(file);assert value==details['sha256']
        assert bpy.ops.import_scene.gltf(filepath=str(file),import_pack_images=True)=={'FINISHED'}
        ctx=bpy.context
        counts=Counter()
        for o in ctx.scene.objects:
            if o.type!='MESH':continue
            role=o.get('role',o.name.split('.')[0])
            o['功能']=role
            counts[role]+=len(o.data.loop_triangles)
        if sum(counts.values())!=details['triangles']:report['errors'].append([level,'三角面数不符',details['triangles'],sum(counts.values())])
        ctx.view_layer.update()
        top=BV('walk')
        tag={'sha256':value,'bytes':file.stat().st_size,'meshCount':sum(1 for o in ctx.scene.objects if o.type=='MESH'),'triangles':dict(counts),'spaces':{}}
        for key in layout:
            dif=[];missing=[];peak=(0,None)
            for cell in load_grid(key)['seen']:
                x,y,z=loc(key,*cell)
                ans=top.ray((x,y,z+.75),(0,0,-1),1.5)
                if not ans:missing.append(cell)
                else:
                    diff=abs(ans[0][2]-z);dif.append(diff)
                    if diff>peak[0]:peak=(diff,cell)
            tag['spaces'][key]=dict(samples=len(dif),missed=missing,maxError=peak,percentiles=np.percentile(dif,[50,90,95,99,100]).tolist())
            if missing:report['errors'].append([level,key,'缺地面',len(missing)])
        if k=='temple':
            wall=BV('hard',lambda o:o['功能']in ('wall','overhead'))
            arcs=[]
            for x in [-.768,0,.768]:
                for z in [.15,1.137,1.89,2.134]:
                    q=wall.ray((x,-.624,z),(0,1,0),1.64)
                    if q:arcs.append([x,z,q[1]])
            sides=[]
            for d in [(-1,0,0),(1,0,0),(0,0,1)]:
                row=wall.ray((0,0,1),d,4.)
                sides.append(row[2]if row else None)
            tag['door']=dict(actual=sides,block=arcs)
            if arcs or None in sides:report['errors'].append([level,'门洞',sides,arcs])
        report['levels'][level]=tag
        stamp(level,k,tag['meshCount'],[(q,len(y['missed']),round(y['maxError'][0],4))for q,y in tag['spaces'].items()],tag.get('door'))
    dump(folder/'checked.json',report)
    stamp(k,report['errors'])
if __name__=='__main__':
    ed,*keys=sys.argv[sys.argv.index('--')+1:]
    for k in keys:check(k,ed)

