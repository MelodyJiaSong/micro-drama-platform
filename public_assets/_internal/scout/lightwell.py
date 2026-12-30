"""Physical scattering in the light well. Volume-only geometry stays out of the mesh preview."""
from math import radians
import bpy
from mathutils import Vector
from palette import rgb
from surfaces import finish


def humid_air(s):
    grid=bpy.data.volumes.new('池中水汽')
    haze=bpy.data.objects.new('水汽 · 随光照变化',grid)
    s.scene.collection.objects.link(haze)
    haze['说明']='密度较低的体积散射。关闭渲染可单独检查池面、石拱和窗井。'
    mat=bpy.data.materials.new('水汽 · 真实体积')
    if not mat.node_tree:mat.use_nodes=True
    n=mat.node_tree.nodes
    link=mat.node_tree.links.new
    n.clear()
    out=n.new('ShaderNodeOutputMaterial')
    out.location=(220,0)
    scatter=n.new('ShaderNodeVolumeScatter')
    scatter.location=(-145,0)
    scatter.inputs['Color'].default_value=(.82,.908,.99,1.)
    scatter.inputs['Anisotropy'].default_value=.21
    attr=n.new('ShaderNodeAttribute')
    attr.attribute_name='density'
    attr.location=(-441,0)
    link(attr.outputs['Fac'],scatter.inputs['Density'])
    link(scatter.outputs[0],out.inputs['Volume'])
    grid.materials.append(mat)
    modifier=haze.modifiers.new('初春湿度','NODES')
    graph=bpy.data.node_groups.new('水雾 · 仅限两池上空','GeometryNodeTree')
    modifier.node_group=graph
    graph.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    output=graph.nodes.new('NodeGroupOutput')
    output.location=(352,0)
    cube=graph.nodes.new('GeometryNodeVolumeCube')
    cube.location=(-158,0)
    cube.inputs['Min'].default_value=(-9.171,.032,-.323)
    cube.inputs['Max'].default_value=(9.171,30.056,11.782)
    cube.inputs['Density'].default_value=.0033
    for x,k in zip('XYZ',[46,75,30]):
        cube.inputs['Resolution '+x].default_value=k
    apply=graph.nodes.new('GeometryNodeSetMaterial')
    apply.inputs['Material'].default_value=mat
    apply.location=(112,0)
    graph.links.new(cube.outputs[0],apply.inputs[0])
    graph.links.new(apply.outputs[0],output.inputs[0])
    return haze


def patina(s):
    finish(s,'cistern')
    for o in s.scene.objects:
        if o.type!='LIGHT':continue
        if o.data.type=='SUN':
            o.data.energy=7.1
            o.data.angle=radians(1.39)
        if o.name.startswith('检修门光'):
            o.data.energy=136
            o.location.y=30.495
        if o.name.startswith('门外漫射'):
            o.data.energy=248
        if o.name.startswith('井口冷光'):
            o.data.energy=526
            o.data.size=1.238
            o.location.z=12.746
    humid_air(s)
    beam=bpy.data.lights.new('穿过天井的一束光',type='SPOT')
    beam.color=rgb('f5fafe')
    beam.energy=29156
    beam.spot_size=radians(8.6)
    beam.spot_blend=.215
    beam.shadow_soft_size=.069
    o=bpy.data.objects.new('光井天光',beam)
    o.location=(3.543,8.604,13.759)
    o.rotation_euler=(Vector((-1.861,10.712,-.197))-o.location).to_track_quat('-Z','Y').to_euler()
    s.scene.collection.objects.link(o)
    s.scene.cycles.volume_bounces=1
