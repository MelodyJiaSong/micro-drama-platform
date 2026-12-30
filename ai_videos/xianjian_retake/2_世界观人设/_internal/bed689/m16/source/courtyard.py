from roomlib import *
def exterior(R,C):
 R.group('eaves','15 窗外 / 旧瓦和梧桐')
 B=R.box
 # neighbouring roof seen through the high openings No projected backgrounds
 B('白粉墙',3.24,15.6,-.57,18,.42,4.88,C['plaster'],.01)
 B('滴檐',3.24,14.96,1.784,18.36,.146,.211,'墨')
 for x in [i*2.36-4.85 for i in range(8)]:
  B('骑墙柱',x,15.32,-.479,.146,.164,4.606,'柱')
  for y in [15.14,14.93]:
   B('檐挑',x,y,1.686,.152,.36,.118,'旧')
 for i in range(9):
  t=i/8
  B('覆瓦',3.241,14.97+2.75*t,1.905+.66*t**1.5,18.34,.39,.057,C['tile'],.007,(.1+.217*t,0,0))
 for i in range(111):
  x=-5.86+i*.164
  R.thread('筒瓦线',[(x,14.826+2.96*t,1.93+.71*t**1.5)for t in [j/9 for j in range(10)]],.054,C['tile'],True)
  R.rod('瓦当',(x,14.81,1.921),(x,14.87,1.921),.075,C['tile'],N=16)
 B('对屋脊',3.24,17.71,2.695,18.6,.135,.172,C['tile'])
 for i in range(24):
  # limewash lights through the gap directly below the eaves
  x=-5.130+i*.725
  B('对屋小窗',x,15.34,1.163,.628,.084,.816,'墨')
  for j in range(5):
   B('檐下直棂',x+.137*(j-2),15.285,1.155,.035,.048,.801,'柜')
  for z in (1.452,1.18,.842):B('檐下横棂',x,15.293,z,.642,.057,.041,'旧')
 for j in range(13):
  x=-5.8+j*1.47
  B('脊饰帽',x,17.68,2.799,1.457,.185,.075,'墨',.011)
 # Two receding roofs and a stepped firewall silhouetted over the neighbouring eaves.
 for j,(x,z) in enumerate([(-4.,3.55),(2.3,3.34),(9.21,3.775)]):
  B('远处粉墙',x,21.04,z-1.844,6.72,.207,3.68,C['plaster'],.005)
  B('远楼瓦檐',x,21.837,z+.284,6.998,2.80,.142,C['tile'],.009,(.283,0,0))
  B('远脊',x,23.117,z+.794,7.02,.154,.158,C['tile'])
  for k in range(39):
   tx=x-3.34+k*.175
   R.rod('远瓦脊',(tx,20.523,z-.019),(tx,23.179,z+.809),.059,C['tile'],N=8)
   if not k%6:
    B('风化细柱',tx,20.905,z-1.42,.099,.15,2.838,'柜',.008)
  side=x+2.79
  for k in range(3):
   B('远山墙阶',side,20.92+.88*k,z+.055+.237*k,.193,.888,.854,C['plaster'])
   B('山墙压瓦',side,20.92+.88*k,z+.512+.237*k,.254,.948,.083,C['tile'])
 # pale sky behind silhouettes and further roofs. No image textures.
 sky=mat('淡天光','E1E6EB',.86,glow=2.12)
 backdrop=B('天幕',1.44,24.92,8.633,77,.16,31,sky,0);backdrop.visible_shadow=False;backdrop.visible_diffuse=False
 for x,y,angle in [(-10.413,19.662,.28),(14.04,20.87,-.24)]:
  B('远处山墙',x,y,.11,15,2.7,4.81,C['plaster'],.0,(0,0,angle))
  B('远山檐',x,y-.57,2.94,16.18,3.76,.22,C['tile'],.02,(.364,0,angle))
 # trees catch diffuse daylight from outside. Each branch has its own leaf clusters.
 leaves=[mat('梧桐'+str(j),c,.65,style='leaf',glow=.54)for j,c in enumerate(['829742','6F853A','87964D','92974B','ADAA5B','5C752C','B6A057'])]
 bark=mat('树皮','776458',.83,style='wood',axis=2)
 for x,y,s in [(-1.017,12.847,.728),(7.908,11.91,.769),(3.524,14.18,.748),(-5.25,11.89,.716)]:
  vv=[];ff=[];idx=[]
  a=V((x,y,-3.62));b=V((x+.40,y-.245,.585))
  R.rod('梧桐干',a,b,.277*s,bark,.126*s)
  for i in range(10):
   ang=i*2.4;d=U(.89,1.94)*s;h=U(.54,2.94)*s
   t=V((cos(ang)*d,sin(ang)*d,h));u=b+t*.54+V((0,.1,.193))
   R.rod('大枝',b,u,.067*s,bark,.041*s)
   end=b+t
   R.rod('枝',u,end,.038*s,bark,.016*s)
   for j in range(9):
    a=ang+U(-1.96,1.96);v=V((.55*cos(a),.53*sin(a),U(-.236,.53)))
    p=end+v
    R.rod('枝梢',end,p,.008,bark,.002,N=5)
    for k in range(21):
     mid=p+V((U(-.4,.4),U(-.34,.34),U(-.37,.36)))
     az=U(0,pi*2);d=U(.049,.106);h=U(-.09,.059)
     u=V((d*sin(az),d*cos(az),h));v=V((d*.56*cos(az),-d*.56*sin(az),U(-.033,.033)))
     off=len(vv)
     vv.extend([mid-u,mid+v+V((0,0,.032)),mid+u,mid-v,mid+V((0,0,.016))])
     for l in range(4):ff.append((off+l,off+(l+1)%4,off+4));idx.append((i+2*j+3*k)%len(leaves))
  o=R.mesh('梧桐叶',vv,ff,leaves[0],smooth=True)
  for m in leaves[1:]:o.data.materials.append(m)
  for f,i in zip(o.data.polygons,idx):f.material_index=i
 # atmospheric scatter at the openings
 haze=bpy.data.materials.new('逍 · 窗外薄霭');haze.use_nodes=True
 nt=haze.node_tree;nodes=nt.nodes
 tr=nodes.new('ShaderNodeBsdfTransparent');emit=nodes.new('ShaderNodeEmission')
 emit.inputs['Color'].default_value=(1.0,.917,.774,1);emit.inputs['Strength'].default_value=1.48
 mix=nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.117
 for n,i in [(tr,1),(emit,2)]:nt.links.new(n.outputs[0],mix.inputs[i])
 nt.links.new(mix.outputs[0],nodes.get('Material Output').inputs['Surface'])
 for x in [1.888,5.56]:
  layer=R.mesh('透光窗纱',[(x-.88,7.572,.93),(x+.88,7.572,.93),(x+.88,7.572,2.32),(x-.88,7.572,2.32)],[(0,1,2,3)],haze)
  layer.visible_shadow=False;layer.visible_diffuse=False;layer.hide_viewport=True
 R.group('day','16 晨光 / 窗外主光与漫反射')
 # replicate the low morning key of the established live-action frames without a global sun
 R.light('窗外暖阳',(8.244,15.572,6.287),(3.47,5.10,.866),49200,(1,.788,.629),.069,kind='SPOT',angle=.956)
 R.light('窗外天光',(4.456,7.583,2.663),(3.179,3,.95),818,(1,.954,.928),4.29,2.552)
 R.light('院墙天光',(2.87,9.8,5.08),(3.24,15.31,1.77),2380,(1,.949,.858),6.4,5)
 R.light('床头天光',(1.888,5.989,2.209),(.627,5.38,.513),39,(1,.857,.752),1.79,1.14)
 R.light('西墙回光',(.543,2.98,2.369),(3.21,4.57,1.21),58,(1,.803,.729),2.33)
 R.light('廊面散光',(3.11,.421,1.873),(3.71,4.06,1.242),56,(1,.932,.859),2.55)
 R.light('地板漫射',(3.798,2.463,.234),(3.86,2.762,2.83),55,(1,.809,.702),3.76)
 R.light('门头回光',(3.205,4.236,2.271),(3.157,.26,.894),115,(1,.91,.783),3.77)
 R.light('床足散光',(2.81,4.012,1.994),(1.757,5.97,.452),25,(1,.91,.826),1.98)
 R.light('书案回光',(6.723,3.561,2.504),(5.199,2.915,1.176),38,(1,.923,.859),2.36)


 R.light('排架回光',(5.158,3.462,1.876),(5.956,1.896,.882),18,(1,.902,.817),1.23,1.65)
 R.light('矮柜散光',(2.372,1.469,1.886),(.53,.721,.884),14,(1,.863,.711),1.15,1.23)
 R.light('门外借光',(2.225,-.786,1.927),(2.964,.057,1.186),26,(1,.964,.909),1.538,1.819)
