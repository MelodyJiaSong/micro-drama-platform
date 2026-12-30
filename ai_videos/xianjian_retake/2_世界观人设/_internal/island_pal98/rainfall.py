"""以湿石样板调整堤口砾石与机关台。只改砂浆湿面和石子尺度，不动阵心、落点或机关高度。"""
import sys,os,json,hashlib
sys.path.insert(0,os.path.dirname(__file__))
import bpy
from levels import load,persist,D
from fenlight import field
from niche import objects
from littoral import title

def adjust(mat,dock):
    assert mat.get('密嵌石') and '卵砾入水'not in mat,mat.name
    tree=mat.node_tree;ns=tree.nodes;join=tree.links.new
    bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
    old=mat['粒距_米']
    assert abs(old-1/(17.544 if dock else 13.31))<.00001,old
    nscale=24.81 if dock else 20.27
    vor=[n for n in ns if n.type=='TEX_VORONOI'and n.label=='天然石子分区']
    assert len(vor)==2
    for n in vor:n.inputs['Scale'].default_value=nscale
    b=next(n for n in ns if n.type=='BUMP'and n.label=='卧砾高差')
    b.inputs['Strength'].default_value=.408;b.inputs['Distance'].default_value=.00275
    swatch=next(n for n in ns if n.label=='砾料分色').outputs[0]
    # 河卵石吸水后白色石粒只零星出现在深色石料间；砂浆和新旧苔痕仍由原世界坐标控制。
    layer=ns.new('ShaderNodeValToRGB');r=layer.color_ramp;r.interpolation='EASE'
    layer.label='湿砾深浅与零星石英';layer.location=(-777,3360)
    r.elements[0].position=.0;r.elements[0].color=(.115,.143,.16,1)
    r.elements[1].position=1.;r.elements[1].color=(.478,.423,.392,1)
    for p,color in [(.22,(.232,.177,.147,1)),(.375,(.137,.134,.121,1)),(.554,(.188,.197,.213,1)),(.68,(.381,.235,.117,1)),(.764,(.118,.109,.111,1)),(.94,(.238,.207,.196,1)),(.987,(.288,.271,.261,1))]:r.elements.new(p).color=color
    join(swatch,layer.inputs[0])
    sock=bs.inputs['Base Color']
    mult=ns.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.label='吸水石胎'
    mult.location=(69,2484);mult.inputs[0].default_value=1.
    join(sock.links[0].from_socket,mult.inputs[1]);join(layer.outputs[0],mult.inputs[2])
    join(mult.outputs[0],sock)
    # 斜射时避免整面石子亮成大片白斑，保留粒中心的高光与石缝中的暗部。
    spec=bs.inputs['Roughness']
    n=ns.new('ShaderNodeMath');n.operation='MULTIPLY_ADD';n.location=(105,1412);n.label='雨后粗面散光'
    n.inputs[1].default_value=.574;n.inputs[2].default_value=.355
    join(spec.links[0].from_socket,n.inputs[0]);join(n.outputs[0],spec)
    for key,value in [('Specular IOR Level',.097),('Coat Weight',.011),('Coat Roughness',.325),('IOR',1.384)]:
        assert not bs.inputs[key].is_linked,key
        bs.inputs[key].default_value=value
    mat['粒距_米']=1/nscale;mat['卵砾入水']=True
    return dict(材质=mat.name,原粒距=old,新粒距=1/nscale,凹凸米=.00275)

def wet(s,m,k):
    pl=[o for o in objects(s,'maze.platforms')if title(o)=='石阵心']
    assert len(pl)==13
    first=pl[0].material_slots[0].material
    assert all(o.material_slots[0].material==first for o in pl)
    allmat=[adjust(first,False)]
    ramp=[o for o in objects(s,'maze.neck') if title(o)=='烟青铺板' and o.material_slots[0].material.get('密嵌石')]
    assert len(ramp)==m['堤岸砾面']['堤面段数'],len(ramp)
    m['堤岸砾面']['阵台粒距米']=allmat[0]['新粒距']
    if ramp:
        second=ramp[0].material_slots[0].material
        assert all(o.material_slots[0].material==second for o in ramp)
        allmat.append(adjust(second,True));m['堤岸砾面']['石堤粒距米']=allmat[1]['新粒距']
    result=field(s)
    before=(m.get('水陆共景')or m['水阵远景'])['指纹']
    assert before==result['指纹'],(before,result['指纹'])
    m['堤岸砾面']['湿石校准']=allmat
    print('水陆几何、材质',k,before,allmat,flush=True)
    if k.startswith('island'):
        new=json.loads((D/'shoal11/maze_scout.json').read_bytes())
        assert before==new['水陆共景']['指纹']
        m['水阵远景']['工程']=new['project']
    return result

if __name__=='__main__':
    source,dst,*keys=sys.argv[sys.argv.index('--')+1:]
    dest=D/dst;dest.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(source,k);wet(s,m,k)
        if k.startswith('island'):
            from framed_boat import coverage
            m['舟身入画']=coverage(s,m)
        persist(dest,k,s,m)
