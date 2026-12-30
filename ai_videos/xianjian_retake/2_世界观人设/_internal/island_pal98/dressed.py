"""影片中特定的陈设，附着在同一套宫墙、池岸、床与门洞上。独立保存的实例供下载。"""
import os,sys;sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from sitepack import *
from ecology import *
from moondress696 import vial
import random
def confine(inst):
 return 'clearwell'if inst=='shuiyue_cut'else 'vow'
def decorate(R,m):
 s=R.scene
 # Borrowed prop boards on the back wall are shown only in this cut.
 R.zone('clearwell','30 · 临时借药 · 北侧两层白瓷瓶架')
 R.group('temporary','药板与木楔',True)
 for row in range(3):
  x=4.844+(row-1)*2.63
  for j in [0,1]:
   h=1.28+j*.518;y=32.199
   o=R.block('临设药板',x,y,h-.026,2.308,.184,.052,'wood',.007)
   o['layout_ref']='池侧搁板'+str(2*row+j+1)
   for t in [-1,1]:
    R.block('搁板座',x+.942*t,y+.071,h-.11,.098,.126,.171,'旧')
    R.rod('榫架斜撑',(x+.942*t,y+.116,h-.238),(x+.942*t,y-.067,h-.075),.036,'柜',.027,rect=True)
   for k in range(-2,3):
    v=vial(R,x+k*.431,y,h,1.182);v['片场']='池边临设'
    if row==1 and not j and not k:v['layout_ref']='接戏药瓶'
 tr=Matrix.Translation((3.35216,26.547,1.491))@Matrix.Rotation(pi,4,'Z')@Matrix.Translation((-4.284,-32.251,-1.491))
 for o in s.objects:
  if o.get('part')=='clearwell.mirror':o.matrix_world=tr@o.matrix_world
 for c in list(bpy.data.collections):
  if c.name=='池北 · 铜镜':c.name='池南 · 借药时临挂铜镜'
 for pos,l in m['grid']['shuiyue']:
  x,y,z=l
  if 0<x<=9.466 and y>31.064:
   # Keep columns and passage order, leave a shoulder's clearance at the temporary shelves.
   if y>31.71:l[1]=min(y,31.851)
  if 2.82<=x<=3.915 and y>26.47 and y<26.99:l[1]=max(y,26.995)
 R.zone('closeups','30B · 取药相机');R.group('props','独立借药特写与接戏总图')
 view(R,'cut_medicine',(3.372,29.871,1.46),(4.829,32.09,1.468),44)
 view(R,'cut_outward',(2.361,31.608,1.656),(3.5,26.215,1.174),20)
 view(R,'cut_enter',(5.563,25.334,1.578),(4.081,30.86,1.35),22)
 R.area_light('水池折光',(6.03,30.59,3.509),(4.71,31.911,1.46),(.867,.96,1),94,2.032,1.18)
 s['状态说明']='借药场影片状态。池北临时加三组双层药板，原铜镜改挂池南。丹房仍为常设药房，机位及门洞共用。'
 s['接戏依据']='ep03_landfall / 190、202 与 ep06_story_v5 / 036，按可见镜面与瓶架复位。实际影片没拍到瓶架总数，借用同制三架。'
def nuptial(R,m):
 s=R.scene
 R.zone('vow','31 · 榻室烛夜 · 就地喜帐');R.group('silks','床帐、绢丝与收束结')
 satin=goldstone('绛色生丝','8B171B',.548,.04,1.399)
 red=goldstone('胭脂高光','A52C21',.421,.023,.722)
 fringe=goldstone('绢缎滚边','AC6A2E',.502,.061,.537)
 lacquer=goldstone('帐杆 · 深褐','3B221B',.388,.037,.688)
 for v in (satin,red):
  bs=v.node_tree.nodes.get('Principled BSDF')
  if bs:
   bs.inputs['Sheen Weight'].default_value=.353
   bs.inputs['Sheen Roughness'].default_value=.524
 # Back cloth is tucked against the north wall. Footway, pillow and the sitting edge stay free.
 def fabric(label,n,k,fn,m,th=.002):
  verts=[fn(i/n,j/k)for j in range(k+1)for i in range(n+1)]
  faces=[(a,a+1,a+n+2,a+n+1)for j in range(k)for i in range(n)for a in [j*(n+1)+i]]
  o=R.mesh(label,verts,faces,m,smooth=True)
  solid=o.modifiers.new('绸厚','SOLIDIFY');solid.thickness=th
  return o
 for x in (-2.378,.062):
  R.rod('后柱',(x,25.851,.056),(x,25.851,2.453),.024,lacquer,N=20)
  R.rod('横臂',(x,25.851,2.409),(x,24.596,2.409),.029,lacquer,N=20)
  R.rod('挑上小枋',(x,25.851,2.074),(x,25.397,2.391),.018,lacquer,N=18)
 R.rod('帐前长杆',(-2.428,24.615,2.417),(.13,24.615,2.417),.027,lacquer,N=22)
 def veil(u,v):return (-2.324+2.296*u,25.863-.029*cos(T*u*21+.223*sin(v*T))-.021*v,.543+1.816*v+.009*cos(T*9*u)*v)
 # The upper swag leaves an open rectangle of stone visible, as in the reverse light.
 def swag(u,v):return (-2.36+2.41*u,25.828-.061*math.cos(T*3.2*v+.13*u)-.208*abs(sin(u*T)),2.463-.298*abs(sin(T*u))-.198*v+.036*cos(v*6*pi))
 fabric('上方双弧绢绸',143,24,swag,satin)
 for i in range(23):
  phi=i*T/23
  R.ball('绸结环瓣',-1.151+.135*cos(phi),25.411+.018*cos(4*phi),2.386+.139*sin(phi),.126,.071,.061,red,(0,-phi,.261*sin(phi)),18,9)
 R.ball('绸结芯',-1.151,25.352,2.386,.136,.095,.122,satin,N=28,K=16)
 for sign in (-1,1):
  def sash(u,v):return(-1.151+.077*(u-.5)+sign*.166*v+.037*cos(T*1.2*v),25.481-.017*sin(T*1.32*u)-.032*cos(v*8),2.346-.578*v+.047*sin(u*3.39)*v)
  fabric('绸结垂带',20,53,sash,red)
 R.rod('后帐梁',(-2.411,25.85,2.409),(.127,25.85,2.409),.028,lacquer,N=22)
 def valance(u,v):return (-2.397+2.49*u,24.618-.039*cos(T*23*u+.117*math.sin(v*T)),2.39-.316*(1-v)*(.62+.38*abs(sin(3*pi*u))))
 def bedskirt(u,v):
  x=-2.344+2.347*u
  pressure=math.exp(-((x+.622)/.322)**4)
  # The seat edge is tucked under the slat and lies below the compressible quilt.
  return(x,24.594-.014*cos(T*18*u+.2*v)+.011*pressure*v,.066+(.447-.021*pressure)*v+.013*cos(T*18*u)*(1-v))
 fabric('榻裙',168,18,bedskirt,satin)
 for side,x in [(-1,-2.353),(1,.051)]:
  def boundary(u,v):
   dip=.69*math.exp(-((v-.38)/.12)**2);w=(.17+.296*v*v)*(1-dip)
   return (x-side*(w*u-.02+sin(v*6.37)*.044),24.746+.038*sin(T*5*u+.517*v)+.036*(1-v),.524+v*1.893+.016*cos(u*T*4.1))
  fabric('边帷',73,117,boundary,satin)
  def tie(u,v):
   q=boundary(u,.368+.03*v);return(q[0],q[1]-.022,q[2])
  fabric('金线挽帘',73,6,tie,fringe)
 def redroll(u,v):return(-1.922+1.896*u,24.649+1.18*v,.525+.011*math.sin(u*30+sin(13*v))+.005*sin(v*47)+.041*v**5)
 bedspread=fabric('薄红锦衾',117,92,redroll,satin,.013)
 bedspread['support']=True;bedspread['layout_ref']='榻面锦衾'
 for z in (.122,.892):
  for i in range(3):
   def edge(u,v):
    a,b,h=redroll(u,z+i*.008+.003*v);return a,b,h+.003
   fabric('锦边线',100,1,edge,fringe)
 # A pair of small lights uses the existing vase table. Check the top in the signed room file.
 # The quilt raises the seat. Keep floor contacts fixed and re-articulate the hips.
 for person in m['rehearsal']:
  if person['action']not in ('坐','卧')or person['area']not in ('vow','recline'):continue
  seat=person['action']=='坐';rise=.033 if seat else .018
  for o in s.objects:
   if o.get('part','')!='blocking.'+person['area']or o.type!='MESH':continue
   c=center(o);name=o.name.partition('.')[0]
   if seat and c.y<23.93:continue
   if seat and name.endswith(('足','膝','小腿')):continue
   if seat and name.endswith('大腿'):
    if o.data.users>1:o.data=o.data.copy()
    inv=o.matrix_world.inverted()
    for vert in o.data.vertices:
     p=o.matrix_world@vert.co;p.z+=rise*max(0,min(1,(p.y-24.35)/.412));vert.co=inv@p
    continue
   o.location.z+=rise
  person['origin'][2]+=rise
  for key,vector in person['joints'].items():
   if not seat or not key.endswith(('足','膝')):vector[2]+=rise
 R.group('lamp','烛夜与喜案')
 for i,y in enumerate((23.581,23.768)):
  x=-2.068
  R.lathe('烛台',x,y,.573,[(0,.055),(.011,.06),(.031,.031),(.052,.048)],R.M['bronze'],26)
  o=R.rod('喜烛',(x,y,.615),(x,y,.939+i*.044),.027,red,N=32);o['layout_ref']='喜烛'+str(i+1)
  wick=goldstone('灯苗金芯','FFBB62',.36)
  bs=wick.node_tree.nodes.get('Principled BSDF')
  if bs:bs.inputs['Emission Color'].default_value=(1,.413,.122,1);bs.inputs['Emission Strength'].default_value=5.48
  R.ball('小灯苗',x,y,.964+i*.044,.008,.008,.022,wick,N=16,K=8)
  light=bpy.data.lights.new('近烛','POINT');light.color=(1,.41,.176);light.energy=9.116;light.shadow_soft_size=.041
  R.new('低处烛影',light).location=(x,y,1.048+i*.044)
 for ob in s.objects:
  if ob.type=='LIGHT'and not ob.name.startswith(('近烛','低处烛影')):ob.data.energy*=.108 if ob.data.type!='POINT'else .655
 for n in s.world.node_tree.nodes:
  if n.type=='BACKGROUND':
   n.inputs[1].default_value*=.086
 R.area_light('帷中反光',(-1.667,23.459,2.23),(-1.026,25.281,1.08),(1,.544,.276),49,1.154,.81)
 R.area_light('池侧蓝光',(1.786,27.761,2.371),(.231,24.426,1.063),(.243,.372,.744),81,1.155,1.326)
 R.zone('closeups','31B · 中近景');R.group('props','喜帷与烛夜')
 view(R,'wedding_linen',(1.262,23.702,1.019),(-1.812,25.36,.534),46)
 view(R,'wedding_candle',(-.816,22.941,1.18),(-2.119,23.651,.858),55)
 s['状态说明']='同一张榻、花几、竹席、素瓶与角烛。影片临设红帐、窄金线红衾与双烛，不改动门墙。'
 s['接戏依据']='ep04_promise09 / 026。夜间红帷与冷暖光来自试剪，挂设方法和床面绣线按本室尺寸设计。'
def create(ver,inst):
 random.seed(620876)
 dst=D/ver;dst.mkdir(exist_ok=True)
 _,m,s=load('north02','shuiyue');s.name=inst
 R=Set(s,'水月宫 · 影片临设',inst);R.extra=m['cameras']
 if inst=='shuiyue_cut':decorate(R,m)
 elif inst=='shuiyue_wedding':nuptial(R,m)
 else:raise KeyError(inst)
 card=confine(inst)
 for tail in ['','_front','_side','_reverse','_wide','_plan']:
  name=card+tail;current=s.objects[name];clone=current.copy();clone.data=current.data.copy();new=inst.split('_')[-1]+'_'+name
  clone.name=new;clone.data.name=new;R.cur.objects.link(clone);R.extra[new]={**R.extra[name],'camera':new}
 m['site']=inst;m['cameras']=R.extra
 to=inst.split('_')[-1]+'_'+card+'_front';select_cam(s,to)
 persist(dst,inst,s,m)
if __name__=='__main__':
 ver,*states=sys.argv[sys.argv.index('--')+1:]
 for k in states:create(ver,k)
