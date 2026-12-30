"""当前余杭客栈独立验收的送审目录。读取既有工程和视图，不给结论。"""
from pathlib import Path
import json,sys,re,hashlib
R=Path(__file__).resolve().parent
root=Path.cwd().resolve();relative=lambda f:Path(f).relative_to(root).as_posix()
def read(q):return json.loads(q.read_bytes())
def digest(path):
 with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def create(ver,worker,flags,details,focus=''):
 match=re.fullmatch(r'([a-z]+)final(after)?(\d+)',worker);assert match
 card,after,num=match.groups()
 site='yuhang_after'if after else 'yuhang'
 m=R/ver
 assert re.fullmatch('m[0-9]{2,3}',ver) and m.resolve().parent==R
 photo=read(m/'variants.json')[site] if after else read(m/'selection.json')
 name={'hall':'大堂','loft':'二楼回廊','inn':'门前与院落','bed':'李逍遥卧房','kitchen':'后厨','middle':'中客房','west':'西客房','sickbed':'李大娘卧房','store':'柴房','lower':'一层西端补景房','annex':'梯后补景房'}[card]+(' · 打斗后'if after else ' · 常态')
 which=sorted({int(q)for q in flags});assert all(1<=q<=8 for q in which)
 stage='首次独立全审'if len(which)==8 else '增量复审'
 model=m/(site+'_689.blend');layout=m/(site+'_layout.json')
 snap=read(m/(site+'_daylight.json'))
 assert snap['project']==digest(model) and snap['desk']==digest(layout)
 cams=read(m/(site+'_'+(''if card=='bed'else card)+'views.json'))
 deck=[];paths=set()
 def add(tag,f):
  assert f.is_relative_to(R) and '..'not in f.parts
  if f in paths:return
  paths.add(f);deck.append([tag,relative(f)])
 angles=['正向','反向','侧向','广角全景','俯视布局']
 for display,fn in zip(angles,photo[card],strict=True):add('写实定装 · '+display,R/fn)
 def show(which,v,desc):
  if which in ('bed','store'):
   path=site+('_store'if which=='store'else '')
   return add(desc,m/'inspection'/path/(v+'.jpg'))
  sub=('plans_'if v=='plan'else 'house_')+site
  add(desc,m/'inspection'/sub/(which+'_'+v+'.jpg'))
 for k,t in zip(('front','reverse','side','wide','plan'),angles,strict=True):show(card,k,'整楼勘景 · '+t)
 for arg in details.split(','):
  if not arg:continue
  code,caption=arg.split('=')
  if code.startswith('$'):
   path=R/code[1:]
   assert not path.is_absolute()or path.resolve().is_relative_to(R)
   add(caption,path)
  elif code.startswith('/'):add(caption,m/'inspection'/code[1:])
  elif '.'in code:
   other,key=code.split('.')
   show(other,key,caption)
  else:show(card,code,caption)
 assert len(deck)>=10
 version=dict(version=ver,site=site,card=card,name=name,stage=stage,assess=which,project=snap['project'],layout=digest(layout),axes=snap['geometry'],reference=[digest(R/i)for i in photo[card]],cameras=digest(m/(site+'_'+(''if card=='bed'else card)+'views.json')),focus=focus)
 poses=[(k,cams[k]['camera'],cams[k].get('lens','正交')) for k in ('front','reverse','side','wide','plan')]
 base=read(layout)[card]['anchors']
 door=[(k,[round(float(v),3)for v in b[1:]])for k,b in base.items()if any(z in k for z in ['门','梯脚','转角地槛','井心','椅','床','窗格','台阶','灶头','竹笠'])][:16]
 info=f"余杭客栈环境资产分项验收 v2。{stage}，本次负责编号 {which}。只判断本次受审维度。对象 {name}，Instance {site}，实际工程 {version['project']}，布局 {version['layout']}。单位米，+X 向东、+Y 向北、+Z 向上，一楼 0 米、楼上 3.6 米。五个基准机位和焦距 {poses}。物体原点记录 {door}，装饰原点不一定在网格中心。请按实机、五向定装、整楼勘景和你的实测判断，明确图号和盲区。"
 if card in ('lower','annex'):info+='本房为新增补景，原作只能核对相邻区域。只按可证关系验证新增空间是否挤占原有位置。'
 if after:info+='这是本片的打斗后布景。中席有倒凳、倒杯与茶渍，核实是否影响上下层方位或出入。原作可查基础场地，状态变化属于本片美术设计。'
 info+=focus
 dest=R/worker
 assert not dest.exists()and not any((root/'.audit/adhoc_agents').glob('*/room689/spawns/'+worker))
 dest.mkdir()
 for fname,doc in [('scope',version),('bundle',deck)]: (dest/(fname+'.json')).write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n','utf8')
 (dest/'evidence.txt').write_text(info,'utf8')
 print(worker,stage,which,'proofs',len(deck),'present',sum((root/f[1]).exists() for f in deck),flush=True)
if __name__=='__main__':create(*sys.argv[1:])

