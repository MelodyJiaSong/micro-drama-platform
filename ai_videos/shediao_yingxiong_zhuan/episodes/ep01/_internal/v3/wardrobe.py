def tuft(n,p,at,axes,palette,N=1050,L=.026,fall=.8):
 rng=random.Random(1067+N);vs=[];fs=[];mi=[]
 # tapered ribbons in tangent frame are rooted on an ellipsoid
 for i in range(N):
  a=rng.random()*2*pi;phi=math.acos(rng.uniform(-1,1));u=cos(a)*sin(phi);v=sin(a)*sin(phi);w=cos(phi)
  seed=Vector((u*axes[0],v*axes[1],w*axes[2]))
  x=Vector((-sin(a),cos(a),0))*rng.uniform(.0016,.0039)
  y=Vector((u,v,w))
  delta=Vector((u+.18*rng.uniform(-1,1),v+.15*rng.uniform(-1,1),w-fall))*L*rng.uniform(.45,1.24)
  b=len(vs);vs+= [seed-x,seed+x,seed+.46*delta+x*.55+y*L*.24,seed+.46*delta-x*.55+y*L*.24,seed+delta]
  fs.extend([(b,b+1,b+2,b+3),(b+3,b+2,b+4)]);mi.extend([rng.randrange(len(palette))]*2)
 m=bpy.data.meshes.new(n);m.from_pydata(vs,[],fs);m.polygons.foreach_set('use_smooth',[True]*len(fs))
 for col in palette:m.materials.append(mat(col))
 m.polygons.foreach_set('material_index',mi)
 return add(n,m,p,at)
def folds(ob,amp=.017,scale=17,skirt=False):
 for pt in ob.data.vertices:
  x,y,z=pt.co
  theta=math.atan2(y,x)
  a=1+amp*(cos(theta*scale+2.5*z)+.36*sin(theta*29-7.7*z)+.32*cos(theta*9+.28*sin(15*z)))*min(1,.24+(-2*z if skirt else .8))
  pt.co.x=x*a;pt.co.y=y*a
  pt.co.z+=.0036*(sin(5*theta+.14*z)+cos(11*theta+z*1.78))
 ob.data.update()
 return ob
def cape(k,b,coat,edge):
 # full mantle with open front and split sides
 n=64;pts=[];fs=[]
 for j,(z,x,y,offset,gap) in enumerate([(.524,.117,.104,.036,.93),(.49,.263,.203,.025,.805),(.429,.328,.229,.042,.71),(.266,.328,.225,.062,.91),(-.064,.349,.246,.144,1.04),(-.474,.425,.247,.241,1.11),(-.71,.49,.249,.317,1.13)]):
  for i in range(n):
   a=gap+(2*pi-2*gap)*i/(n-1)
   d=1+(.012+j*.005)*(sin(a*13+j*.096)+cos(a*21-j*.059))
   x1=x*sin(a)*d;y1=-y*cos(a)*d+offset
   pts.append((x1,y1,z+.009*sin(a*7.4)+.007*cos(a*14)+.11*(j/6)**2*cos(a)))
   if j and i:
    q=j*n+i;fs.append((q-n-1,q-n,q,q-1))
 m=bpy.data.meshes.new('斗篷');m.from_pydata(pts,[],fs);m.polygons.foreach_set('use_smooth',[True]*len(fs));m.materials.append(mat(coat))
 obj=add('斗篷',m,b);mo=obj.modifiers.new('勾边厚度','SOLIDIFY');mo.thickness=.004
 for idx in (0,n-1):cable('斗篷滚边',b,[pts[j*n+idx]for j in range(7)],.011,edge)
 if k==7:
  for i in range(1,n-1):
   seg=pts[n+i:5*n:n]
   for f in range(3):
    shifted=[(x+.008*f,y+.001*f,z-.012*f+.009*math.sin(i))for x,y,z in seg]
    cable('蓑草',b,shifted,.0054,['66492F','614229','755637','95724D'][(i+f)%4],[.78,1,.7,.09])
def wintergear(k,body,head,edge,coat):
 if k==7:
  hat=loft('斗笠',body,(.021,.225,.302),[(.011,.307,.307),(.028,.293,.293),(.165,.043,.043)],'876638',48)
  hat.rotation_euler.x=radians(-89)
 if k<=9: 
  # double rolled collar, inner bone-coloured stripe and outer crossed lapels
  folds(loft('袍领',body,(0,0,0),[(.454,.171,.158),(.532,.106,.11),(.552,.087,.09)],coat,42),.02)
  for x in [-1,1]:
   cable('袍缘',body,[(x*.091,-.005,.538),(x*.079,-.114,.503),(x*.041,-.154,.436),(-x*.011,-.165,.381)],.016,'C2B191',[1,1.41,1.12,.82])
  cable('滚边',body,[(-.094,-.032,.528),(-.09,-.12,.491),(.009,-.167,.376),(.153,-.093,.221),(.132,-.107,.143)],.016,edge,[1.13,1.2,1.08,.84,.74])
  cable('袍缘',body,[(-.093,-.039,.525),(-.096,-.132,.487),(.007,-.182,.374),(.151,-.099,.216),(.134,-.111,.142)],.004,'A78967')
  # long waist knot and leather hanging ties
  for m in range(2):cable('绦带',body,[(-.142,-.095,.083),(-.161,-.096,.034),(-.179,-.122,-.081),(-.167-.02*m,-.123-.019*m,-.217-.026*m)],.014,edge,[.97,1,.75,.45])
 if k==6 and pl=='shed':
  cable('裹布',body,[(-.156,.051,.481),(-.172,-.024,.53),(-.106,-.135,.46),(.056,-.155,.312)],.029,'BDAF99')
 if k==4:
  for x in [-1,1]:cable('旧襟',body,[(x*.093,-.005,.542),(x*.14,-.075,.472),(x*.156,-.11,.242)],.017,'706154')
 if k==5 and pl in ('yard','guo','raid','road'):
  folds(loft('外袍',body,(0,-.014,0),[(.007,.19,.164),(.122,.186,.163),(.232,.172,.154)],'48495B',32),.021)
 if k==7:
  cape(k,body,'594735','825935')
 if k==3 and pl not in ('bank','inn','yard','grove'):
  for a in [-1,1]:
   o=oval('貂领',body,(a*.117,-.011,.498),(.13,.186,.081),'6A513B');o.rotation_euler.y=a*.24
   tuft('毛边',o,(0,0,0),(.132,.19,.082),['493629','846351','755F42','4D3A2F'],1550,.035,.85)
 if k==8 and pl in ('deal','turn','bed','journey','stop','last','market'):
  # traveller in fur hat
  o=oval('雪貂帽',head,(0,.015,.193),(.133,.153,.085),'D8C6AB')
  tuft('雪貂绒',o,(0,0,0),(.136,.155,.088),['E0CFB5','AB957B','F7E5D0','C9B79B'],3500,.018,.57)
  for a in [-1,1]:
   o=oval('帽耳',head,(a*.105,.019,.059),(.027,.058,.139),'DFD0B6')
   tuft('垂绒',o,(0,0,0),(.028,.061,.134),['E4D3BD','B09B80','CCB7A1'],420,.018)
  cape(k,body,'27232A','986634')
  for a in [-1,1]:
   cable('云纹暗绣',body,[(.12*a,-.15,.455),(.172*a,-.154,.413),(.121*a,-.144,.362),(.092*a,-.141,.392),(.109*a,-.151,.416)],.005,'98784B')
 if k==9 or (k>9 and k<14):
  for a in [-1,1]:
   oval('护颊',head,(a*.108,-.013,.052),(.026,.069,.102),'3C3531')
   for j in range(4):
    oval('铜钉',head,(a*.11,-.081,.104-.028*j),(.007,.005,.006),'AA844A')
  rod('盔顶',head,(0,.022,.259),(0,.022,.325),.031,'AA844A',.018)
  for j in range(8):
   cable('盔缨',head,[(0,.02,.311),((j-4)*.013,.12,.335),((j-4)*.022,.24,.169)],.014,'722C1F'if j%2 else '92421D',[1,.86,.12])
 if k in [5,6]:
  for a in [-1,1]:
   rod('耳钉',head,(a*.09,-.011,.034),(a*.09,-.012,.016),.002,'B38854')
   oval('珠',head,(a*.09,-.012,.011),(.005,.005,.006),'DBC2A6')
def textile(col,stuff='linen'):
 name='面料.'+stuff+'.'+col
 if name in bpy.data.materials:return bpy.data.materials[name]
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgba(col)
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 scale={'linen':36,'leather':28,'hair':44,'iron':7,'skin':94,'wood':11,'earth':1.1,'stone':5,'silk':48}.get(stuff,15)
 bs.inputs['Roughness'].default_value={'linen':.83,'leather':.54,'iron':.4,'stone':.87,'silk':.49,'wood':.64,'hair':.71}.get(stuff,.8)
 if stuff=='iron':bs.inputs['Metallic'].default_value=.72
 if stuff in ('linen','silk','hair'):bs.inputs['Sheen Weight'].default_value=.2 if stuff!='hair'else .08
 tex=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeVectorMath');mp.operation='MULTIPLY'
 mp.inputs[1].default_value={'hair':(10,9,1),'wood':(1,8,6),'linen':(1.8,1.5,2.8),'silk':(1,1,4)}.get(stuff,(1,1,1))
 nt.links.new(tex.outputs['Object'],mp.inputs[0])
 noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=4.5
 nt.links.new(mp.outputs[0],noise.inputs[0])
 c=rgba(col)[:3];ramp=nt.nodes.new('ShaderNodeValToRGB')
 for i,d in enumerate((.48,1.47)):
  r=ramp.color_ramp.elements[i];r.position=.24+.52*i;r.color=tuple(min(1,x*d)for x in c)+(1,)
 nt.links.new(noise.outputs[0],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs[0])
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.43;bump.inputs['Distance'].default_value={'earth':.25,'wood':.012,'stone':.061,'hair':.002,'linen':.0045,'leather':.0028}.get(stuff,.001)
 nt.links.new(noise.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
 return m
def finish_prop(obj):
 if obj.type not in ('MESH','CURVE'):return
 n=obj.name.split('.')[0]
 if n in ('鞍毯','鸡笼竹篾','圆包','帛褶','包裹','钱袋布','包袱','被罩','被褥','帐子','枕头','交领袍','腰封','合襟','下摆','袖','小袖','斗篷','斗篷滚边','外袍','布巾','肩线','围脖','巾尾','抹额','蓑草','巾结','领缘'):kind='linen'
 elif n in ('发圈','领口','滚边','袍缘','内襟','袍领','袖缘','束带','披帛','云纹暗绣'):kind='silk'
 elif n in ('翅羽','尾羽','小鸡','鸡头','发冠','顶发','后脑发束','鬓边','髻','发辫','后发','长发','髭','须','髯','鬃毛','毛边','雪貂绒','颔须','帽耳','马尾','鬓角','盔缨','雪貂帽'):kind='hair'
 elif n in ('鞅','鞍带','络头','马蹄','马腿','马鞍','马身','马头','马颈','鞋','靴筒','护腕','缰绳','绦带','盔甲'):kind='leather'
 elif n in ('护心镜','甲片','铜扣','铜钉','盔','护颊','护手','侧刃','刃尖','侧刃尖','箭镞','盔顶','铜钩','铜环','短剑吞口','银锭'):kind='iron'
 elif n in ('坐凳','木拐','门板','窗格','窗棂','桌面','长凳','横梁','木柱','木梁','床架','檐柱','前壁','案足','檐板','井架','畚箕','马车','木墙','围栏','板条'):kind='wood'
 else:return
 for sl in obj.material_slots:
  if sl.material is not None and sl.material.name.startswith('cloth_'):sl.material=textile(sl.material.name[6:12],kind)
