"""用已登记的房间、通路、状态和签核生成客栈交接。校样始终保留在内部。"""
from catalog698 import *
from urllib.parse import urlencode
from evidence698 import minimum
import re
m=R/sys.argv[1];active='--active'in sys.argv
if not active:
 import runpy
 bundle=runpy.run_path(str(R/'publishInn698.py'))
 source=bundle['reg'];tree=bundle['tree']
else:
 from tools import asset_registry as ar
 source=reg;tree=read(d/ar.SPACES);sign=read(m/'asset_acceptance.json')
 assert sign['photos']==65 and sign['passages']==11 and len(sign['spaces'])==13 and not sign['studio']['draft']
 tested=read(m/'page_acceptance.json')
 assert {a['instance']+'/'+a['card']for a in tested if a['standalone']and a['checked']and a['references']==5}=={k+'/'+a for k in STATES for a in source['buildings'][k]['cameras']}
table={a['id']:a for a in source['assets']};home=source['environments'];tick=chr(96);fence=tick*3
def link(title,**kwargs):
 return '['+title+'](http://127.0.0.1:8766/drama?'+urlencode(dict(drama=d.as_posix(),**kwargs))+')'
def site(k='yuhang',card='hall',label='整楼主页'):
 return link(label,deck='library',kind='background',space='yuhang',instance=k,camera=card,pose='view-floor')
def env(c,k='yuhang',label=None):
 return link(label or home[c]['title'],deck=home[c]['deck'],id=c,instance=k)
def cmd(k,card,angle,act=''):
 b=Path('C:/Program Files/Blender Foundation/Blender 5.2/blender.exe');py=root/'tools/open_environment.py'
 assert b.is_file() and py.is_file()
 return [fence+'powershell',"& '"+str(b)+"' --python '"+str(py)+"' -- '"+d.name+"' '"+k+"' '"+card+"' "+angle+(' '+act if act else ''),fence,'']
def status(k,c):
 if not active:return '待独立验收'
 x=next(a for a in sign['spaces']if a['instance']==k and a['area']==c)
 assert len(x['signedBy'])>=minimum(c)
 return str(len(x['signedBy']))+' 轮连续通过'
def n(v):return ('%.4f'%v).rstrip('0').rstrip('.')or '0'
def pt(seq):return '、'.join(n(v)for v in seq)
base='yuhang';after='yuhang_after';ids='inn hall sickbed store kitchen lower annex loft west middle bed'.split()
assert set(ids)==CARDS
q=read(m/'yuhang_fabric.json');hatch=read(m/'hatch_alignment.json')
axes=read(m/'site.json');offset=axes['blenderToWorld']
hallshade=read(m/'yuhang_materials.json')
txt=['# 余杭客栈 · 整楼勘景与资产交接','']
if not active:txt+=['内部校样，工程与审查尚未发布。','']
txt+=[site(label='一楼剖面')+'　'+site(card='loft',label='二楼剖面')+'　'+env('bed')+'　'+site(after,label='打斗后的整楼')+'　'+env('loft',after,'从回廊俯看中席'),'']
txt+=['在剖面上点房间名可查看写实定装、游戏参照、实测模型与复核路线。点底图可以放大并隐藏标记。工程下载和打开命令集中在实例页。下方链接需要本机管理服务运行。','']
if active:
 txt+=['共验收 11 个空间。大堂与回廊另有打斗后的变景，合计 13 套资料、65 张写实定装和两份整楼工程。各轮复核分别操作游戏，再在同版工程内选择测量区段。两个补景房间在相邻区域核对原作，房间本身按实景设计验收。','']
txt+=['## 选空间与状态','',
'| 空间主页 | 位置 | 辨认与通行 | 定装 | 独立复审 |',
'|---|---|---|---|---|']
where={
 'inn':('门外','石井、两色晾衣与对街小巷。用巷口和门槛确定朝向。'),
 'hall':('一楼','中席白壶，北席黑陶壶。西侧柜台和木梯，北墙两道格门。'),
 'sickbed':('一楼北侧','东侧帐床与矮灯，靠北格窗。出门到大堂，西侧可往梯脚。'),
 'store':('一楼东北','两组共十一只酒坛、两桶、两列柴堆。西北踏木通向暗口。'),
 'kitchen':('一楼西侧','从柜台边的砖廊往西，再转向北。两座双眼灶，菜案前留出端盘通道。'),
 'lower':('一楼西端 · 补景','从后厨侧廊进入。深蓝帐床、斗笠与挂巾。原作只核对到相邻厨房。'),
 'annex':('一楼梯后 · 补景','由梯后进入。浅色帷帐与灰蓝铺被。原作只核对到大堂与木梯。'),
 'loft':('二楼','西端上梯，沿北廊向东经过三间房，栏外能看中席。'),
 'west':('二楼西端','桌边三椅与白花，北窗下有花盆。入门先避开门扇再转弯。'),
 'middle':('二楼中央','方桌东、南两把椅子。西墙两幅墨竹夹一幅疏梅。椅背处转身要小。'),
 'bed':('二楼东端','从偏西的红格扇进。矮榻在西北，书案在东北，书架间净宽约 1.08 米。')}
for k in [base,after]:
 for c in ids if k==base else ['hall','loft']:
  a,b=where[c];title=home[c]['title']
  st=home[c] if k==base else home[c]['variants'][k]
  if k==after:
   title+=' · 变景'
   b='中席一只杯子倒下，茶水洒在桌面，南侧凳倒向过道。'if c=='hall'else '由上层辨认中席和移位的凳子，与楼下同一状态。'
  txt+=['| '+env(c,k,title)+' | '+a+' | '+b+' | v'+st['master']['version']+' · '+str(len(st['views']))+' 图 | '+status(k,c)+' |']
txt+=['','常态和打斗后各有一个完整工程。变景只单独登记大堂和回廊，其他九处沿用常态定装。两套工程共用同一坐标。五图用于核对材质与光感，站位、尺度、遮挡和跨室衔接按 Blender 实测值。最终拍摄背景需另按所选机位制作写实图。','',
'## 坐标与通路','',
'单位为米。+X 向东，+Y 向北，+Z 向上。大堂门槛中点在 Blender 为 ('+pt(q['threshold'])+')，对应场地拍摄原点。把 Blender 坐标加上 ('+pt(offset)+') 即可换算为场地坐标。目录节点的位置为相对父节点的中心。俯视图上北下南。','',
'主楼连檐宽约 28.34 米、进深约 20.87 米。一楼基准面 Z = 0，二楼 Z = 3.60。木梯 20 级，名义级高 0.18 米。家具、门扇和过道均有占地，房间尺寸代表外廓。','',
'| 通路 | Blender 定位点 X、Y、Z（米） | 开口宽 × 高（米） |',
'|---|---|---|']
for pair in read(m/'yuhang_through.json')['portals']:
 start,end=pair['start'],pair['end']
 txt+=['| '+('院门'if end=='inn'else home[start]['title'])+' ↔ '+('大堂'if end=='inn'else home[end]['title'])+' | '+pt(pair['origin'])+' | '+n(pair['width'])+' × '+n(pair['height'])+' |']
txt+=['| 楼梯上段与回廊 | −8.25、−2.835、3.6 | 1.388 × 2.05 |',
'| 逍遥卧房 ↕ 柴房 | '+pt(hatch['origin'])+' | 水平开口 0.90 × 1.00 |','',
'门洞按结构内缘计，开扇、移凳和持物会改变实际净宽。暗口定位点取洞口中心，转轴在北缘。开启时须避开盖板扫过的区域。','',
'## 进门看院落','',
'面向正门，实机的井在右、小屋在左。本片按写实定装把井放在门轴左手，井心距轴线 4.12 米，距正门向南 8.23 米。对面改为带瓦檐的院门。院地剖视中 1 是门石，2 是井，3、4 是提桶和木桶，5、6 是两只搭布盆，7、8 是院东一盆一桶，9 是对门。井沿的提桶为新增道具。','',
'## 打开逍遥的抽屉','',
'整楼工程已装好三只抽屉。大纲里搜「屉 · 选中后」，选上、中或下屉控制物体，按 G、X，输入 0.233，回车。拉手、面板与屉身会一起沿 X 轴移动。行程上限 25 厘米。用撤销回到关闭位置。','',
'## 从柴房出暗口','',
'盖板朝北掀至 88°，让开盖板和木舌的运动范围。等身替身在洞中转向南，竖直升高至靴底比二楼地面高 12.8 厘米，再向南平移约 86 厘米，最后落脚。从洞内直接斜移会让腿穿过楼板。','',
'两版工程分别检查了 353 个盖板位置和 436 个替身姿态，均未发现穿插。作为对照，直接斜出的 340 个姿态中有 105 个碰到楼板或过口枋。出洞实测从双脚已经离开高垛的位置开始，只检查体积。独杆用于交代动作方向，未核验悬空时的抓握、支点和承重。','',
'## 摄影和排演范围','',
'西南侧斜阳，高度约 '+n(round(hallshade['suns'][0]['altitude'],1))+'°。两套工程的太阳方向、灯光参数和 '+str(hallshade['summary']['materials'])+' 种在用材质一致。色彩管理采用 AgX，Medium High Contrast，曝光 −0.36。写实图保留独立的纹理和曝光。','',
'小型云台按半径 16 厘米的球形包络计算。沿 21 段通路及 48 段局部路线，以 1.24、1.50、1.74 米三档高度分别复测，折角处先停再变向。大堂往梯后厢房的柱边最窄，机身外仍有约 12 厘米余量。检查没有覆盖脚架、操作员、运动模糊、对焦或具体构图。','',
'走位、端盘、卧姿、触及与脚底支撑按等身替身的离散姿态检查。楼梯、暗口与竖杆供虚拟勘景。未验证真人承重、实搭结构或连续动作的受力。','',
'## 原作与布景的边界','',
'- 原作可核对各门去向、两层动线、卧房与柴房的竖向联系。换图不能直接折算建筑米数。窗口高度、踏步、门轴与通行尺度由实景需求确定。',
'- 卧房低格盘有可见方格，游戏未确认用途，因此没有放棋子。柴房地面的灰褐方物按编织垫处理，名称和材质属于美术推断。',
'- 西端客房和梯后厢房均为补景。两处有独立五图、门位和工程实测。院门外的巷道只延伸至已建景深边界。','',
'## 用 PowerShell 打开整楼','']
for k in [base,after]:
 proj=source['buildings'][k];a=table[proj['blender']['id']]
 txt+=['### '+proj['state'],'',site(k)+'　'+tick+a['id']+tick+'　v'+a['version'],'','工程 SHA-256　'+tick+a['sha256']+tick,'',*cmd(k,'hall','floor')]
txt+=['### 直接定位','']
for title,card,angle,act in [('北廊三间房与楼梯','loft','three',''),('逍遥卧房全貌','bed','front',''),('查看床脚暗板开启位置','bed','hinge','open'),('从柴房仰看暗口','store','dark','open'),('床尾窗外推','bed','window','ajar')]:
 txt+=[title,'',*cmd(base,card,angle,act)]
txt+=['直接打开工程时默认用实体视图，方便快速检查门位和尺寸。看材质与光照时，在三维视口按 Z，选择「渲染」。','',
'每行命令都能单独复制到 PowerShell 运行。命令会在独立进程中定位，不会自动保存。修改时请另存副本，避免改变原工程的文件摘要。']
dest=art/'余杭客栈_环境资产交接.md'if active else R/(m.name+'_handover_draft.md')
body='\n'.join(txt)+'\n'
assert body.count(fence+'powershell')==7 and body.count('deck=sets')>=13
if active and dest.exists():assert dest.read_text('utf8')==body
dest.write_text(body,encoding='utf8',newline='\n')
print('HANDOVER',dest.name,len(body),len(re.findall('http://127.0.0.1:8766',body)))

