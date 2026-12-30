"""只有一个读者入口。外链仅指向可由项目树恢复的地点、实例、机位；审稿文件为内部原件。"""
from pathlib import Path
import sys,json,hashlib,re,datetime
from urllib.parse import quote
R=Path(__file__).resolve().parent
doc=R.parents[1]/'余杭客栈_分项验收.md'
d=R/'729/nav';d.mkdir(exist_ok=True,parents=True)
drama=R.parents[2]
base='http://127.0.0.1:8766'
url=base+'/file/'+quote(doc.relative_to(Path.cwd()).as_posix(),safe='')
lib=base+'/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background'
site=lib+'&space=yuhang'
title='余杭客栈 · 分项验收与交接'
read=lambda f:json.loads(f.read_bytes())
hx=lambda b:hashlib.sha256(b).hexdigest()
states=['yuhang','yuhang_after']
ver='m46'
def pages():
 reg=read(drama/'_internal/asset_registry.json');tree=read(drama/'_internal/environment_spaces.json')
 rooms=read(R/'m38/v2/acceptance.json')['tables']
 bg='ai_videos/xianjian_retake/stages/continuity/library/background/world/town/yuhang'
 links={site:dict(label='余杭客栈',item=bg)}
 for k in states:
  links[site+'&instance='+k]=dict(label=reg['buildings'][k]['state'],item=bg+'/instance/'+k)
 for q,t in rooms.items():
  k=t['instance'];c=t['card']
  assert k in states and c in reg['buildings'][k]['cameras']
  id='yuhang.'+c;path=[]
  while id!='yuhang':
   assert id not in path and tree['nodes'][id]['site']=='yuhang'
   path.insert(0,id);id=tree['nodes'][id]['parent']
  link=t['homepage']
  assert link==base+'/drama?drama=ai_videos%2Fxianjian_retake&deck='+reg['environments'][c]['deck']+'&id='+c+'&instance='+k
  links[link]=dict(label=t['title'],item=bg+'/instance/'+k+'/'+'/'.join(path)+'/camera/'+c)
 assert len(links)==16
 return links,reg,rooms
def publish(body):
 data=body.strip()+'\n'
 links,_,_=pages()
 targets=re.findall(r'\]\(([^)]+)\)',data)
 assert set(targets)==set(links)and len(targets)==16
 v=doc.read_bytes();pin=d/'last.sha256'
 if not pin.exists():
  assert '版本 **m38**'in v.decode('utf8')
  raw=d/'m38.snapshot'
  if not raw.exists():raw.write_bytes(v)
  assert raw.read_bytes()==v
 else:assert pin.read_text('ascii')==hx(v),'交接文件有并发变更'
 if v!=data.encode('utf8'):
  prev=d/(hx(v)[:14]+'.snapshot')
  if not prev.exists():prev.write_bytes(v)
  tmp=d/'delivery.part'
  tmp.write_bytes(data.encode('utf8'))
  assert doc.read_bytes()==v
  tmp.replace(doc)
 pin.write_text(hx(doc.read_bytes()),'ascii')
 spec=dict(title=title,url=url,sha256=hx(doc.read_bytes()),links=links)
 (d/'targets.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2),'utf8')
 print(url,len(targets),spec['sha256'],flush=True)
def header():
 links,reg,rooms=pages()
 current=[]
 for k in states:
  b=reg['buildings'][k]
  actual=next(i for i in reg['assets'] if i['id']==b['blender']['id'])
  current.append('['+('常态' if k=='yuhang' else '打斗后')+']('+site+'&instance='+k+') · '+k+' · '+actual['id']+' v'+actual['version']+' · '+Path(actual['path']).parent.name)
 return '# 余杭客栈 · 环境分项验收与交接\n\n'+('[地点主页]('+site+')　｜　'+'　｜　'.join(current))+'\n\n左栏从 **AI Videos → 仙剑奇侠传 → 1_资产库 → 场景背景 → 仙剑世界 → 余杭镇 → 余杭客栈** 进入。打开 **分项验收与交接** 可回到本页。选常态或打斗后可下载整楼与布局，展开楼层或区域可查看各机位。\n\n'
def stage():
 links,reg,rooms=pages();art=read(R/'geometry729/verdict.json')['tables']
 records={k:read(R/ver/(k+'_daylight.json'))for k in states}
 text=header()+'''## 正在复测的版本
本轮制作工程为 **m46**，两份可独立打开的整楼副本各含 37,103 个对象。上面的链接始终指向当前登记版本，实例名称后标出登记编号与版次。新工程在完成验收前不计入正式发布。

**已找回的验收基线**为 m38 的 19/104 项，加权进度 23.46%。该数字仅描述旧版，不能直接沿用到 m46。当前已完成 11/11 区建模。上一版针对室内原著与陈设的 24 项独立检查通过 22 项，m43 的空间尺度通过 13/13 项，基础拍摄通过 9/13 项。本轮已完成 65/65 张高清五向图的文件、来源和像素去重核验。m45 试走时，东南巷碰到事件衣盆和横街远铺。m46 保留衣盆位置，将铺面及其附属件整体向东退 5.68 米。新街口、机位和光照将另做独立复核。独立终审 0/11，正式发布 0/11，最终验收 0/11。

## 空间与实例

表中“尺度”和“拍摄”为 m43 独立审查的历史结论。院内尺度只到入口。每个空间须在交付版本完成八项复核。

|官方机位页|标识|尺度|拍摄|本轮核查|
|---|---|---|---|---|
'''
 for q,t in rooms.items():
  c=t['card'];a=art[q]
  item={'inn':'井在正门右侧。新增东南与东向通道。','hall':'中席、柜台取用和梯脚回身。','loft':'梯角小盆、二层格扇与楼下席面。','lower':'影视扩建。门外通过砖廊到厨房。','annex':'影视扩建。双扇门接梯后过道。','store':'暗口、踏足和手边净空。','bed':'翻板、窗扇和屉柜。','kitchen':'双联窗、两组灶和端盘转身。','sickbed':'南门接大堂一楼，核对新登记。','west':'西端第一间，入门绕开折扇。','middle':'从西向东第二间，核对椅后转身。'}[c]
  text+='|['+t['title']+']('+t['homepage']+')|'+q+'|'+a['2']+'|'+a['6']+'|'+item+'|\n'
 text+='''
## 场地交接

米制，X 向东，Y 向北，Z 向上。正门槛中点 (3.40, −12.50, 0)，二楼地面 3.60 米。朝向主楼时右为东，井心 (7.52, −20.731)，井沿提桶为补景。蓝、褐两盆分别属于事件 86、87，演员携盆时关闭同号集合。东南通道穿过 (10.95, −26.58)，至横街 (10.95, −39.471) 向西转，向东衔接点 (13.69, −16.03)。西南巷为远景设计。

沿楼梯向东，依次为西客房、中客房、李逍遥卧房。李大娘卧房从大堂一楼北侧进入。常态与打斗后共用整楼，变化限中席一凳、一杯及茶渍，独立核查大堂和回廊所见。连续攀爬、握持、武打及承重尚未验证。

## 打开制作副本

从仓库根目录运行以下 PowerShell 命令，任选一行打开对应状态。

```powershell
'''
 for k in states:
  p=(R/ver/(k+'_689.blend')).relative_to(Path.cwd()).as_posix()
  text+='& "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" --disable-autoexec "'+p+'"\n'
 text+='\x60\x60\x60\n\n内部复核资料在项目的 `2_世界观人设/_internal/bed689`。工程指纹、历史分项表和独立报告分别保留于 `m46`、`m38/v2`、`interiors729`、`geometry729` 和 `yard729`。'
 publish(text)
if __name__=='__main__':stage()
