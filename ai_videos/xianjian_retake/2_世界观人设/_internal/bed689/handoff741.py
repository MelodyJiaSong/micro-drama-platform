"""交接只写既有正式页面。首页各链接由当前登记生成，分项由当版验收表生成。"""
import sys,datetime,collections
from pages729 import R,header,read,pages,states,publish
from ledger729 import sha
v=sys.argv[1]
m=R/v
assert v in ('m50','m51')
a=read(m/'v2/acceptance.json')
assert a['version']==v
s=a['summary']
t=a['tables']
links,reg,base=pages()
assert list(t)==list(base)
g=R.parent/'yuhang741'
limit=read(g/'game/thresholds.json')
game={p.stem:read(p)['result'] for p in g.glob('*.json') if p.stem in ('inn','bed','store','kitchen','west','middle','sickbed','loft','hall')}
assert len(game)==9
cells=sum(x['cells'] for x in game.values())+limit['union']-game['inn']['cells']
frames=sum(len(read(f))for f in (g/'game').glob('*/walk.json'))
actors=[]
for k in states:
 for name in ('project','layout'):
  ent=a['projects'][k][name]
  assert sha(R.parents[4]/ent['path'])==ent['sha256']
 p=read(m/(k+'_through.json'))
 assert p['project']==a['projects'][k]['project']['sha256'] and not p['contacts'] and not p['incomplete']
 assert len(p['portals'])==9 and len(p['measurements'])==21 and sum(i['stations']for i in p['measurements'].values())==4113
 actors.append(read(m/(k+'_actor_branch.json')))
branch=all('detour'in r and not r['ground'] and not r['intersections'] for r in actors)
published=all(next(e for e in reg['assets']if e['id']==reg['buildings'][k]['blender']['id'])['path'].endswith('/'+v+'/'+k+'_689.blend') for k in states)
photo=all(len(r['photos'])==5 for r in t.values())
assert photo and s['photos']==65
status=collections.Counter(i['status']for r in t.values()for i in r['dimensions'])
def clean(x):return str(x).replace('|','／').replace('\n',' ')
title={'inn':'门前与院落','hall':'大堂与柜台','loft':'二楼回廊','bed':'逍遥卧房','sickbed':'李大娘卧房','store':'柴房','kitchen':'后厨','west':'西客房','middle':'中客房','lower':'楼下客房','annex':'楼下厢房'}
state=lambda k:'常态' if k=='yuhang' else '打斗后'
text=header()
if published:
 text+=f'当前实例页登记的整楼为 **{v}**，下表机位、布局和静态测量对应同版工程。'
else:
 text+=f'**本轮复测 {v}，上方实例页仍指向上一登记版。** 表内链接用于定位机位。核对本轮工程请使用文末两条打开命令。'
text+='分项结论、整体终审和正式发布分开计数。\n\n'
schema=m/'v2/registered.json'
schemaCount=read(schema).get('schemaPassed',0) if schema.exists() and published else 0
text+=f"""## 验收进度

11 个空间有 13 张验收表。大堂和回廊分别检查常态、打斗后，其他空间共用常态。每表八项全过才可送整体终审。

|项目|已核对结果|
|---|---|
|建模与五向定装|{s['model']}/11 个空间，{s['photos']}/65 张独立原图，含 13 张广角与 13 张俯视|
|本版勘景与等身替身|{s['survey']} 张工程机位图，{s['actor']}/13 张表已有房间静态测量|
|独立复审覆盖|{s['reviewed']}/13 张表已有独立结论，已审 {s['assessed']}/104 项|
|独立复审结果|通过 {s['valid']}/104，未通过 {status['未通过']}，证据不足 {status['证据不足']}，待审 {status['待审']}|
|分项完成|{s['itemComplete']}/13 张表，{s['allInstances']}/11 个空间，按表等权进度 {s['weighted']:.2f}%|
|本版正式登记结构核验|{schemaCount}/13 张表已证实通过|
|整体终审与最终验收|{s['signed']}/11 个空间|
|正式发布|{s['published']}/11 个空间|

## 资产清单与独立结论

权重依次为原著 20%、结构与尺度 20%、家具道具 10%、材质光影 15%、电影美术 15%、基础拍摄 10%、完整性 5%、页面和工程 5%。未审项按零计，旧版分数不叠加。

|机位主页|标识|原著|结构|陈设|光影|美术|拍摄|完整|使用|权重合计|
|---|---|---|---|---|---|---|---|---|---|---|
"""
for q,r in t.items():
 dims='|'.join(i['status'] for i in r['dimensions'])
 text+=f"|[{r['title']}]({r['homepage']})|`{q}`|{dims}|{r['weight']}%|\n"
issues=[(q,i)for q,r in t.items() for i in r['dimensions']if i['status']in ('未通过','证据不足')]
if issues:
 text+='\n### 需要复测的项目\n\n|位置|分项|证据|复测办法|\n|---|---|---|---|\n'
 for q,i in issues:text+=f"|{q}|{i['name']}|{clean(i['detail'])}|{clean(i['retest'])}|\n"
text+=f"""
## 实机与重建对照

用隔离的原版存档复玩 9 个有实机依据的区域，按区域去重记录 {cells} 个可到达格，留存 {frames} 帧。扩大院东搜索后补足 {limit['recovered']} 格。原版 (94, 28) 两次测量出现不同通行结果，不指定为稳定落脚点。暗板过场按原输入复放，21 帧与前次记录逐帧相同。住客房间的背面、镜头外街巷、植被和磨损细节属美术推断。楼下客房与厢房为影视扩建，尚无原版室内依据。

|空间|位置、实机线索与补景|处理与复测重点|
|---|---|---|
"""
for q,r in t.items():
 if r['instance']=='yuhang':text+=f"|{title[r['card']]}|{r['research']}|{r['history']}|\n"
text+="""
## 空间与动作交接

- 两态共用米制坐标。正 X 向东，正 Y 向北，正 Z 向上。一楼地面为 0，二楼为 3.60 米。正门槛中心为 (3.40, −12.50, 0)。站在街上朝北看，井在门右，井心平面坐标 (7.52, −20.731)。
- 正门进大堂，柜台在西。李大娘卧房从一楼北侧进。楼梯由东向西上行，共 20 级，每级高 0.18 米。上楼向东依次经过西客房、中客房和逍遥卧房。暗口连下方柴房，开足机关后分段对齐上下落点。
- 井边的蓝、褐衣盆对应事件 86 与 87，携盆时关闭同号集合。打斗后只改变中席一凳、一杯及茶渍。从回廊向下看须沿用同一状态。厨房灶后增补护壁和四个铁锅盖，西侧出门已避开树身。
- 东向接口 (13.69, −16.03)。东南篱口 (10.95, −26.58) 可向南至横街 (10.95, −39.471)。西南巷与后街远院为借景。两态各复测 9 个门洞、21 条主通路及 4,113 个采样点，未发现接触。
"""
if branch:
 text+='- 横街以南旧直线碰到香樟，弃用。往远院沿树东侧经 (−2.94, −42.256)、(−3.27, −43.40)、(−4.426, −44.90) 接回旧路。两态均复测双向、横街和转身，每态 '+str(actors[0]['poses'])+' 个静姿均无碰撞或落脚告警。\n'
else:
 text+='- 补景远院旧路线穿过香樟，每态出现 21 个穿碰姿态、44 条脚下告警，暂停使用该段。正在复测东侧绕行。\n'
text+='- 等身替身高 1.77 米、肩宽 0.55 米。测量只覆盖已记录的静态姿态和开合行程。连续攀爬、抓握、武打、承重与表演节奏留给动作制作。\n'
text+="""
## 正式发布阻塞

实际运行 `tools/environment_review.py` 的 `check_court` 得到“院落实物与布局不符 井心”。第 1023 行固定井心 X 为 −0.72，实机相对位置和本版工程要求井在门东，X 为 7.52。第 1861 行另按旧流程取末两轮审查。工程保留实机方位，共享校验器与旧审查原件均保留。分项或整体终审通过也不代替正式发布回执。

## 打开本轮整楼

在仓库根目录使用 PowerShell，第一行打开常态，第二行打开打斗后。各工程内已打包卧房和柴房，布局文件位于同一目录。

```powershell
"""
for k in states:text+='& "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" --disable-autoexec "'+a['projects'][k]['project']['path']+'"\n'
text+='\x60\x60\x60\n\n|实例|工程摘要前 16 位|布局摘要前 16 位|对象数|\n|---|---|---|---|\n'
for k,r in a['projects'].items():text+=f"|{state(k)}|{r['project']['sha256'][:16]}|{r['layout']['sha256'][:16]}|{r['objects']:,}|\n"
text+=f"""
## 复核索引

所有文件归入仙剑项目的 `2_世界观人设/_internal`。本页显示正式资产入口，底层记录供回查。

- `yuhang741/game` 保存实机输入、原帧、坐标、扩测和机关记录。
- `bed689/{v}/v2/acceptance.json` 保存各项判据、依赖文件、摘要、审查人、结论与复测依据。原图见 `selection.json` 和 `variants.json`，勘景见 `inspection`，两类图片用途分开。
- `bed689/{v}/checks729` 与同目录的测量文件记录实际检查。旧直线与绕树复测在 `traces/branch741`，发布冲突在 `v2/release_diagnostic.json`。
- 旧版记录从 `bed689/m38/v2`、`geometry729/return46`、`yard729/return46` 和 `interiors729` 追溯，历次交接快照在 `bed689/729/nav`。
"""
for person,info in a['reviews'].items():text+=f"- 本轮独立审查 {person} 见 `{info['verdict']['path']}`。\n"
if a['final']:text+=f"- 整体终审为{a['final']['status']}，原件在 `{a['final']['report']['path']}`。\n"
publish(text)
