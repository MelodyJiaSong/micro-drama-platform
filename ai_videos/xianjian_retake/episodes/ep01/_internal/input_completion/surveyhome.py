from base import *
S=art/'_internal/stages';P=S/'edition04';F=S/'field685/routes'
g=d/'0_research/game_capture/_internal'
rows=read(S/'survey_raw.json');proof=read(S/'baseproof.json')
notes=dict(altar='洞壁和祭坛补岩角与两侧火盆。核对祭坛高度、通道进深和灯盘数量。',baihe='补岸边草木、浅水莲丛和房基。河道弯折、木桥跨度和钓位还需对照。',black='空屋外加散落残木、荒草与断续街面。核对空屋开口和长街坡度。',canal='驳岸分层，补系缆桩、舱篷与桨。船只尺度、泊位和水线待量。',cavern='洞内补岩笋、门券和木构。岔路转向与洞口人家应分段核查。',cemetery='墓道加远山、林层和地表。墓碑分布、荒草疏密和岔口待复核。',crossing='两市交界加木篱和瓦脊。街道方向、摊位距离待复核。',ding='田埂外补篱笆与盛物陶器。堂屋布局与田地衔接待核。',dream='开局梦境只拍到暗底飞行与字卡。山林、云海和洞道均属改编推想，不能由此确认地貌。',dry='加晾晒架、垂挂作物和围篱。晒物种类与房屋方位待核。',fruit='改为浅筐分装，区分果实的大小和颜色。摊位朝向待核。',garden='增园路、石栏和山林层次。核对院墙和回廊相接位置。',general='新增加砌石、门环、岩笋和火盆。墓阶层差、上下层连通与血池轮廓仍需实测。',han='补岸边草木、房基和茶具。病榻旁的屏隔与室外衔接待核。',hill='补远坡、竹林与山路边缘。核对坡顶庙宇与转折处遮挡。',island='沿用水畔树桩工程，补莲花、叶脉和草木。雷雨和风起仍缺单独天气状态。',jade='补石阶、栏杆、檐角和山势。殿门与桥头实际距离待校准。',lane='补竹篱、陶器和草木层次。推定尺度，待核巷宽和入户方向。',lin='加厅堂挂饰、灯笼和侧厢陈设。园内通道及门墙关系待校准。',lotus='补桥栏、莲叶、花瓣和双像莲座。石像面容仍简化，桥头与宫门的连续距离待核。',maze='加渡叶叶脉、石桩分层和莲花。阵眼数量、可通行路线和机关开合未逐一确认。',mercy='莲座加瓣层和背光纹饰。观音造像仍为简化造型，姿态和衣褶未验收。',mount='补雪山、石栏、梁托与檐角。大殿内外连接和台阶高度待复核。',opera='戏台加台阶、分幅幕布与檐灯。台口尺寸、布景和观众空间待核。',pharmacy='补陶罐、账册、木墙和药柜细节。药屉排列和柜内器具仍待核。',port='按行当区分摊位内容，补船桨、舱篷、桩绳和驳岸。街区拓扑与每个摊位的确切顺序待核。',rice_store='补米仓、柜面账册与粮罐。核对排队起止位置和柜台朝向。',salt='柜面和容器作分层处理。盐铺器具、出入口仍待核。',shore='补堤岸、泊船、缆绳与房间茶器。屋门与渡头间距待复核。',shuiyue='保留青石门和红毯，增石作腰线、供殿背光、瓶口饰圈、池边石和织纹。金饰为美术扩展，殿内尺度、造像及灯位尚未独立验收。',smith='增刀架、砧座旁炉火与器具。武器种类和炉位待核。',suinn='加酒坛、账本与檐灯。楼层连接和客房数量待核。',sustreet='补河埠船具和市集。擂台装饰、旗色及观众区仍待核对。',suzhou='补沿街檐脊、围篱和植被。郊外地势、街口位置待核。',temple='补祭器、挂饰与灯盏。神像轮廓与庙内格局需进一步核对。',tomb='补远山与林地层次。墓丘、碑体与竹径遮挡需复核。',tower='加雪山、塔刹、锁链锚墩和层层窗格。塔高、层数、锁链数量和山形均为美术推定。',well='加辘轳、绳圈、木桶和井架。井的朝向及院落尺度待核。',wildinn='增山势与屋檐，核对山路入口、林地遮挡和客栈前空场。',yangzhou='补成组瓦面与屋脊收边。连屋距离、可跳落位置和高差待核。',yuhang='加柜台账册、房中包铜木箱、卷册、盆栽和门灯。楼上楼下的门向与客房归属仍需逐间复核。')
def entry(p,label):return dict(path=p.as_posix(),sha256=sha(p),label=label)
for k,row in proof.items():
 tag,name=k.split('/');base=reg['buildings'][tag]['site']
 files=rows[k]
 if name in ('lower','middle','west','loft'):
  files=[entry(g/f'G004/r01/{f}.png','原采集 G004 · '+f) for f in dict(lower=['cellar','tray'],middle=['left','guests'],west=['guests','left'],loft=['corridor','stair'])[name]]
 if name=='drealm':files=[entry(g/f'G001/r01/dream{i}.png','原采集 · 梦境 '+str(i)) for i in (1,2)]
 if tag=='shuiyue' and name in ('palace','palacereverse','palaceincense','vow','pill','pillclose','poolside','clearwell','hallway'):
  pair=dict(palace=[35,26],palacereverse=[38,44],palaceincense=[23,65],vow=[83,98],pill=[89,92],pillclose=[92,89],poolside=[113,116],clearwell=[110,113],hallway=[150,4])[name]
  files=[entry(F/'altar'/str(i)/f'{j}.png',f'复走 {i+1} · 内殿路线 {j}') for i,j in enumerate(pair)]
 if name=='bed':files[1]=entry(g/'G001/r01/bed.png','原采集 · 卧房')
 row.update(note='本版设计 · '+notes[base],files=files+[entry(Path(row.pop('previous')),'上一版广角')])
 assert len(row['files'])==3 and len(set(x['label'] for x in row['files']))==3
assert all(reg['buildings'][k.split('/')[0]]['blender']['sha256']==v['hash'] for k,v in proof.items())
save(d/'_internal/environment_surveys.json',proof)
print(collections.Counter(sum(x['label'].startswith('复走') for x in v['files']) for v in proof.values()))

