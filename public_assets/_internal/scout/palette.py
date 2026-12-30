"""Embedded metre-based materials for scouting. Colours use sRGB hex."""
import bpy

# label, deep colour, high colour, texture interval in metres, roughness, metallic, bump in metres
RECIPES = {
    'rock': ('风化页岩','343a3c','72716a',1.1,.82,0,.022),
    'stone': ('灰片石','665e56','b5aa98',.57,.78,0,.014),
    'warm': ('暖石灰岩','a18f72','d8c9a4',.54,.69,0,.012),
    'lime': ('浅灰砂浆','b9ae96','e7dfce',.52,.78,0,.009),
    'white': ('白色抹面','dad6c4','f1eee0',.33,.68,0,.005),
    'brick': ('陶土砖','7e3d29','c06a45',.23,.88,0,.006),
    'red': ('含铁砂岩','57302a','ae684b',.82,.78,0,.022),
    'basalt': ('暗色玄武岩','252c31','59626a',.75,.86,0,.028),
    'char': ('烧结岩壳','202027','494143',.63,.90,0,.032),
    'wet': ('湿石潮斑','262e2c','62675e',.67,.34,0,.008),
    'slate': ('灰瓦','384246','637071',.37,.58,0,.005),
    'road': ('石板路','786d5a','bfae92',.43,.66,0,.008),
    'soil': ('夯土','69513a','917459',.47,.92,0,.02),
    'silt': ('淤泥','302722','745547',.36,.68,0,.025),
    'sand': ('砂砾','a07851','cfb586',.65,.9,0,.021),
    'moss': ('厚苔','304124','71843b',.23,.94,0,.03),
    'leaf': ('青叶','214439','638551',.19,.81,0,.009),
    'herb': ('嫩叶','5b712d','a0ae56',.16,.79,0,.008),
    'turf': ('草坡','4c582c','938953',.8,.95,0,.028),
    'reed': ('枯苇','79512c','cb984a',.28,.91,0,.005),
    'autumn': ('秋叶','82411c','d0963c',.15,.91,0,.009),
    'grass': ('麦草','917c45','d6bb7b',.5,.88,0,.019),
    'paper': ('楮纸','d3ba8e','f9efda',.059,.8,0,.0007),
    'canvas': ('粗亚麻','ad865f','e0c393',.014,.84,0,.001),
    'water': ('深水','143941','407575',1.7,.17,.12,.004),
    'shallows': ('浅水','41686a','87a4a1',1.55,.2,.11,.006),
    'foam': ('流白','96bbbf','dfefec',.35,.3,0,.009),
    'snow': ('积雪','b5cadd','ffffff',.36,.74,0,.018),
    'ice': ('冰层','6c94ae','cadae8',.53,.36,.08,.008),
    'bark': ('树皮','35291f','644d36',.25,.85,0,.015),
    'wood': ('栗木','502f20','875735',.18,.64,0,.002),
    'cedar': ('杉木','765030','c29461',.16,.59,0,.002),
    'beam': ('焦油木','2d231a','584033',.21,.56,0,.003),
    'drift': ('漂流木','877765','c1b29a',.15,.71,0,.003),
    'iron': ('锻铁','212831','535456',.09,.51,.72,.0012),
    'green': ('磨损青漆','285151','487375',.13,.51,.21,.002),
    'brass': ('磨旧黄铜','6a4624','c9a65e',.092,.37,.78,.0006),
    'patina': ('铜绿','30483f','628271',.16,.56,.53,.0014),
    'glass': ('窗格','3b5960','b4c9c2',1.7,.22,.26,.0002),
    'fire': ('窑膛','c9460e','f6a333',.22,.54,0,.01),
    'amber': ('纸灯','dc9549','ffdb87',.073,.51,0,.001),
}


def rgb(code):
    def linear(x):
        return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return tuple(linear(int(code[i:i+2],16)/255) for i in (0,2,4))


def material(key, axis=2):
    label, deep, light, span, rough, metal, depth = RECIPES[key]
    grain = key in {'wood','beam','cedar','bark','drift','reed'}
    name = label + (' · '+'XYZ'[axis] if grain else '')
    if (found:=bpy.data.materials.get(name)):
        return found
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    mat['纹理间距_m'] = span
    mat['类别'] = key
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    base = nodes.get('Principled BSDF')
    if not base:
        base = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    def node(t,x,y=0):
        result=nodes.new('ShaderNode'+t)
        result.location=(x,y)
        return result
    base.location=(250,230)
    next(n for n in nodes if n.type=='OUTPUT_MATERIAL').location=(650,230)
    lo,hi=rgb(deep),rgb(light)
    mat.diffuse_color=tuple(a*.48+b*.52 for a,b in zip(lo,hi))+(1,)
    mat.metallic=metal
    mat.roughness=rough
    base.inputs['Metallic'].default_value=metal
    base.inputs['Base Color'].default_value=mat.diffuse_color
    base.inputs['Roughness'].default_value=rough
    coord=node('TexCoord',-1070,80)
    vec=coord.outputs['Object']
    if grain or key in ('water','foam','shallows','red'):
        mapping=node('Mapping',-850,80)
        scale=[1.,1.,1.]
        if grain:
            scale[axis]=.09
        elif key=='red':
            scale=[.36,.42,2.7]
        else:
            scale=[.5,1.8,.25]
        mapping.inputs['Scale'].default_value=scale
        link(vec,mapping.inputs['Vector'])
        vec=mapping.outputs['Vector']
    noise=node('TexNoise',-620,210)
    noise.noise_dimensions='4D'
    rnd=node('ObjectInfo',-1100,-327)
    jitter=node('Math',-821,-333)
    jitter.operation='MULTIPLY'
    jitter.inputs[1].default_value=31.79
    link(rnd.outputs['Random'],jitter.inputs[0])
    link(jitter.outputs[0],noise.inputs['W'])
    noise.inputs['Scale'].default_value=(3.76 if grain else 1.6)/span
    noise.inputs['Detail'].default_value=5
    noise.inputs['Roughness'].default_value=.66
    link(vec,noise.inputs['Vector'])
    ramp=node('ValToRGB',-310,270)
    for stop,col,at in zip(ramp.color_ramp.elements,[lo,hi],[.27,.69]):
        stop.color=(*col,1)
        stop.position=at
    link(noise.outputs['Fac'],ramp.inputs['Fac'])
    link(ramp.outputs['Color'],base.inputs['Base Color'])
    scatter=node('MapRange',-300,-20)
    scatter.inputs['To Min'].default_value=max(rough-.12,.06)
    scatter.inputs['To Max'].default_value=min(rough+.13,.99)
    link(noise.outputs['Fac'],scatter.inputs['Value'])
    link(scatter.outputs['Result'],base.inputs['Roughness'])
    relief=node('Bump',-20,-180)
    relief.inputs['Distance'].default_value=depth
    relief.inputs['Strength'].default_value=.43
    link(noise.outputs['Fac'],relief.inputs['Height'])
    link(relief.outputs['Normal'],base.inputs['Normal'])
    if 'Coat Weight' in base.inputs and key in {'water','shallows','wet','glass','wood','cedar','green','patina'}:
        base.inputs['Coat Weight'].default_value=.32 if key in {'water','shallows','wet'} else .09
        base.inputs['Coat Roughness'].default_value=.16 if key!='wood' else .43
    if key=='paper':
        base.inputs['Emission Color'].default_value=(*hi,1)
        base.inputs['Emission Strength'].default_value=.19
        if 'Sheen Weight' in base.inputs:
            base.inputs['Sheen Weight'].default_value=.20
    if grain or key in {'stone','road','lime','red','warm','rock','wet','brick','basalt','water','shallows'}:
        # On top of the coarse relief add fine pores/ripples scaled to the actual material.
        tiny=node('TexNoise',-590,-472)
        tiny.inputs['Scale'].default_value=(148 if grain else (18 if key in {'water','shallows'} else 62))
        tiny.inputs['Detail'].default_value=3
        tiny.inputs['Roughness'].default_value=.71
        link(vec,tiny.inputs['Vector'])
        micro=node('Bump',-220,-489)
        micro.inputs['Distance'].default_value=.00054 if grain else .0012
        micro.inputs['Strength'].default_value=.45
        link(tiny.outputs['Fac'],micro.inputs['Height'])
        link(micro.outputs['Normal'],relief.inputs['Normal'])
    if key in {'fire','amber'}:
        base.inputs['Emission Color'].default_value=(*hi,1)
        base.inputs['Emission Strength'].default_value=3 if key=='fire' else 1.25
    return mat
