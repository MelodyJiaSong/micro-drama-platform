import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from isles import *
from filigree import install
from perform import setups
def grove(R,after):
 R.zone('tomb','11 · 灵月墓与林下墓道')
 R.group('soil','树影下的短草与青砾')
 random.seed(7127)
 m=goldstone('草甸青灰','4D5639',.804)
 soil=goldstone('松土','604739',.846,scale=.45)
 stones=[goldstone('碎石'+str(k),c,.69,scale=.52) for k,c in enumerate(['79776F','64615B','8A857C','6C705D','635F59'])]
 R.block('墓园草地',-1,38,-.138,32,11,.225,m,.011)
 R.block('东回转草径',14.05,15,-.101,4.08,36,.164,m,.003)
 R.block('西回转草径',-14.05,15,-.101,4.08,36,.164,m,.003)
 # Extend the small footprint of map 20 around the full-sized interior of map 21.
 bends=[(0,-4.1),(5,-4.8),(12.6,-4.17),(14,-1.26),(14.1,6.07),(14.28,10),(14.14,17),(13.8,25),(13.4,32.8),(9.68,34.2),(6.41,34.7),(3.2,35.9),(.4,36.25)]
 bins=[([],[])for _ in stones]
 def peb(x,y,z):
  v,f=random.choice(bins);n=len(v);rot=U(0,T);r=U(.048,.103);scale=U(.64,1)
  for j in range(6):
   a=j*T/6+rot
   for dr,dz in [(1,-.034),(.88,.006),(.46,.011)]:
    v.append((x+dr*r*math.cos(a),y+dr*r*scale*math.sin(a),z+dz))
  for j in range(6):
   for k in range(2):
    i=n+3*j+k;l=n+3*((j+1)%6)+k;f.append((i,l,l+1,i+1))
  f.append(tuple(n+3*j+2 for j in range(6)))
 for i in range(4,len(bends)-1):
  a=Vec(bends[i]);c=Vec(bends[i+1]);l=(c-a).length
  for j in range(int(l*70)):
   x,y=a.lerp(c,U(0,1));r=U(-.55,.55) if i<8 else U(-.84,.84)
   if i<8:x+=r
   else:y+=r
   peb(x,y,-.016)
 for j in range(1104):
  a=U(0,T);r=math.sqrt(U(0,1));peb(-.25+2.74*r*math.cos(a),35.32+1.46*r*math.sin(a),-.016)
 for (v,f),mat0 in zip(bins,stones):R.mesh('墓道碎石',v,f,mat0)
 bark=goldstone('深褐树皮','4D3523',.84)
 blades=[goldstone('枝叶'+str(i),c,.697)for i,c in enumerate(['5E692B','4D612A','737B47','343F25'])]
 def tree(x,y,ht):
  cv=Vec((x,y,-.15));last=cv
  for j in range(6):
   pos=cv+Vec((U(-.142,.142)+j*.045,U(-.22,.22),ht*(j+1)/6))
   R.rod('树干',last,pos,.162-.02*j,bark,.142-.02*j,N=10);last=pos
   if j<2:continue
   for h in range(3):
    a=U(0,T);tip=pos+Vec((math.cos(a),math.sin(a),U(.17,.95)))*U(.75,1.451)
    R.rod('枝桠',pos,tip,.047,bark,.013,N=8)
    pts=[];fs=[]
    for z in range(190):
     q=U(0,T);t=U(.02,.89)
     c=tip+Vec((t*math.cos(q),t*math.sin(q),U(-.46,.46)));i=len(pts)
     q=U(0,T);v=Vec((.078*math.cos(q),.078*math.sin(q),U(-.034,.059)))
     side=Vec((-.41*v.y,.41*v.x,.016))
     pts.extend((c-v,c-side,c+v,c+side));fs.extend([(i,i+1,i+2),(i+2,i+3,i)])
    R.mesh('稀疏树冠',pts,fs,random.choice(blades))
 R.group('edge','林缘与坡地')
 for x,y in [(-12.7,37.16),(-9.3,36.2),(-6.5,36.23),(-3.75,37.6),(-1.72,38.92),(3.09,36.7),(5.54,38.7),(8,36.5),(-6.1,42.02),(4.27,41.1),(-12.8,40.93),(10.9,40.5)]:tree(x,y,U(4.32,6.71))
 for i in range(22):
  x=-17+i*1.66;y=44+U(-.89,.87)
  R.ball('林后缓坡',x,y,-1.54,U(1.9,3.2),U(1.8,3.7),U(2.3,3.22),m,N=12,K=7)
 # Geometry is anchored to the measured occupied cells, independent from character identity.
 coords=[(71.5,-23.5)]
 if after:
  def grid(j):return set(map(tuple,json.loads((D/f'game/west{j}/grid.json').read_bytes())['reachable']))
  blocked=grid(275)-grid(389)
  while blocked:
   u,v=min(blocked)
   quad={(u+i,v+j) for i in range(2)for j in range(2)}
   assert quad<=blocked
   blocked-=quad;coords.append((u+.5,v+.5))
  assert len(coords)==8
 R.mounds=[]
 for i,(u,v) in enumerate(coords):
  R.group('grave'+str(i),'恩师灵月之墓' if not i else '新冢 '+str(i),True)
  x=1+(u-71.5)*.61;y=38-(v+23.5)*.65
  R.mounds.append([u,v,x,y])
  R.ball('覆土',x,y,-.041,.531,.693,.512,soil,N=24,K=14)
  R.block('矮碑',x,y-.723,.241,.434,.114,.526,stones[1],.021)
  R.block('碑心',x,y-.784,.242,.351,.011,.423,stones[2],.007)
  if i==0:
   font=bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf')
   f=bpy.data.curves.new('碑铭','FONT');f.font=font;f.body='恩\n師\n靈\n月\n之\n墓';f.align_x='CENTER';f.align_y='CENTER';f.size=.058;f.extrude=.001
   f.materials.append(bark);o=R.new('灵月碑铭',f);o.location=(x,y-.792,.247);o.rotation_euler.x=math.pi/2
   bpy.context.view_layer.update()
   geo=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
   engraved=R.new('墓碑阴文',geo);engraved.matrix_world=o.matrix_world.copy()
   bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(f);bpy.data.fonts.remove(font)
  for j in range(12 if not i else 4):
   a=U(0,T);r=U(.26,.92);z=.512*math.sqrt(1-r*r)-.043
   for k in range(3):
    pt=Vec((x+.53*r*math.cos(a),y+.692*r*math.sin(a),z-.031))
    R.rod('冢草',pt,pt+Vec((U(-.06,.06),U(-.04,.04),U(.064,.142))),.008,random.choice(blades),.001,N=4)
def make(kind,ver):
 dst=D/ver;dst.mkdir(exist_ok=True)
 src=base/(kind+'.blend')
 site=json.loads((base/(kind+'_site.json')).read_bytes())
 assert digest(src)==site['project']
 out=dst/(kind+'.blend');assert not out.exists()
 bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
 objects=list(s.objects)
 R=Set(s,'仙灵岛 · 两岸与宫后',kind)
 shore(R,objects);grove(R,kind=='shuiyue_after');cameras(R)
 if ver!="v01":extend(R,objects)
 install(R)
 bpy.context.view_layer.update()
 from repair import restore
 restore(R)
 cast=setups(R)
 s.camera=s.objects['courtyard_front']
 s['造型检查']='第18组为 1.61 至 1.76 米人体。默认关闭，分别打开摄影棚和渲染开关可测戏。试坐和躺卧互斥显示。'
 s['研究范围']='98 柔情版 17 北桥头至20长桥、宫门和墓地，接21内殿。长桥拼合两幅地图。宫后为容纳内殿延长了东径。'
 s['状态说明']='遇袭后殿内，安葬前只一冢；安葬后开启墓地分组的七座新冢。' if kind.endswith('after') else '第一次进入岛上，墓区仅有灵月墓。'
 s['状态说明']+= ' 初到沐浴池可开启初至沐浴池衣物分组。' if not kind.endswith('after')else ''
 s['用途']='实景勘景候选，未验收。禁止将渲染作为背景原图。'
 for c in bpy.data.collections:
  if c.name.startswith('新冢 '):c.hide_viewport=True;c.hide_render=True
 s.render.resolution_x=1600;s.render.resolution_y=900
 bpy.context.view_layer.update()
 for screen in bpy.data.screens:
  for a in screen.areas:
   if a.type=='VIEW_3D':a.spaces.active.camera=s.camera
 print('saving',out,len(s.objects),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)
 save(dst/(kind+'_scout.json'),dict(source=site['project'],project=digest(out),cameras=R.extra,mounds=R.mounds,end=R.end,count=len(s.objects),rehearsal=cast))
if __name__=='__main__':
 ver,*kinds=sys.argv[sys.argv.index('--')+1:]
 for kind in kinds:make(kind,ver)