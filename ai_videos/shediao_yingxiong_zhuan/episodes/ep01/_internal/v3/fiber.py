"""Use CC0 triplanar surface maps in world units, actor materials in local units. Pack every referenced image."""
def stamp_textures():
 images={}
 def tex(name,kind,tree,vector):
  tag=(name,kind)
  if tag not in images:
   file=base/'source/surfaces'/(name+'_'+kind+'.jpg')
   assert file.is_file() and digest(file)==read(file.with_suffix('.json'))['sha256']
   im=bpy.data.images.load(str(file),check_existing=True)
   if kind=='rough':im.colorspace_settings.name='Non-Color'
   if not im.packed_file:im.pack()
   images[tag]=im
  t=tree.nodes.new('ShaderNodeTexImage');t.image=images[tag];t.projection='BOX';t.projection_blend=.32;t.interpolation='Linear';t.extension='REPEAT'
  tree.links.new(vector,t.inputs['Vector'])
  return t.outputs[0]
 for m in list(bpy.data.materials):
  if not m.name.startswith('面料.'):continue
  _,kind,h=m.name.split('.')[:3]
  if kind not in ('silk','linen','wood','earth','leather'):continue
  if kind=='earth'and pl in ('snow','shut','pine'):continue
  name={'linen':'rough_linen','silk':'rough_linen','leather':'rough_linen','wood':'wood_planks'if h in ('A47B54','9E724D','966D48','DAC49B','B49E7F')else 'dark_planks'if h in('513421','472F1C','6D4632')else 'wood_table_001','earth':'forest_floor'}[kind]
  nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
  original=bs.inputs[0].links[0].from_socket;old_rough=bs.inputs['Roughness'].default_value
  coord=nt.nodes.new('ShaderNodeTexCoord')
  mapping=nt.nodes.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY'
  sc={'rough_linen':(2.3,2.3,2.6),'wood_planks':(.542,.541,.546),'wood_table_001':(.712,.69,.424),'dark_planks':(.43,.46,.56),'forest_floor':(.32,.32,.32)}[name]
  mapping.inputs[1].default_value=sc;nt.links.new(coord.outputs['Object'],mapping.inputs[0])
  alb=tex(name,'diff',nt,mapping.outputs[0]);rough=tex(name,'rough',nt,mapping.outputs[0])
  grey=nt.nodes.new('ShaderNodeRGBToBW');nt.links.new(alb,grey.inputs[0])
  # Albedo variation is balanced around the fabric dye, so Li's deep blue and Bao's pale flax remain distinct.
  relative=nt.nodes.new('ShaderNodeMath');relative.operation='MULTIPLY';nt.links.new(grey.outputs[0],relative.inputs[0])
  relative.inputs[1].default_value={'wood_planks':6.4,'wood_table_001':16.6,'dark_planks':6.92,'rough_linen':2.16,'forest_floor':3.81}[name]
  blend=nt.nodes.new('ShaderNodeMixRGB');blend.blend_type='MULTIPLY';blend.inputs[0].default_value=.79 if kind in ('wood','earth')else .66
  nt.links.new(original,blend.inputs[1]);nt.links.new(relative.outputs[0],blend.inputs[2])
  nt.links.new(blend.outputs[0],bs.inputs[0])
  r=nt.nodes.new('ShaderNodeMath');r.operation='MULTIPLY_ADD';r.inputs[1].default_value=.56;r.inputs[2].default_value=old_rough*.49
  nt.links.new(rough,r.inputs[0]);nt.links.new(r.outputs[0],bs.inputs['Roughness'])
  b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.52
  b.inputs['Distance'].default_value=.029 if kind=='wood'else .0021 if kind!='earth'else .116
  nt.links.new(grey.outputs[0],b.inputs['Height'])
  if bs.inputs['Normal'].is_linked:nt.links.new(bs.inputs['Normal'].links[0].from_socket,b.inputs['Normal'])
  nt.links.new(b.outputs['Normal'],bs.inputs['Normal'])
def flame_volume():
 for h in ['F07616','BA280D','FFB13E']:
  m=mat(h);nt=m.node_tree
  bs=nt.nodes.get('Principled BSDF');nt.nodes.remove(bs)
  out=nt.nodes.get('Material Output')
  tc=nt.nodes.new('ShaderNodeTexCoord');noise=nt.nodes.new('ShaderNodeTexNoise')
  noise.inputs['Scale'].default_value=4.1;noise.inputs['Detail'].default_value=3.4
  nt.links.new(tc.outputs['Generated'],noise.inputs['Vector'])
  alpha=nt.nodes.new('ShaderNodeValToRGB');alpha.color_ramp.elements[0].position=.31;alpha.color_ramp.elements[1].position=.653
  nt.links.new(noise.outputs[0],alpha.inputs[0])
  transparent=nt.nodes.new('ShaderNodeBsdfTransparent')
  fire=nt.nodes.new('ShaderNodeEmission');fire.inputs['Color'].default_value=rgba(h);fire.inputs['Strength'].default_value=3.53 if h!='FFB13E'else 6.5
  mix=nt.nodes.new('ShaderNodeMixShader')
  nt.links.new(transparent.outputs[0],mix.inputs[1]);nt.links.new(fire.outputs[0],mix.inputs[2])
  nt.links.new(alpha.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],out.inputs['Surface'])
