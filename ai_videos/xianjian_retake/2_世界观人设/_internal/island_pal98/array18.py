"""实尺总装水道、离岛桥与刻石。服饰和战斗人物不写入空景。"""
import sys,os;sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from mazeart import *
def span18(R,N,M):
 p=point18;B=R.block
 R.group('neck','入口石堤、阵外短桥和照壁岩')
 def slab(u,v,w,rail):
  x,y,_=p(u,v)
  surface(B('桥板下石梁',x,y,-.32,w,.675,.608,M['pore'],.009))
  for j in range(3):
   z=surface(B('烟青铺板',x,y+(j-1)*.2166,.004,w-.196,.211,.049,M['field'if not rail else 'iron'],.005))
   if j==1 and v in (-26,50):anchor(z,'离阵北桥'if rail else'入阵南堤')
  for side in (-1,1):
   a=x+side*(w*.5-.041)
   surface(B('桥缘',a,y,-.024,.192,.643,.139,M['lip'],.006))
   if not rail:continue
   if v%3==0:
    for size,low,high in [(.211,0,.218),(.171,.174,.716),(.188,.711,.761),(.165,.757,.856)]:
     z=B('短桥望柱',a,y,(low+high)*.5,size,size,high-low,M['chalk'],.013);z['circulation']=True
    R.ball('桥首覆莲头',a,y,.879,.11,.11,.097,M['chalk'],N=14,K=8)
    for j in range(8):
     t=j*T/8;R.ball('莲瓣',a+.067*cos(t),y+.067*sin(t),.864,.041,.052,.079,M['pore'],(0,.358,t),N=9,K=7)
   for width,h,z in [(.122,.123,.635),(.078,.067,.256)]:
    beam=B('短桥石栏',a,y,z,width,.65,h,M['lip'],.011);beam['circulation']=True
  if v%4==0:B('入水承墩',x,y,-1.654,w+.08,.263,2.971,M['glaze'],.018)
 for v in range(46,60):slab(90,v,2.178,False)
 for v in range(-25,-34,-1):slab(89,v,2.232,True)
 pt=p(89,-24)
 anchor(surface(poly(R,'北接桥台',pt,1.221,.034,.542,M['field'],.007,1.04)),'接桥台')
 poly(R,'接桥台根',pt,1.163,-.223,2.796,M['glaze'],.011)
 # North of the array an independent stone stands east of the landing. Its back is not visible in the reference.
 R.group('inscription','北口 · 朱刻仙靈洞天',True)
 base=p(94.3,-26.7)
 rr=random.Random(433)
 v=[];f=[]
 cuts=[(-2.831,1.221,.955),(-.476,1.043,.804),(.042,.947,.748),(.648,.862,.678),(1.371,.794,.669),(2.194,.727,.611),(2.753,.654,.574),(3.121,.529,.456),(3.316,.336,.29),(3.405,.08,.06)]
 n=32
 for j,(z,w,t)in enumerate(cuts):
  ofs=.108*math.sin(j*.35)
  for i in range(n):
   a=(i+.25)*T/n;xx=w*math.copysign(abs(cos(a))**.635,cos(a));yy=t*math.copysign(abs(sin(a))**.694,sin(a))
   if abs(xx+ofs)<.373 and yy<0 and j<8:yy=-.666+.04*z
   else:yy+=rr.uniform(-.072,.069)
   v.append((xx+ofs+rr.uniform(-.052,.048),yy,z+rr.uniform(-.058,.052)))
   if j>0:
    a0=(j-1)*n+i;b=(j-1)*n+(i+1)%n
    f.extend([(a0,b,b+n),(a0,b+n,a0+n)])
 f.append(tuple(range(len(v)-n,len(v))))
 from mathutils.bvhtree import BVHTree
 cast=BVHTree.FromPolygons(v,f)
 rock=anchor(R.mesh('洞天刻石',v,f,M['big'],at=list(base),smooth=True),'仙靈洞天')
 rock['推定']='实机 294 提供桥畔朝向与四字。背面及水下体量为推定。'
 # Convert calligraphy into mesh. Each vertex lands on the real front face.
 font=bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf')
 paint=goldstone('石上风化朱砂','882418',.721,0,1.56)
 for i,letter in enumerate('仙靈洞天'):
  data=bpy.data.curves.new('刻字','FONT');data.font=font;data.body=letter;data.size=.537;data.align_x='CENTER';data.align_y='CENTER'
  src=R.new('碑文底稿',data);bpy.context.view_layer.update()
  mesh=bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
  dst=R.new('细朱书 · '+letter,mesh);mesh.materials.append(paint)
  for vert in mesh.vertices:
   xx,_,zz=vert.co.x+.023,0,2.714+vert.co.y-.587*i
   hit,norm,face,dist=cast.ray_cast(Vec((xx,-2.7,zz)),Vec((0,1,0)))
   assert hit is not None
   vert.co=(xx,hit.y-.0053,zz)
  dst.location=base;dst['circulation']=False
  bpy.data.objects.remove(src,do_unlink=True);bpy.data.curves.remove(data)
 bpy.data.fonts.remove(font)
 for j in range(12):
  a=U(0,T);x=base.x+1.136*cos(a);y=base.y+1.039*sin(a)
  N.geo.rock(random.choice([M['big'],M['glaze']]),(x,y,-.563),(U(.279,.586),U(.279,.514),U(.136,.77)),12,7,.136)
 N.geo.flush('字石根部礁群',True)
 return base
def prep(s,m):
 remove=[o for o in s.objects if o.get('part','')in ['maze.'+a for a in ['platforms','piles','leaves','approach','carrier','exit','raised']]]
 bpy.data.batch_remove(ids=remove)
 for o in s.objects:
  part=o.get('part','')
  if part=='maze.cross':surface(o);anchor(o,o.name)
  if part in ('maze.cache','maze.mercy')and o.name.split('.')[0]in ('木匣','独柱','雪莲蓬','莲座底','面轮廓'):anchor(o,o.name)
  if part.startswith('maze.guard')and '玄武岩'in o.name:anchor(o,part+'主像')
  if part=='maze.mercy'and o.name.startswith(('八角台身','台心','八边包石')):surface(o)
 for c in list(bpy.data.collections):
  if not c.objects and not c.children and c.name.startswith(('八方','石柱与','贴水白莲','阵眼南侧','出口与','渡叶')):bpy.data.collections.remove(c)
def arrangement(R,net):
 N=Grove(R);M=materials();random.seed(87623)
 R.zone('maze','13C · 荷叶、台基与升柱')
 pads=platforms(R,N,M);print('平台',len(pads),flush=True)
 catalog=veins(R,N,net,M);print('叶片',len(catalog),flush=True)
 banner=span18(R,N,M);print('题字',list(banner),flush=True)
 # Existing fallen positions around the encounter belong only to the palace variant.
 R.zone('detailcam','29 · 浮台检视及碑刻');R.group('islands','石阵四周')
 for key,eye,target,lens,span in [('arrays_all',point18(76,11,88),point18(76,11,0),35,114),('arrays_west',point18(43,8,52),point18(43,8),35,58),('arrays_east',point18(108,23,85),point18(108,23),35,69),('arrays_cross',point18(91,30,1.57),point18(89,25,.221),22,None),('arrays_up',point18(89,26,1.516),point18(89,-22,.014),35,None),('arrays_cut',point18(89,-21,1.85),banner+Vec((0,0,1.214)),37,None),('arrays_inscription',banner+Vec((.242,-4.12,1.643)),banner+Vec((0,0,1.559)),21,None),('arrays_bridge',point18(90,-33,1.85),point18(89,-23,.632),25,None),('arrays_pod',point18(96,-13,.387),point18(99,-15,.083),58,None),('arrays_cache',point18(74,-11,.968),point18(77,-13,.338),47,None)]:
  view(R,key,list(eye),list(target),lens,span)
 for i,(u,v) in enumerate(grid.guards):
  theta=[pi*.82,.205,pi*1.13,-.166,-.166,.17][i]
  c=point18(u,v);a=c+Vec((3.26*sin(theta),-3.26*cos(theta),1.289));view(R,'arrays_hero'+str(i+1),list(a),list(c+Vec((0,0,1.262))),23)
 return dict(pads=pads,symbol=list(banner),photoCells=[[list(pt),v]for pt,v in catalog.items()],**grid.export(net))
def draft(ver):
 dst=D/ver;dst.mkdir(exist_ok=True)
 _,m,s=load('v09','shuiyue')
 move(s);prep(s,m)
 R=Set(s,'仙灵岛 · 水上石阵','maze');R.extra=m['cameras']
 net=grid.atlas()
 m['maze']=arrangement(R,net);m['cameras']=R.extra
 s.name='island';s['原著核对']='地图 6 与 25 分开装配。首入时守阵六像齐全，观音另计。石阵入口在踏板正南，覆苔大台两座位于西侧。'
 select_cam(s,'arrays_all')
 print('保存水路',len(s.objects),flush=True);persist(dst,'island',s,m)
if __name__=='__main__':draft(sys.argv[-1])
