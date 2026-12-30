"""把浸湿的接缝转为桥板两端的同面吸水率变化，实走踏面不保留额外垫条。"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from spanfinish import *
def endgrain(mat):
    tex=mat.copy();tex.name=mat.name+' · 湿边'
    n=tex.node_tree.nodes;link=tex.node_tree.links.new
    base=next(i for i in n if i.type=='BSDF_PRINCIPLED')
    def shader(kind,x,y):
        b=n.new(kind);b.location=(x,y);return b
    u=shader('ShaderNodeTexCoord',-490,1263)
    c=shader('ShaderNodeSeparateXYZ',-268,1263);link(u.outputs['Generated'],c.inputs[0])
    ramp=shader('ShaderNodeValToRGB',-46,1263)
    ramp.color_ramp.interpolation='EASE'
    for i,v in enumerate(ramp.color_ramp.elements):v.color=(1,1,1,1)
    for a,b in [(.003,.89),(.009,.411),(.035,.17),(.051,0),(.949,0),(.965,.17),(.991,.411),(.997,.89)]:
        f=ramp.color_ramp.elements.new(a);f.color=(b,b,b,1)
    link(c.outputs['Y'],ramp.inputs['Fac'])
    col=shader('ShaderNodeMixRGB',311,1263);col.blend_type='MULTIPLY'
    col.inputs[2].default_value=(.11,.149,.143,1)
    link(ramp.outputs[0],col.inputs[0])
    link(base.inputs['Base Color'].links[0].from_socket,col.inputs[1]);link(col.outputs[0],base.inputs['Base Color'])
    gloss=shader('ShaderNodeMath',312,1047);gloss.operation='MULTIPLY';gloss.inputs[1].default_value=.124;link(ramp.outputs[0],gloss.inputs[0])
    out=shader('ShaderNodeMath',493,1088);out.operation='SUBTRACT';out.use_clamp=True
    link(base.inputs['Roughness'].links[0].from_socket,out.inputs[0]);link(gloss.outputs[0],out.inputs[1]);link(out.outputs[0],base.inputs['Roughness'])
    return tex
def wet(s,m):
    cover=[o for o in objects(s,'lotus.design') if o.name.startswith('桥面阴刻 · 湿缝')]
    assert len(cover)==35,len(cover)
    remove(cover)
    mapping={};keys=[]
    for a,b,board in m['长桥踏石']:
        o=s.objects[board];mat=o.active_material
        if mat.name not in mapping:mapping[mat.name]=endgrain(mat)
        put(o,mapping[mat.name]);keys.append([board,round(a[1],5),round(b[1],5)])
    m['接缝有水']=dict(石面=keys,板端渐变='沿每块板材长度的前后5.1%由浅湿过渡到中缝深色，降低粗糙度。')
    print('桥板',len(keys),len(mapping),flush=True)
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k);wet(s,m);persist(folder,k,s,m)
