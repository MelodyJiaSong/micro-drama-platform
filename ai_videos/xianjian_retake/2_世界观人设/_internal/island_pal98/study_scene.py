"""独立打开勘景文件，逐件测量，供造型与干涉修正。"""
import sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from levels import *
def study(v,k):
 folder,m,s=load(v,k)
 target=D/'reconciliation'/v
 target.mkdir(parents=True,exist_ok=True)
 log={};summary={};units={}
 for o in s.objects:
    name=o.name
    prefix=name.split('.')[0]
    if o.type not in ('MESH','FONT','CURVE','SURFACE'):continue
    tag=o.get('part','')
    brief=summary.setdefault(tag,{})
    brief[prefix]=brief.get(prefix,0)+1
    if not tag.startswith(('blocking','tomb','palace','outside','vow','stonegate','lotus','maze.mercy','pill','clearwell','hallway')) and not o.get('layout_ref'):continue
    if brief[prefix]>2 and not (tag.startswith(('blocking','palace','vow','pill','clearwell','hallway'))or name.startswith(('莲座底','树干','林后','石灯','落叶','火焰','枝干')))and not o.get('layout_ref'):continue
    c=[o.matrix_world@Vec(p)for p in o.bound_box]
    l,h=[[round(op(p[j]for p in c),6)for j in range(3)]for op in(min,max)]
    record=dict(part=tag,g=o.data.name,pos=list(o.matrix_world.translation),size=list(o.dimensions),lo=l,hi=h,mid=[round((i+j)*.5,5)for i,j in zip(l,h)],coll=[c.name for c in o.users_collection],mat=[a.material.name if a.material else ''for a in o.material_slots],mods=[(z.name,z.type)for z in o.modifiers],label=o.get('layout_ref'),scale=list(o.scale),local=list(o.rotation_euler),parent=o.parent.name if o.parent else '',type=o.type)
    if o.type=='MESH':
        record.update(M=len(o.data.vertices),P=len(o.data.polygons))
        if name in ('树干','矮碑','碑心','跪垫','铜炉','木匣','落叶','胸腹','覆土','烛焰','座足','腿','足','头','侧帷','枝干','林后缓坡'):
            record['pts']=[list(p.co)for p in list(o.data.vertices)[:32]]
    log[name]=record
 for mat in bpy.data.materials:
    if not mat.users:continue
    tree=mat.node_tree
    units[mat.name]=dict(tint=list(mat.diffuse_color),props=list(mat.keys()),shaders=[n.type for n in tree.nodes]if tree else [],source=mat.get('扫描'))
 save(target/(k+'_inspect.json'),dict(instance=k,project=m['project'],parts=summary,details=log,mats=units,collections=[c.name for c in bpy.data.collections]))
 print('测绘完成',k,len(log),len(summary),len(units),flush=True)
if __name__=='__main__':
 for a in sys.argv[sys.argv.index('--')+1:]:study(*a.split(':'))
