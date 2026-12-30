from code import *
p=Path(__file__).resolve().parents[4]/'2_世界观人设/_internal/stages/tower05.py'
edit(p,('col=bpy.data.collections.new',"""for o in list(sc.objects):
 if o.name.startswith('层峦风雪'):
  if o.name.endswith('雪'):
   bpy.data.objects.remove(o,do_unlink=True);continue
  if len(o.data.vertices)>2000:
   for pt in o.data.vertices:
    if pt.co.y < -17:pt.co.z=min(pt.co.z,.38)
   m=o.modifiers.new('融雪坡','SUBSURF');m.levels=1;m.render_levels=2
   noise=bpy.data.textures.new('山岩节理','CLOUDS');noise.noise_scale=.79
   m=o.modifiers.new('岩面','DISPLACE');m.strength=.76;m.texture=noise
   mat=o.data.materials[0].copy();o.data.materials[0]=mat
   tree=mat.node_tree;n=tree.nodes;conn=tree.links.new
   g=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');conn(g.outputs['Normal'],sep.inputs[0])
   noise=n.new('ShaderNodeTexNoise');conn(g.outputs['Position'],noise.inputs[0]);noise.inputs['Scale'].default_value=1.13
   add=n.new('ShaderNodeMath');add.operation='ADD';conn(sep.outputs['Z'],add.inputs[0]);conn(noise.outputs[0],add.inputs[1])
   ramp=n.new('ShaderNodeValToRGB');conn(add.outputs[0],ramp.inputs[0])
   ramp.color_ramp.elements[0].position=.67;ramp.color_ramp.elements[0].color=(.035,.072,.082,1)
   ramp.color_ramp.elements[1].position=.97;ramp.color_ramp.elements[1].color=(.69,.75,.81,1)
   conn(ramp.outputs[0],n.get('Principled BSDF').inputs[0])
col=bpy.data.collections.new"""),('(-15,-37,11),(0,3,14.69),24','(-13,-36,15.6),(0,3,14.42),23'))

