"""每段劈柴的年轮轴不同。仅用于木芯断面，保留实际劈木的碰撞外形。"""
import bpy
def growth(material):
 tree=material.node_tree;nodes=tree.nodes;links=tree.links
 def node(t,x,y):
  q=nodes.new('ShaderNode'+t);q.location=(x,y);return q
 def wire(a,v,b,f):links.new(a.outputs[v],b.inputs[f])
 bs=nodes.get('Principled BSDF')
 prev=bs.inputs['Base Color'].links[0].from_node
 old=bs.inputs['Normal'].links[0].from_node
 attr=node('Attribute',-930,720);attr.attribute_name='树心'
 wave=node('TexWave',-670,750);wave.wave_type='RINGS';wave.rings_direction='Z';wave.wave_profile='SIN'
 wave.inputs['Scale'].default_value=6.2;wave.inputs['Distortion'].default_value=2.7
 wave.inputs['Detail'].default_value=2.6;wave.inputs['Detail Scale'].default_value=1.168
 wave.inputs['Detail Roughness'].default_value=.628
 wire(attr,'Vector',wave,'Vector')
 shading=node('ValToRGB',-393,710);r=shading.color_ramp
 r.elements[0].color=(.424,.336,.249,1);r.elements[0].position=.036
 r.elements[1].color=(1.,.964,.901,1);r.elements[1].position=.386
 wire(wave,'Fac',shading,'Fac')
 combine=node('MixRGB',84,655);combine.blend_type='MULTIPLY';combine.inputs['Fac'].default_value=.584
 wire(prev,'Color',combine,1);wire(shading,'Color',combine,2);wire(combine,'Color',bs,'Base Color')
 fresh=node('Bump',303,-408);fresh.inputs['Distance'].default_value=.000238;fresh.inputs['Strength'].default_value=.279
 wire(old,'Normal',fresh,'Normal');wire(wave,'Fac',fresh,'Height');wire(fresh,'Normal',bs,'Normal')
def endgrain(obj,count,along,rng):
 me=obj.data;attr=me.attributes.new(name='树心',type='FLOAT_VECTOR',domain='CORNER')
 for f in me.polygons:
  if f.material_index<count:continue
  co=[me.vertices[i].co for i in f.vertices]
  a=0 if along else 1
  # A riven billet often has its annual-ring centre beyond the exposed piece.
  u=sum(pt[a]for pt in co)/len(co)+rng.uniform(-.106,.093)
  v=sum(pt.z for pt in co)/len(co)+rng.uniform(-.117,.112)
  freq=rng.uniform(6.51,11.27);oval=rng.uniform(.873,1.17)
  for ix,q in zip(f.loop_indices,co):attr.data[ix].vector=((q[a]-u)*freq,(q.z-v)*freq*oval,0)
 me.update()

