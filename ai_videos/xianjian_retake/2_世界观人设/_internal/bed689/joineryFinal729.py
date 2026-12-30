"""余杭内景。只在本组自有物件上分配材质。不改顶点、门窗、碰撞、锚点、灯位、暗板或链接房的来源。"""
import bpy,re,math,sys,collections
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
from weather729 import P
from finish729 import tag
class Surface(P):
 def __init__(self,name,base):
  super().__init__(name,base)
  self.m.name=('余杭内景 · '+name+' · '+re.sub(r'^(实景 · )?逍 · ','',base.name))
 def sub(self,x,y,c=-4):return self.op('SUBTRACT',x,y,c)
 def fract(self,x,c=-4):return self.op('FRACT',x,0,c)
 def absolute(self,x,c=-3):return self.op('ABSOLUTE',x,0,c)
 def smaller(self,x,y,c=-3):return self.op('MINIMUM',x,y,c)
 def larger(self,x,y,c=-3):return self.op('MAXIMUM',x,y,c)
 def seam(self,axis,width,rate=.014):
  # Width and annual rings are in metres even on walls made of a single plank panel.
  cycles=self.add(self.mul(self.axis(axis),1/width,-7),.137,-6)
  e=self.fract(cycles)
  dist=self.smaller(e,self.sub(1.,e))
  edge=self.ramp(dist,[(.001,.86),(rate,.455),(rate*1.398,.04),(rate*2.516,0)],-2)
  grain=self.fract(self.mul(self.op('FLOOR',cycles,0,-5),.61803,-4))
  return edge,grain
 def margins(self):
  # On a bevelled board the second smallest distance from a side identifies a worn arris.
  g=self.node('TexCoord',-9).outputs['Generated']
  a=self.node('SeparateXYZ',-8);self.set(a.inputs[0],g)
  x,y,z=[self.smaller(q,self.sub(1.,q,-7),-6) for q in a.outputs]
  return self.larger(self.smaller(x,y,-5),self.smaller(self.larger(x,y,-5),z,-4),-3)
def wood(base,zone,kind,axis):
 p=Surface(zone+'·'+kind+str(axis),base)
 floor=kind in ('油杉','厢房地板','廊板')
 painted=kind in ('褪朱','旧棂')
 wall=kind in ('直杉壁','立杉墙','壁板')
 desk=kind in ('案板','桌板')
 fine=kind in ('旧棂','老榆','旧柜','梁柱','褪朱','围栏','旧藤')
 if wall:axis=2
 along=[23.2,23.2,23.2];along[axis]=1.791
 coarse=p.noise(1.,5.01,.643,.613,p.vec(p.xyz,tuple(along)))
 wisp=[116.,116.,116.];wisp[axis]=5.161
 pore=p.noise(1.,4.53,.681,.23,p.vec(p.xyz,tuple(wisp)))
 air=p.noise(1.614,5.341,.712,.194);scar=p.noise(69.7,3.184,.741,.39)
 # The flat colours in the varnish and the underlying fibre have different scales.
 value,sat={
 '油杉':(.771,1.088),'厢房地板':(.771,1.174),'廊板':(.648,1.119),
 '案板':(.788,1.076),'桌板':(.867,1.05),'直杉壁':(.566,1.066),'立杉墙':(.629,1.057),'壁板':(.826,1.013),
 '褪朱':(.488,.627),'旧棂':(.616,.707),'老榆':(.691,.901),'旧柜':(.861,.966),
 '梁柱':(.671,.955),'围栏':(.703,.953),'旧藤':(.803,1.112)
 }[kind]
 tone=p.hue(value,sat)
 if wall:
  tone=p.mix(tone,p.ramp(coarse,[(.275,'2A1A12'),(.463,'503622'),(.588,'674434'),(.739,'855C3C')]),.675)
 elif painted:
  tone=p.mix(tone,p.ramp(air,[(.278,'2C170E'),(.489,'472517'),(.659,'5C3224')]),.294)
 elif kind in ('油杉','廊板','厢房地板','案板'):
  tone=p.mix(tone,p.ramp(coarse,[(.25,'281812'),(.374,'493027'),(.617,'855A40'),(.779,'996A53')]),.276)
 drift=p.ramp(air,[(.204,.384),(.39,.684),(.525,.915),(.75,1.)])
 wash=p.ramp(coarse,[(.303,.381),(.493,.836),(.653,.981)])
 tone=p.mix(tone,drift,.668,'MULTIPLY')
 tone=p.mix(tone,wash,.518 if wall or floor else .375,'MULTIPLY')
 tone=p.mix(tone,p.add(.746,p.mul(p.obj,.323)),.526,'MULTIPLY')
 if wall or desk:
  cut,grain=p.seam((1 if kind=='直杉壁'else 0) if wall else (0 if axis==1 else 1),.1637 if wall else .1987,.0099)
  tone=p.mix(tone,p.add(.653,p.mul(grain,.471)),.723,'MULTIPLY')
  tone=p.mix(tone,'1F1009',cut)
  p.bump(p.sub(1.,cut),.0027,.663,1)
 else:cut=None
 if floor or desk or wall or fine:
  wear=p.add(p.mul(scar,.633,-3),p.mul(air,.367,-3),-2)
  exposed=p.ramp(wear,[(.514,0),(.622,.058),(.668,.42),(.791,.81)])
  if floor or desk or fine:
   edge=p.ramp(p.margins(),[(0,.621),(.0037,.414),(.015,.162),(.031,.0)])
   exposed=p.larger(exposed,p.mul(edge,p.ramp(scar,[(.316,.0),(.564,.369),(.666,.693),(.744,1.)])))
  tone=p.mix(tone,'A57650' if painted or fine else 'B08057',p.mul(exposed,.673 if desk or floor else .438))
 p.prop('Base Color',tone)
 rough=p.ramp(p.add(p.mul(air,.714),p.mul(coarse,.286)),[(.24,.39 if floor or desk else .542),(.488,.499 if floor or desk else .661),(.73,.748 if floor or desk else .884)])
 p.prop('Roughness',rough)
 p.prop('Specular IOR Level',.279 if wall else .318 if floor or desk else .323)
 p.bump(coarse,.0016,.436,3,layer=True)
 p.bump(pore,.000413,.412,4,layer=True)
 p.coat(.107 if floor else .080 if desk else .025,.468 if floor else .553)
 return p.m
def stone(base,kind):
 p=Surface(kind,base)
 grain=p.noise(11.72,5.335,.76,.246)
 pore=p.noise(82.4,3.81,.661,.192)
 broad=p.noise(1.794,4.19,.682,.279)
 hue=p.hue(1.117 if kind=='厅砖' else 1.084,.438)
 mineral=p.ramp(grain,[(.239,'393431'),(.411,'594F48'),(.522,'6E635B'),(.694,'847C74'),(.754,'928674')])
 tone=p.mix(hue,mineral,.425)
 wear=p.ramp(pore,[(.237,.52),(.349,.085),(.575,.015),(.69,.61)])
 tone=p.mix(tone,'B5A89C',p.mul(wear,.355))
 tone=p.mix(tone,p.ramp(broad,[(.247,.499),(.417,.717),(.583,.988),(.743,1.)]),.691,'MULTIPLY')
 edge=p.ramp(p.margins(),[(0,.79),(.008,.341),(.017,.141),(.046,.0)])
 tone=p.mix(tone,'3B3026',p.mul(edge,p.ramp(grain,[(.369,.156),(.615,.916)])))
 tone=p.mix(tone,'AC9A80',p.mul(edge,p.ramp(pore,[(.441,.0),(.657,.676)])))
 p.prop('Base Color',tone)
 p.prop('Roughness',p.ramp(p.add(p.mul(grain,.429),p.mul(broad,.571)),[(.277,.421),(.45,.532),(.561,.625),(.71,.786)]))
 p.prop('Specular IOR Level',.286)
 p.bump(grain,.002725,.586);p.bump(pore,.000835,.55,4)
 p.coat(.026,.59)
 return p.m
def fire(base,kind):
 p=Surface(kind,base)
 temper=p.noise(12.32,4.14,.712,.551);fleck=p.noise(95.8,3.157,.713,.108)
 soot=p.noise(4.2,4.7,.725,.76)
 if kind=='积火':
  near=p.smaller(p.distance((-10.229,-2.426,.454)),p.distance((-8.013,-2.426,.454)))
 elif kind=='熏灶背':
  near=p.smaller(p.distance((-10.229,-1.181,.611)),p.distance((-8.013,-1.181,.611)))
 else:
  near=p.smaller(p.distance((-10.229,-1.903,.78)),p.distance((-8.013,-1.903,.78)))
 factor=p.ramp(p.mul(p.add(near,p.mul(soot,.484)),.695),[(.17,.91),(.36,.693),(.457,.359),(.641,.092),(.82,.023)])
 pre=p.hue(.828,.861)
 pigment=p.ramp(temper,[(.227,'37261D'),(.428,'6A554A'),(.523,'867265'),(.728,'AF9D83')])
 pre=p.mix(pre,pigment,.355)
 shade=p.ramp(fleck,[(.34,'100D0B'),(.548,'251F1F'),(.71,'3B3028')])
 edge=p.ramp(p.margins(),[(.0,.32),(.024,.1),(.041,.013)])
 tone=p.mix(pre,'B09777',p.mul(edge,p.ramp(temper,[(.341,.17),(.607,.917)])))
 p.prop('Base Color',p.mix(tone,shade,factor))
 p.prop('Roughness',p.ramp(soot,[(.226,.567),(.694,.898)]))
 p.prop('Specular IOR Level',.217)
 p.bump(temper,.0031,.623);p.bump(fleck,.000547,.662,4)
 return p.m
def lightpaper(base,kind):
 p=Surface(kind,base)
 fiber=p.noise(78.289,3.88,.758,.35)
 ghost=p.noise(2.67,5.713,.711,.435)
 shade=p.ramp(ghost,[(.213,'77604C'),(.363,'AB8F6F'),(.496,'DCC09E'),(.617,'EED9B9'),(.772,'FBEDD3')])
 final=p.mix(shade,p.ramp(fiber,[(.24,.466),(.55,.789),(.725,.974)]),.361,'MULTIPLY')
 p.prop('Base Color',p.mix(p.inp(),final,.613))
 e=p.bs.inputs['Emission Strength']
 if not e.is_linked:
  power=e.default_value
  if power>0.:
   p.prop('Emission Color',p.mix(p.inp('Emission Color'),final,.526))
   p.prop('Emission Strength',power*(.81 if kind=='厨窗'else .733))
 p.prop('Specular IOR Level',.237)
 p.bump(fiber,.000213,.411,4)
 return p.m
def pots(base,kind):
 p=Surface(kind,base)
 specks=p.noise(93.357,3.2,.693,.426)
 veneer=p.noise(8.513,3.73,.648,.517)
 if kind=='生铁':
  shade=p.ramp(veneer,[(.272,'0F1010'),(.452,'221E1B'),(.588,'393434'),(.782,'50433B')])
  p.prop('Base Color',p.mix(p.inp(),shade,.538))
  p.prop('Metallic',.747)
  p.prop('Roughness',p.ramp(specks,[(.243,.279),(.475,.449),(.699,.651)]))
  p.coat(.088,.233)
 else:
  coarse=kind=='粗釉'
  stain=p.ramp(specks,[(.253,.564),(.361,.071),(.632,.012),(.751,.28)])
  tone=p.hue(.925 if not coarse else .679,1.038)
  tone=p.mix(tone,p.ramp(veneer,[(.28,.456),(.442,.751),(.637,.963)]),.625 if coarse else .282,'MULTIPLY')
  p.prop('Base Color',p.mix(tone,'321D0D' if coarse else 'AF8C66',p.mul(stain,.552 if coarse else .239)))
  p.prop('Roughness',p.ramp(veneer,[(.264,.227),(.494,.391 if coarse else .295),(.698,.584 if coarse else .431)]))
  p.prop('Specular IOR Level',.363)
  p.coat(.265 if coarse else .306,.226)
 p.bump(veneer,.0016,.281);p.bump(specks,.00036,.294,4)
 return p.m
def fibre(base,kind):
 p=Surface(kind,base)
 dust=p.noise(6.58,4.139,.631,.391)
 weave=p.noise(163.235,3.111,.684,.347)
 tone=p.hue(.981,1.034)
 tone=p.mix(tone,p.ramp(dust,[(.241,.416),(.484,.841),(.737,.998)]),.541,'MULTIPLY')
 p.prop('Base Color',tone);p.prop('Roughness',.793)
 p.prop('Sheen Weight',.317);p.prop('Sheen Roughness',.743)
 p.prop('Specular IOR Level',.154)
 p.bump(weave,.000596,.51,4)
 return p.m
def classify(t,base,area):
 m=re.sub(r'\.\d+$','',base.name).split(' · ')[-1]
 axis='XYZ'.find(m[-1])
 if t in ('大堂石板','廊下石板','房中灰砖','厨廊','侧廊') and ('青砖细砂'in m or '哑光旧砖'in m):return ('厅砖'if t in ('大堂石板','廊下石板')else '灰砖',)
 if t in ('积灰灶台','灶背挡火砖','旧陶灶圈','侧砌砖','灶碹','火口门楣','旧窑砖','砖砌炉灶','灶膛两壁'):
  return ('熏灶背' if t=='灶背挡火砖'else '灰灶沿' if t in ('积灰灶台','旧陶灶圈')else '积火',)
 if t in ('扇心棉纸','透色绵纸','折门纸','客舍 · 门扇绵纸','门扇纸','纸扇芯') and '纸'in m:return ('厨窗' if area=='kitchen'and t=='透色绵纸'else '楮纸',)
 if '黑铁磨口'in m or t in ('锅盖','锅钮','锅耳','铸铁锅'):return ('生铁',)
 if t not in ('萝卜','葱白')and m in ('青白釉','米青釉','白瓷','粗陶','蓝釉陶','赭石花钵','黄釉','酒坛褐釉','茶白釉'):return ('粗釉'if m in ('粗陶','蓝釉陶','赭石花钵','酒坛褐釉')else '瓷釉',)
 if any(u in m for u in ('幔','绛被','朱衾','蓝布','棕布套','红纱','素纱','帐布','花绸','麻巾','麻褥','帐纱','亚麻')):return ('旧布',)
 if axis==-1:return
 if t in ('枞木','厨房木板','西阁','西廊','北廊','廊侧')and ('地'in m or '枞木'in m):
  return ('厢房地板'if t=='枞木'else '油杉' if t=='厨房木板'else '廊板',axis)
 if t=='桌面':return ('案板'if area=='kitchen'else '桌板',axis)
 if t in ('红格裙板','格扇绦环板','折门下板')or re.fullmatch('红[XYZ]',m):return ('褪朱',axis)
 if re.fullmatch('朱[XYZ]',m):return ('旧棂',axis)
 if t in ('侧隔板','西隔扇','西墙','隔墙','厨廊西墙'):return ('直杉壁',1)
 if t in ('门上杉板','南储物间','西大门上间','西大门下间','墙内杉','西厢北壁','厨窗边护墙','厨窗眉板','厨窗下墙','厨窗夹梃'):return ('立杉墙',0)
 if t in ('中厢东壁衬板','床后壁衬','客房 · 直拼墙板','窗间老杉'):return ('壁板',axis)
 if t in ('角柱','门枋','梁头','厨上楼枋','木搁栅','廊檐檩','贯柱','门梃','转柱','老杉转柱','西廊转柱','斗拱昂头','壁枋','堂前护柱','转角榫柱','顶檩','承梁柱','槛枋','楼板横枋','厨窗压边','厨窗边柱','移窗腰枋'):return ('梁柱',axis)
 if t in ('净手扶栏','栏杆','水磨栏脚','扶手','老榆踏步','梯顶柱','梯侧护板','梯背封板','外间腰板','楼梯上槛'):return ('老榆',axis)
 if re.fullmatch('(柜|沿|柱|旧|暖|焦)[XYZ]',m):return ('旧柜',axis)
def dress(s):
 groups={'hall','loft','kitchen','lower','annex','west','middle','sickbed'}
 counts=collections.Counter();cache={};tally=collections.Counter();mapping={}
 # Index sets once. Blender 5.2 Object.users_collection enumerates copies of every collection for each request.
 active={o.as_pointer()for o in s.objects}
 members={}
 for c in bpy.data.collections:
  zone=c.name.split(' ·')[0]
  if zone not in groups:continue
  for o in c.objects:
   if o.as_pointer()in active:members.setdefault(o.as_pointer(),(zone,o))
 print('INDEX',len(members),flush=True)
 for i,(zone,o) in enumerate(members.values()):
  if i%2500==0:print('ASSIGN',i,len(cache),flush=True)
  if o.library or o.type not in {'MESH','CURVE'}or o.hide_render or not o.material_slots:continue
  m=o.material_slots[0].material
  if not m or m.library or not m.node_tree or m.name.startswith(('院落实景','余杭内景')):continue
  key=classify(tag(o),m,zone)
  if not key:continue
  ident=(key,m.as_pointer());kind=key[0]
  if ident not in cache:
   if not any(n.type=='BSDF_PRINCIPLED'for n in m.node_tree.nodes):continue
   if len(key)==2:v=wood(m,'木作',*key)
   elif kind in ('厅砖','灰砖'):v=stone(m,kind)
   elif kind in ('积火','灰灶沿','熏灶背'):v=fire(m,kind)
   elif kind in ('厨窗','楮纸'):v=lightpaper(m,kind)
   elif kind=='旧布':v=fibre(m,kind)
   else:v=pots(m,kind)
   cache[ident]=v
  out=cache[ident]
  if o.data.users>1 or o.data.library or o.material_slots[0].link=='OBJECT':
   o.material_slots[0].link='OBJECT';o.material_slots[0].material=out
  else:o.data.materials[0]=out
  counts[kind]+=1;tally[zone]+=1;mapping[o.name]=out.name
 print('MATERIALS',len(cache),counts,tally,flush=True)
 assert set(tally)==groups and counts['厅砖']>=500 and counts['案板']==2 and counts['直杉壁']>=3 and counts['熏灶背']>0
 return dict(shaderCount=len(cache),counts=dict(counts),rooms=dict(tally),assignment=mapping)
