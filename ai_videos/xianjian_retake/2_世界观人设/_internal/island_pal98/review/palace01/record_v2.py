from pathlib import Path
import sys,json,hashlib
base=Path(sys.argv[1])
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def render(inst,w):
 d=base/'review'/w
 assert not (d/'receipt.json').exists()
 kit=base/'kits/v2'/(inst+'_palace.json')
 j=json.loads(kit.read_bytes());aft=inst.endswith('after')
 q=json.loads((d/'journal.json').read_bytes())
 assert (d/'corner.txt').read_text('utf8').strip().endswith('END')
 assert sha(d/'baseline.md')==q['baseline']
 env=j['project']['sha256']
 layout=j['layout']['sha256']
 id=q['identity']
 thread=q['thread']
 versions='after_palace hd02/02/02/02/01' if aft else 'palace hd03/05/06/07/04、palacereverse hd01 全组、palaceincense hd01/01/01/01/04'
 cams='palace → after_palace' if aft else 'palace、palacereverse、palaceincense'
 title='遇袭后 · 安葬前' if aft else '首访 · 宫内尚安'
 scene='../../north02/renders_'+inst+'_1152/'
 dep=f'{id} / {inst} / north02，工程 {env}，布局 {layout}，五向 {versions}，详见 ../../kits/v2/{kit.name} SHA256 {sha(kit)}。'
 names=['原著还原度','空间结构与尺度','家具和道具','材质与光影','电影美术质量','基础拍摄可用性','环境资产完整性','页面及工程可用性']
 wt=[20,20,10,15,15,10,5,5]
 rules=['实机路线、地标关系和状态，标出推断','工程净尺度、邻接、三洞和人体比例','陈设数量与位置、朝向与状态，实体不互穿','同方向材质、反光、曝光和受光位置','远中近层次、造型连续和近观细节','真人尺度站转、承重、触达、通行及视域','schema、状态、版本、视图、空间交接','主页与导航、版本隔离、大图、实例下载及打开']
 items=[]
 def add(ok,evidence,issue,retest,depends):
  items.append(dict(status='通过' if ok else '未通过',evidence=evidence,issue=issue,retest=retest,depends=dep+depends))
 add(not aft,
 'baseline.md、observations.md、route1/walk.json、route2/walk.json、registry.txt。'+('lateral/00012.png、altar/00015.png、altar/00016.png 与 standins_world.txt 的匣盖、../../photos/hd02/after_palace/side.png 对读。' if aft else 'route1/00000.png、route1/00004.png、route2/00012.png、entry/00004.png 至 00012.png 与工程三卡对读。'),
 '遇袭后角匣实机已打开，工程与定装沿用闭合。' if aft else '无',
 '对照已锁定的侧门与祭坛实机帧，核对开盖轮廓及两个状态分离。' if aft else '保持本项。仅在路线、关键地标或本状态发生变化时对照锁定帧。',
 f"独立原作基准 {q['baseline']}，存档 {q['checkpoint']['sha256']}。")
 add(True,'measurement.txt 的洞、界、实走、转身，contacts.txt 的替身 3–6，navigation.txt 的空间连接。三洞与 1315 个空景采样点，四名站姿替身 1.61–1.75 m。','无','锁定本次厅体净跨、邻接、门洞和通行结果。只有墙线、楼面、门框或路径上的几何变化时重测相关段。','地面层厅体、南甬道及北侧两个接口。无跨层。')
 add(False,'objects.tsv、standins_world.txt、corner.txt、measurement.txt。'+('原图 hd02/after_palace 四向和 hd01 俯视，实渲 after_palace 五向。' if aft else '原图 hd07/palace/wide.png、hd01/palacereverse/plan.png、hd01/palaceincense/side.png、hd04/palaceincense/plan.png，与同名实渲。'),
 '木匣与盖分别穿墙约 142 和 144 mm。'+('匣未开，供案蜡数从 6 变 8，火焰位置不守同一世界坐标。' if aft else '主卡广角 9 烛，斜望多向 5 烛且俯视缺炉，炉卡耳轴、足数、垫距与毯间距不一。'),
 '以台、匣、供案和炉的世界坐标为准。移出墙面并验匣盖余量，逐向复核六烛与火焰序号、三足双耳、双垫、毯边比例和可见状态。','供区共用道具几何及各向定装，含匣的实例状态。')
 add(False,'standins_world.txt 的材质，'+scene+'course_hall.jpg，各卡五对原图与工程实渲见下表和 audit.json。','工程与定装石材纹理尺度、炉铜反光、毯纹与光区不合。'+('遇袭后五向实渲均较亮，地面缺定装的踩痕湿反光。' if aft else '主卡反向高窗关系与炉卡近景明暗不连贯。'),'在同一相机位、同曝光和同色彩管理下，对正窗区、受光石面、侧光铜器和毯面。复核改动过的方向和共享材质在另一状态的表现。','共享着色节点、灯光、相机和本状态定装。')
 add(False,'各卡 front、side、wide 及反向原图与工程实渲。'+scene+('after_palace_side.jpg、after_palace_front.jpg。' if aft else 'palacereverse_side.jpg、palaceincense_front.jpg、shrine_open.jpg。'),'定装与工程主像手势冠形、衣袖造型和胁侍面部层次不连续，炉的兽首、爪足和浮雕细节不足以支撑近观。','固定雕像和炉具外形，在人物高度的斜向、中近景和反面逐一检查面部、衣袖连接、兽足轮廓与金属起伏。','共用像组与炉具的近景几何及相机可见细节。')
 add(False,'contacts.txt、corner.txt、reach.txt、measurement.txt、standins_world.txt。'+('restage_shuiyue_after_1152/fallen_top.jpg、fallen_north.jpg。' if aft else 'practice_shuiyue_1152/palace_side.jpg 与三卡相机投影。'),
 '两人足部悬垫 17 mm，膝离垫 59.2、62.5 mm，匣盖无完整开合空间。'+('1 号伏卧与炉相交 493 对面，墙边两人仅占位，未提供坐姿支撑。' if aft else '斜望正向木匣出画，炉卡侧向及反向不能复现定装双垫可见范围。'),
 '重摆膝、小腿、踝与髋后测垫面接触，测试移位后匣盖两端和中间角，复算广中近与反打遮挡。'+('重测 1 号离炉与地毯的间隙及两名伤者的承重。' if aft else '重新投影侧望木匣、三尊头部和炉卡两垫。'),'最终求值网格、可切换静态替身、相机和道具开闭边界。')
 add(True,'registry.txt、navigation.txt、seen.json、audit.json、交接实测。'+('1 卡 5 对图、4 张细节，17 个登记来源节点。' if aft else '3 卡 15 对图、3 张细节，24 个登记来源节点。'),'无','本版本锁定。登记、源图、工程或布局变更后仅重验受影响引用及哈希。','Registry、SpatialCatalog、validate_assets、本状态视图链、LOD 检查表及交接参数。')
 add(False,'navigation.txt 末行、gallery_labels.txt、ui_retry.txt、measurement.txt 首行。两状态主卡均有同一 environment_v4/master.png。ProductionCards.tsx 的 SpaceReview 与下方 active 图片区可交叉定位。','五向和下载均有效，主卡的另一个可放大区域却在两种状态均列同一旧版“写实修订 04 · 待审”，无历史资料用途提示。'+('' if aft else '斜望和香炉的图库外区域也直接并列 palace_v3 取景旧图，版本关系未标。'),'对两个 Instance 交替进入 palace，核实各卡旧图已移至明确标注的历史区或改为状态对应版本。若路由未变，保留已核实的下载与开工程结果。','背景库、主卡、实例导航与下载端点，当前原图和工程。')
 jsonp=d/'acceptance_v2.json'
 jsonp.write_text(json.dumps(dict(instance=inst,space=id,items=items),ensure_ascii=False,indent=2)+'\n','utf8')
 score=sum(n for n,v in zip(wt,items) if v['status']=='通过')
 blockers=[names[i]+'，'+v['issue'] for i,v in enumerate(items) if v['status']=='未通过']
 lines=['---','status: complete','level: environment','role: validator',f'work_unit_id: {id}',f'worker_id: {w}','verdict: FAIL','blockers:']+['  - '+json.dumps(b,ensure_ascii=False) for b in blockers]+['---','',f'# 水月宫主供殿 · {title} · 独立首审','',f'2026-12-29 · 独立审查人 {w} · Codex 线程 {thread}。本报告每项均由本人实查，未作整体终审。','',f'**未通过。** 八项中 {8-len(blockers)} 项通过，权重 {score}%。仅用于展示进度，未签收、未发布。', '', f'分项记录 acceptance_v2.json · SHA256 `{sha(jsonp)}`。','',dep,'',f'实机基准 SHA256 `{q["baseline"]}`。先独立实玩、记录并锁定两个状态，后查送审材料。v2 清单逐项等于已查的旧清单去除影片项后内容，故沿用本次本人已取得的证据。未沿用他人结论。旧材料留存，不判影片、Shot 或复杂动作。','', '## 分项结果与复测范围','','同一行的审查人、材料版本与机位均继承上文。各项依赖的完整摘要在分项记录中。路径先查本目录，图组按下文目录定位。未修复项均未复测。','', '| 项目 | 判据 | 判定 | 实证 | 问题 | 复测 |','|---|---|---|---|---|---|']
 for i,v in enumerate(items):
  lines.append('| '+' | '.join([names[i]+' '+str(wt[i])+'%',rules[i],v['status'],v['evidence'],v['issue'],v['retest']])+' |')
 lines+=['','## 逐机位范围','', '每卡均实际查看五向原图及五向工程对照，另取本实例细节图、替身与工程测量。表中通过范围只覆盖已测内容。卡片共享的墙、匣、替身按同一工程实测归属，不重复计分。','', '| 机位 | 原著 | 结构尺度 | 家具道具 | 材质光影 | 电影美术 | 拍摄可用 | 资产完整 | 页面工程 |','|---|---|---|---|---|---|---|---|---|']
 for cam,c in j['cameras'].items():
  row=[v['status'] for v in items]
  lines.append('| ['+cam+(' → after_palace' if aft else '')+']('+c['url']+') | '+' | '.join(row)+' |')
 if not aft:lines+=['','斜望、炉卡的五向原图、弹窗、链接与共用实例工程均有效。gallery_labels.txt 另实测两卡图库以外的可见图片区。两处直接展示 background/xianling/palace_v3/ 下的 palacereverse/palacereverse.png 和 palaceincense/palaceincense.png，标题为“电影取景”，未分出旧版或注明版本关系。磁盘 SHA256 开头分别为 3340d8576626、cc6e0838318b，和登记正向 e4b8d4e56efb、0d2133ab1e7a 不同。复测时保留取景用途说明，明确区分历史参考和本版五向定装。']
 lines+=['','### 基准图和依赖索引','', '| 机位 | 方向 | 定装 PNG | 工程 JPG |','|---|---|---|---|']
 for cam,c in j['cameras'].items():
  for ang,r in c['views'].items():
   e=c['comparisons'][ang]
   one,two=[z['path'].split('/island_pal98/')[-1] for z in (r,e)]
   lines.append(f"| {cam} | {ang} | [{one}](../../{one}) · {r['sha256'][:12]} | [{two}](../../{two}) · {e['sha256'][:12]} |")
 lines+=['','细节与摆位图由本人逐张查看。','']
 for e in j['details'].values():
  path=e['path'].split('/island_pal98/')[-1]
  lines.append(f"- [{path}](../../{path}) · {e['sha256'][:12]}")
 lines+=['',('''## 原作与状态

第 23 章 before385，地图 21。首次路线 15 个不同落点、16 种画面，第二次改向共 31 个落点、31 种画面，其中有剧情切换。两次请求、顺序、返回帧、实机版本和笔记摘要在 journal.json。为避开切换，从同一存档另走 lateral、altar、edge，原输入和轨迹见各自 play.json。对两种状态分别锁定原作基准后才查看制作材料。

- route1/00000.png 至 00010.png 从 (118,44) 靠近侧门，再经 (123,40) 到 (119,40)。门侧有绿衣人倒伏，墙边一老一少靠坐，前有金褐弯物。原图不能证明物品名称及使用方法。route2/00001.png 附近转墓地属于剧情切换，不能据此把墓地认作门后相邻空间。
- lateral/00001.png 至 00011.png 横穿空厅到炉边。至少六处倒伏分布于门侧、空厅和炉旁，局部有红痕。00012.png 至 00019.png 在 u102 近另一侧门。altar/00005.png 至 00017.png 可见浅色侧像、深色主像、案上及台前两排红烛、双垫、毯、双耳炉均在。edge/00007.png 至 00010.png 到达远端厚墙。空景可以不含人物，梁墙没有大面积毁损。伤情和动线采用单独摆位层核对。
- **石座上棕匣已开**。altar/00015.png、00016.png 与 lateral/00012.png 可见竖立的箱盖。工程 standins_world.txt 的匣盖仍在 z1.117–1.187 m 水平闭合，定装 front、side 也闭合。造型用途并无实机依据，不能省略已可辨的开闭状态。registry.txt 已将低照度、残烛与踩踏痕列作美术推断，允许推断，但各方向须采用同一套状态。

## palace · 遇袭后主供殿五向对照

登记卡为 palace，当前实例调用 after_palace。正向、反向、侧向、广角原图在 ../../photos/hd02/after_palace，俯视在 ../../photos/hd01/after_palace。工程为 ../../north02/renders_shuiyue_after_1152/after_palace_ 加 front、reverse、side、wide、plan 后缀的 JPG。原图与对照完整路径和 SHA256 见 audit.json，投影和镜头参数在 measurement.txt。

- 正向和反向均见 6 支案烛。正向画面左 1、2 有火，反向左 1 至 3 有火，不能由左右反转对应。侧向和广角变为 8 支，左 2 支带火。俯视偏上 2 支带火。工程案上仍是 6 支，沿世界 Y 递增第 2、5 支保留火焰，分别在 14.536 和 16.264。须分清案烛和背龛细烛，不能把同一组火焰随画面方向重新排到左边。
- 正向 22.982 mm、广角 15.364 mm。保留供台层次与可读的侧门，反向 14.78 mm 眼点 (-9.685,15.4,2.746) 近裁切 0.737 m。正交俯视相机 z15、近裁切 12.682 m，z2.318 以上躯干切去，作剖面索引使用。俯视空景与 fallen_top.jpg 伤者参照须分开交接。
- 定装地面在香炉两侧及通道可见深色踩痕和湿反光，入口实渲 course_hall.jpg 与同向渲染主要为散叶和干燥浅地坪。按正、反、侧、广、俯顺序，原图全图 8 位灰度均值为 61.4 / 60.5 / 58.2 / 59.4 / 63.8，实渲 78.9 / 78.3 / 81.3 / 71.4 / 78.9。侧向绝对差 23.1，五向都偏亮。均值受视野影响，仅为线索，判据结合地面高光、残烛与侧光分布。''' if aft else '''## 原作与状态

第 22 章 before278，地图 21。首次输入序列返回 13 个不同落点、17 种画面，第二次改道取得 27 个落点、28 种画面。两次请求、顺序、返回帧、实机版本和笔记摘要在 journal.json。另有同一存档下的 opposite、south、entry 方向探索及 play.json。所有原著基准与受审文件隔离，先锁定两个状态的基准，再看制作材料。

- route1/00000.png 的长案上可逐支分出 6 根细红蜡，图中约 x79、95、111、127、143、159。route1/00004.png、00017.png 可见高冷灰台、深色坐像、浅色侧立像、台前另排细烛及靠墙闭合的棕匣。单排案烛与后排供灯分开计数。
- route2/00009.png 至 00018.png 绕开毯外双耳炉，走向 u119 的支路。opposite/00000.png 至 00002.png 直向炉走至 (102,53) 受阻。opposite/00016.png 至 00020.png 可见墙后花瓶和橙面卧具。
- entry/00004.png 至 00012.png 从 u109 沿 v61、65、69、73 穿过入口。入口毯与供区毯分离。entry/00018.png 至 00022.png 到达远端 u131 墙。跨厅走向与供区长轴相交。工程保留此关系，未把入口毯直铺至佛台。实走约 35 × 21 个坐标间隔只比较比例，不能换算为米。

常态原著项只认实机可辨的空间、地标和相对关系。三尊、六烛、案、毯、双垫、双耳炉、角匣层次在工程成立。精确毫米、天窗、墙体厚度与照度属制作推断，在 registry.txt 已标注。下列定装与工程问题独立按道具、光影和美术等项记录。

## 三个机位的五向对照

顺序均为 front、reverse、side、wide、plan。相机名后缀同此顺序。原图目录为 ../../photos，实渲为 ../../north02/renders_shuiyue_1152/。各原图与对照的完整路径和 SHA256 在 audit.json，投影和镜头参数在 measurement.txt。明度仅作线索，采用全图 8 位灰度均值，受构图与曝光共同影响，不设数值否决线。

### palace · 三尊造像

- 定装依次为 hd03、hd05、hd06、hd07、hd04 下的 palace。正向 22.982 mm、广角 15.364 mm。主轴层次清楚，侧向能见覆毯与空厅的转折。正向 6 烛，广角案面约 y490–495 能分出 9 处红蜡，中心约 x786、798、810、823、839、853、865、878、888，工程与实机均为 6。反面右侧深长柱廊与实渲及 shrine_open.jpg 中通道深度不一致。俯视可读供台居西，门位间距须用工程平面核准。
- 反向机位位于 (-9.685,15.4,2.746)，14.78 mm，近裁切 0.737 m。俯视正交机位 z15、近裁切 12.682 m，切面在 z2.318 穿过造像，俯视可作剖面索引，不能据此断言头顶缺面。高窗和梁的投影与反向尽墙的窗口布局不符。定装灰度 94.9 / 87.1 / 77.6 / 76.1 / 86.0，实渲 81.1 / 77.6 / 82.9 / 68.3 / 78.4。

### palacereverse · 供案斜望

- 五向均为 hd01/palacereverse。正向、广角、俯视案上见 5 烛，侧向为 6。俯视原图有完整毯外留白却缺炉。工程 palacereverse_plan.jpg 的炉心投影在归一化 (0.7501,0.4837)。双垫形态及主尊手势也与主卡不连续。
- 正向眼点 (-2.421,20.837,1.898)，23.12 mm。工程匣心横向投影 1.1682 超右边界，原图右缘却完整露出该石座。侧向、广角工程裁掉部分造像头部，定装未裁。反向支路内可见陈设也须对正。原图灰度 92.8 / 82.4 / 71.5 / 82.1 / 85.0，实渲 74.6 / 71.3 / 68.2 / 77.9 / 75.2。

### palaceincense · 香炉与跪垫

- 前四向 hd01/palaceincense，俯视 hd04/palaceincense。正反均同样有一只兽足居前，侧向数出 4 足，广角为 3。工程固定三足。俯视双耳轴与双垫连线相交近直角，工程两轴平行。原图垫距约 255 像素除以垫宽约 190 像素为 1.34，工程 2.26 / 0.781 约 2.89。炉腹边离毯约 205 像素，炉径约 245 像素，比例 0.84，工程仅 0.170 / 0.772 约 0.22。差距超过单纯照片裁边能解释的范围。
- 正向 36.572 mm，工程看见案上红蜡，定装构图下压至案脚。反向 36.856 mm，眼点 (-6.559,15.185,0.68)，工程两垫中心均在眼点后，原图却见双垫角。侧向工程两垫中心横坐标 -0.6513 和 0.0353，一只完全出画，另一只近裁边，定装两只可辨。原图灰度 94.2 / 102.0 / 81.9 / 82.5 / 92.3，实渲 86.8 / 84.9 / 70.5 / 83.3 / 100.8。'''),'','''## 工程与交接实测

- 主供殿为水月宫内殿地面层内的 shuiyue.palace，site 为 shuiyue，area 为 palace。登记局部位置 (0,-5.68,0.25)，外包尺寸 25.4 × 13.68 × 11.8 m，偏航 0。Blender 米制，单位比例 1，世界 +X 东、+Y 北、+Z 上。厅地坪 z0。按门中心向北 6.16 m 换算的厅参考点 (0,15.12,0)，仅用于此布景的平面对齐。不要用登记局部坐标直接替换工程世界坐标。
- measurement.txt 的“界”用 z1.52 m 水平射线。两墙内面 y9.0925–21.1475，净跨 12.055 m。沿 y15.4 自台灯芯 x−9.2949 至东墙 x11.3475 的净段约 20.6424 m。长短约 1.71，供台、墙厚和灯芯占位与登记外包尺寸分开记录。
- 南侧甬道门中心 (0,8.96)，净开 2.490 × 3.3565 m。北侧通丹房与清泉室中心分别为 (−4.48,21.28)、(5.60,21.28)，均为 2.390 × 3.2265 m。门中心衬层 z−0.0065，过梁底 z3.35、3.22。三处是固定洞口，本房间没有活动门扇、楼梯与跨层落点。相邻房间只核对接口。
- 空景采用最终求值网格，以不超过 0.04 m 间距按地坪向上 0.25–1.65 m 取九层样点，半径 0.218 m 估算人身。南入绕炉到西侧门 474 点，东西横穿 511 点，近供案绕炉 330 点，合计 1315 点无缺地面或侵入，地坪 z−0.0065 至 +0.0179 m，最小采样距离 0.2322 m。故意直穿炉体的 64 点负对照触发阻挡。转身位 (−2.72,15.49)、支门 (5.6,21.28)、北侧 (1.73,20) 六层每 5° 射线最小横空分别 1.1273、1.195、1.1305 m。结论限三条空景路径和这些转身点。
- 供台 2.177 × 6.460 × 1.284 m，长案板 4.492 × 0.758 m，上缘 z0.963。案烛中心 x−8.4084，y 为 13.960、14.536、15.112、15.688、16.264、16.840。主毯 6.173 × 2.808 m。两垫 0.698 × 0.781 m，中心 y14.27 和 16.53，顶 z0.141。炉腹中心 (−4.20,15.1984)，直径 0.772 m，毯边净距 0.170 m，双耳沿 Y。石座木匣中心 (−9.0776,20.781,1.026)，匣身 0.344 × 0.507 × 0.188 m，扣在向东一面。
- reach.txt 用 objects.tsv 世界包围盒测静态取物。长案第三支烛、炉东沿的候选站位至目标水平距分别 0.5784、0.4140 m，中心与最近实体分别 0.2619、0.4140 m，有站立余量。直接从匣南侧沿中心线靠近会碰墙脚，应从东面朝西靠近。下面单列匣扣试验。这里未做抓握、连续表演或动态追踪。

## 材质和美术的判据

供台、案、毯、垫、炉和空厅构成可读的远中近层次，空厅留白本身符合原作。standins_world.txt 记录石、旧铜与炉铜有三路贴图和多级凹凸，绒毯有两组噪声和凹凸，红蜡仅基础着色。贴图存在不保证相机画面一致。墙面在定装呈细块暖石与密集石纹，工程以大块青灰拼板和扶壁为主。地面纹理重复尺度、侧窗明暗及反射区不相合。照片暗纹毯与工程鲜红素面双金线差异明显。

斜向和近处能辨定装的冠饰、手姿、衣褶及香炉兽面与爪足。工程主像头面过度简化，手势和冠形改变，衣袖可读出独立拼块，胁侍面部缺少起伏，炉身以竖向卷纹代替方折与兽面起伏，足部近似光滑短柱。近处物件辨识和造型连续性不足。偏好哪种铜色、雕纹繁简及是否加强烟雾只是建议，不增设审美门槛。''']
 lines+=['','''## 静态承重、可达与碰撞

corner.txt 采用最终求值的 50 个附近墙件。石座及沿分别与墙交叠 593、276 对面，单独的匣身、匣盖各与西侧北壁相交 16 对面。三个 y 断面实测箱体高度处墙面 x−9.1075，箱体与盖最靠西 x−9.2496、−9.2511，分别进入墙内 142.1 和 143.6 mm。即使石座允许嵌墙，独立匣子仍被切掉后部。站在 (−8.455,20.78) 朝西可触及匣扣附近，足下 z0、人体中心线最低抽样距离 0.25 m、扣距 0.4321 m。

按匣扣朝东推断后缘轴线 x−9.2511、z1.117，沿 Y 轴每 15° 向上试算。0–60° 各有 16 对面相交，75° 和 90° 虽然表面相交数归零，整盖最大 X 已退至 −9.1641、−9.2511，均在墙后。此为试算，未假定工程已有铰链动画。应先将石座与匣整体向东移离墙体和凸脚，重新核验匣身、转轴、开启终点和石座边缘。只把盖掀起来仍会埋墙。

contacts.txt 在显式载入替身集合后，以最终求值顶点对垫面求最近距离，并对网格求交。四名站姿身高 1.68、1.75、1.61、1.68 m，鞋底 z0。两名跪姿最低均为足部 z0.158，垫顶 z0.141，足底悬 17 mm，双膝最近距离分别 0.05916、0.06252 m，小腿离垫至少 0.06485、0.06866 m。替身与垫完全无接触，不能证明跪姿可承重。调整髋、膝、小腿和踝，保持脚不穿垫，勿整体向下平移 6 cm。未载入时的 standins.txt 不用作接触证据。''']
 if aft:
  lines+=['','''practice_shuiyue_after_1152/after_palace_side.jpg 是共用拜礼摆位，仅用于核对双垫。伤者另看 restage_shuiyue_after_1152/fallen_top.jpg、fallen_north.jpg。六处伏卧及北墙两处占位保留了剧情空间，但存在以下问题。

1. 1 号伏卧范围 x−5.2977 至 −3.8276、y14.2444 至 15.1670，最终网格与炉相交 493 对面。standins_world.txt 可定位到松青替身 1 及其 .001 躯干部位与敞口炉身、兽足.001。其他五处与炉的相交数为零，只证明对炉的避让。六处最低 z0.004，未据此签收贴地承重。
2. 仅试算将 1 号整体向 −Y 移 0.15 m 仍交 390 对面。移 0.25 m 无交，顶点采样最小距约 0.0225 m。移 0.35 m 无交，约 0.092 m。可从后者起调，再测地面、毯缘、其他替身与炉的距离。未写回工程，试算不计修复。
3. 北墙两名坐姿标记躯干底 z0.161，踝最低 z0.0173，背缘 y20.66 离墙面 y21.1475 尚有约 0.4875 m。只可作占地参照。缺可靠髋部或背部支撑，需补静态承重与前方断杖净空证据，不要求制作搀扶动作。''']
 else:
  lines+=['','双垫见 ../../north02/practice_shuiyue_1152/palace_side.jpg。常态空厅不另要求倚墙坐、伏卧或床榻接触。反打和近景受原机位视野约束，具体出画点在三卡对照中记录。']
 lines+=['','## 资产、页面与工程','',f'本实例工程 ../../north02/{inst}.blend 在 Blender 5.2.3 LTS 后台只读打开，禁自动脚本，两个线程。对象 {22486 if aft else 22378} 个，链接库 0，未发现未打包的外部 FILE 贴图。原件大小 {205893299 if aft else 206075303} 字节，下载件 SHA256 与工程一致。LOD0–3 各文件哈希相符，实际开工程范围为 LOD0。', '',
 '通过 Registry.model_validate_json、SpatialCatalog.model_validate_json 及 validate_assets 核对正式登记和空间引用。正式 schema 和模型生成的结构相符，顶层声明字段 $schema 单列。登记图片递归核对来源、版本和磁盘摘要。详情见 registry.txt、../palace01/verify.py。完整性通过只覆盖登记、可用图组、交接与来源，不替代造型质量。', '',
 f'[背景库](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background) → [主供殿本状态](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=shuiyue.palace&instance={inst}) → [实例工程](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=shuiyue&instance={inst}&camera=palace)。只在 Instance 层下载。navigation.txt 记录背景库、左导航、状态及机位。冷启动超时后延长加载等待，ui_retry.txt 记录逐幅点击、解码、弹窗和 SHA 查询参数，{5 if aft else 15} 张原图均匹配。原图宽 1670–1672、高 941，缩略显示约 283 像素，弹窗约 1179 像素。初次超时不作缺陷。', '',
 '五向图库外，palace 机位在两个状态都引用 background/yuhang/bg66_水月宫前殿/_internal/environment_v4/master.png，标题“主供殿 · 写实修订 04 · 待审”。现场读该文件 SHA256 为 1e962f1f1521995bdbad596484ce2b90a6d0e10a215407fb8d6e90af7421f3f7，与两个状态所登记的正向摘要均不同。它与状态五向图库分属不同区域，但页面未将该图标为历史参考。核实位置见 navigation.txt 末行和 projects/ai_video_management/apps/ui/src/components/ProductionCards.tsx 的 SpaceReview 及 active 图片区。旧图不算五向原图。问题在版本并列且用途不清，不能把页面等待本轮签名、待审字样本身当缺陷。', '',
 '## 范围与后续','',f'本表只计一个空间与一个 Instance。原著研究 1/1，建模 1/1，图组 {5 if aft else 15}/{5 if aft else 15}，工程对照 {5 if aft else 15}/{5 if aft else 15}，全景与俯视各 {1 if aft else 3}/{1 if aft else 3}，替身实测 1/1、通过 0/1，schema 1/1，首轮独立复审覆盖 1/1、通过 0/1，独立整体终审 0/1，正式发布 0/1。本状态未验收完成。未改资产，本次已修复 0 项。', '',
 '同版本通过项保留。修复时标出共享材质、灯光、供区、墙角、邻门及另一状态的实际影响，按上表复测。已确认的几何与版本问题和缺证项目分开关闭。八项齐全通过后另作独立整体终审。无楼梯、跨层机关，未测试动态表演或拍摄任务，均不计缺件。', '',
 '系统发布核查单列。此次未尝试发布。实读 tools/environment_review.py 第 1857–1864 行将最后两轮传为 last，第 488–496 行要求这两轮均 PASS 并纳入已列出的 study.footage，第 1874 行另行校验所列影片。若直接沿用该入口，旧整轮和有影片时的绑定要求与 v2 分项复核冲突，需由共享工具维护方处理。未改校验器或伪造发布结果。', '',
 '## 复查入口','', '以下命令从仓库根打开送审原件。','', '```powershell',f'& "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" --disable-autoexec "{j["project"]["path"]}"','```','',
 '本人实测脚本在 ../palace01/ 下。gallery_probe.py 补核图库外图片的可见性、关联路径与文字。probe.py 为工程、相机、通道和门洞，world_probe.py 为隐藏组的世界变换，contacts_probe.py 为接触和穿插，corner_probe.py 为匣、墙与开盖试算，pack_v2.py 为输入摘要与取物距离。ui_retry.py、navigation_probe.py 为本机页面记录。当前目录各自保存实测输出、卡片摘要和真实回执。','']
 evidence=d/'evidence.txt'
 original=evidence.read_text('utf8').split('\n附录补证\n')[0]
 supplements=[d/'corner.txt',d/'acceptance_v2.json',d.parent/'palace01'/'corner_probe.py']
 assert len((d/'gallery_labels.txt').read_text('utf8').splitlines())==len(j['cameras'])
 supplements.extend([d/'gallery_labels.txt',d.parent/'palace01'/'gallery_probe.py'])
 extra='\n附录补证\n'+'\n'.join(sha(f)+' '+f.as_posix() for f in supplements)+'\n'+(d/'corner.txt').read_text('utf8')
 if (d/'gallery_labels.txt').exists():extra+='\n'+(d/'gallery_labels.txt').read_text('utf8')
 evidence.write_text(original+extra,'utf8')
 (d/'report.md').write_text('\n'.join(lines),'utf8')
 print(w,score,sha(jsonp),len(lines),len((d/'report.md').read_text('utf8')))
for inst,w in [('shuiyue','palace01'),('shuiyue_after','afterpalace01')]:render(inst,w)
