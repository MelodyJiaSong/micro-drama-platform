from pathlib import Path
import shutil
p=Path(__file__).resolve().parent
def edit(name,pairs):
 f=p/(name+'.py')
 s=f.read_text('utf-8-sig');(p/'trial1'/f.name).write_text(s,'utf-8')
 for a,b in pairs:
  if a not in s:raise Exception(a)
  s=s.replace(a,b)
 f.write_text(s,'utf-8')
edit('roomlib',[
 ("[1.4 if i==axis else 19","[1.96 if i==axis else 15.5"),
 ("(.21,.23),(.38,.49),(.411,.63),(.44,.51),(.51,.885),(.568,1.2),(.63,1.02),(.8,1.97)","(.21,.30),(.38,.50),(.411,.61),(.44,.58),(.51,.858),(.568,1.01),(.63,1.12),(.8,1.51)"),
 ("if style=='wood':\n  rr=","""if style=='wood':
  bs.inputs['Specular IOR Level'].default_value=.22
  # hand-worn discolouration, grain and pore scale are independent
  pore=node('TexNoise',-586,-685);pore.inputs['Scale'].default_value=185;pore.inputs['Detail'].default_value=3.5
  link(co,'Object',pore,'Vector');second=node('Bump',122,-488)
  second.inputs['Strength'].default_value=.232;second.inputs['Distance'].default_value=.00124
  link(pore,'Fac',second,'Height');link(second,'Normal',bump,'Normal')
  rr="""),
 ("rr.inputs['To Max'].default_value=rough-.1","rr.inputs['To Max'].default_value=rough-.166"),
 ("def wood(kind,axis=0):return mat(kind,palette[kind],.46 if kind.startswith('地') else .53,style='wood',axis=axis)","""def wood(kind,axis=0):
 c=col(palette[kind]);y=sum(i*j for i,j in zip(c,[.28,.575,.145]))
 col2=tuple((.767*v+.233*y)*(.81 if kind.startswith('墙')else .92)for v in c)
 return mat(kind,col2,.568 if kind.startswith('地') else .627,style='wood',axis=axis)"""),
 ("'D5C0A3'","'C3B095'"),("'C59248'","'BC8D4D'")])
edit('study',[("  for i in range(n*2):B('书架背板',x-.181,y-length/2+(i+.5)*length/(n*2),.856,.027,length/(n*2)-.002,1.54,'旧',.002)","  for i in range(5):B('架后横枋',x-.181,y,.136+i*.309,.026,length-.053,.051,'旧',.002)"),
 ("if random.random()<.67","if random.random()<.59"),("U(.245,.316)","U(.249,.294)")])
edit('shell_room',[
 ("y+.0005,0,x+.048,y+6.42/32-.0005","y+.0025,0,x+.048,y+6.42/32-.0025"),
 ("*j/n+.0007,6.442,l,a+(b-a)*(j+1)/n-.0007","*j/n+.0025,6.442,l,a+(b-a)*(j+1)/n-.0025"),
 (".004)\n  B('窗台'",".004)\n  B('窗台'"),
 ("k-.0014,top-.0011","k-.002,top-.0027"),
 ("j+.0014,y+.0011","j+.002,y+.0027"),
 ("for z in [1.17,1.38,1.87,2.078]:B","for z in [1.17,1.38,1.87,2.078]:B"),
 (" for x in [.11", " for x in [.11") if False else ("R.light('廊下返光'", """for j in range(6):
  x=.291+j*.473
  B('手触磨光条',x,-1.21,.964,.141,.079,.034,'柜',.001)
 R.light('廊下返光'"""),
 ("55,(1,.762,.55)","129,(1,.872,.716)"),
 ("for side in (0,7.5):","for side in (0,7.5):")])
edit('courtyard',[
 ("# trees catch","""# pale sky behind silhouettes and further roofs. No image textures.
 sky=mat('淡天光','E1E6EB',.86,glow=2.12)
 backdrop=B('天幕',1.44,24.92,8.633,77,.16,31,sky,0);backdrop.visible_shadow=False;backdrop.visible_diffuse=False
 for x,y,angle in [(-10.413,19.662,.28),(14.04,20.87,-.24)]:
  B('远处山墙',x,y,.11,15,2.7,4.81,C['plaster'],.0,(0,0,angle))
  B('远山檐',x,y-.57,2.94,16.18,3.76,.22,C['tile'],.02,(.364,0,angle))
 # trees catch"""),
 ("30500,(1,.754,.524),.15","59210,(1,.782,.564),.093"),
 ("1055,(1,.938,.88)","684,(1,.934,.878)"),
 ("1520,(1,.957,.855)","2380,(1,.949,.858)"),
 ("76,(1,.876,.79)","39,(1,.857,.752)"),
 ("94,(1,.803,.668)","58,(1,.803,.729)"),
 ("109,(1,.936,.836)","56,(1,.932,.859)"),
 ("128,(1,.742,.576)","55,(1,.809,.702)"),
 ("75,(1,.923,.859)","38,(1,.923,.859)"),
 ("R.group('day'", """# atmospheric scatter at the openings
 haze=bpy.data.materials.new('逍 · 窗外薄霭');haze.use_nodes=True
 nt=haze.node_tree;nodes=nt.nodes
 tr=nodes.new('ShaderNodeBsdfTransparent');emit=nodes.new('ShaderNodeEmission')
 emit.inputs['Color'].default_value=(1.0,.917,.774,1);emit.inputs['Strength'].default_value=1.48
 mix=nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.225
 for n,i in [(tr,1),(emit,2)]:nt.links.new(n.outputs[0],mix.inputs[i])
 nt.links.new(mix.outputs[0],nodes.get('Material Output').inputs['Surface'])
 for x in [3.19,5.77]:
  layer=R.mesh('透光窗纱',[(x-.88,6.594,.93),(x+.88,6.594,.93),(x+.88,6.594,2.32),(x-.88,6.594,2.32)],[(0,1,2,3)],haze)
  layer.visible_shadow=False;layer.visible_diffuse=False;layer.hide_viewport=True
 R.group('day'""")])
edit('setup_room',[
 ("2.416,.19,1.405),(2.554,6.28,1.156),17.19","2.232,.61,1.297),(2.651,6.28,1.149),16.88"),
 ("2.838,6.086,1.496),(3.226,.068,1.174),17.8","4.097,6.16,1.451),(3.785,.16,1.104),20.78"),
 ("6.973,3.556,1.406),(.128,3.231,1.15),23.3","6.352,3.741,1.317),(.128,3.331,1.062),24.17"),
 (".845,.895,2.221),(3.825,4.596,1.069),15.6","1.153,2.998,1.799),(4.416,4.80,1.12),14.8"),
 ("2.279,3.570,1.185),(1.635,5.627,.962),25.5","2.132,3.171,1.25),(1.447,5.627,1.145),25.5"),
 ("s.cycles.use_denoising=True\n for k in views:","s.cycles.use_denoising=True;s.render.use_persistent_data=True\n for k in views:")])
f=p/'furniture.py';s=f.read_text('utf8')
edit("furniture",[(s[s.index(' # loosely'):s.index('def west')],""" # settled warm hemp cover, from Blender cloth simulation
 N,M,v,faces=json.loads((w/'fold35.json').read_text())
 q=[]
 for i,(a,b,c) in enumerate(v):
  k=i%(N+1);j=i//(N+1)
  z=max(.468 if 1.1<a<2.239 and 5.281<b<6.301 else .39,c+.002)
  q.append((a,b,z))
 o=R.mesh('亚麻衾',q,faces,C['linen'],smooth=True)
 su=o.modifiers.new('轻柔细褶','SUBSURF');su.levels=2;su.render_levels=2
 o.modifiers.new('棉衾厚度','SOLIDIFY').thickness=.009
 R.pin('薄衾',o)
 for vs in [[j*(N+1)+k for k in range(N+1)]for j in (0,M)]+[[j*(N+1)+k for j in range(M+1)]for k in (0,N)]:
  R.thread('绗边',[q[i]for i in vs],.0035,C['linen'],True)
"""),
 ("R.thread('铜环'","R.thread('铜环'"),
 (".1797,.0017 if j else .398,.398 if j else .0017,.0004",".1801,.0028 if j else .398,.398 if j else .0028,.0007")])

