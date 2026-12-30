"""从本版工程、五向原件和实测回执制作空间使用说明。仅在签章前运行。"""
from dossier import *
import re
REFS={
 'hill':[
  'S7 地图 004 有镇侧和庙侧两个边界。穿行两条路各自能到另一端，途中可见高草、层石、树、分岔及木牌。龙涎草的地图物件格为 (93,−22)，止血草为 (64,48)。图上采集点和停步格分开。以上为实机可复走事实，置信度高。',
  '坐标原点取格 (96,32)，横跨两图时用作本组零点。格点步长 0.78 米，纵轴符号翻转。游戏未给出米制坡度，按地形轮廓以连续缓坡转换，西北交界高于镇侧约 13.64 米。走格和出口为实测，高差和具体树冠形态为中等置信度推断。',
  '夜行以湿褐土、林地枯叶、片岩节理和青冈枝叶为主。西侧冷月映谷雾，侧向可见低角度月盘。坡背雾、近叶露珠、镇侧少量散光及远山是电影美术设计。药草使用画面可辨色相和生长点，无植物鉴定含义。',
  '余杭镇侧从 S5 上山进入 S7 (175,63)，反向从 S7 (176,62…66) 朝右下回 S5 (93,79)。地图外沿局部接口为 (62.79,−24.96,0.04011)。镇外接景只放远处灯和林木，接镇时关闭集合 06。镇区实际标高与建筑需由相邻区域核准，未修改镇区。',
  '西北路牌旁从 S7 (18,1…7) 朝左上，或从 (14,0)、(16,0) 朝左下，转入 S8 (103,14)。按同一坡口汇合，山路不另接虚构河港、桥或院门。开端与末端均为裸土和碎石，未见必须登阶的楼层或水面。'],
 'temple':[
  'S8 地图 005 从东口接十里坡。西侧石井、敞门低台、残瓦、墙破口、松、下层盘道及末端枯树和矮几为实机可辨对象，置信度高。白瓶和地上浅盘保留在下盘道。台上没有新增围墙、长阶、石狮或独立厢房。',
  'S8 (104,11…14) 朝右下回 S7 (18,5)。东接景点局部 (24,−0.85,−0.08984)，入坪向西。自 S8 (76…77,11) 朝右上进 S12 (46,17)，门内向北。S8 屋后可通行，西南侧经斜坡到盘道，不存在第二层殿宇或第二座桥。',
  '局部原点在正门门槛中点的基准地坪。外墙轮廓约 11.38 × 11.54 米，主脊顶锚点 5.855 米。井设真实孔洞、错缝井石和水面，未模拟汲水。实机给出木构轮廓和短台基，柱距、井深、屋背坡度、连续落差为中等置信度空间推断。',
  '清早从东南向木墙投暖光，湿草反青，灰褐瓦上薄苔、山石风化、山口雾层属于美术设计。门和井的可见性会随位置及树冠遮挡改变。反向看向崖边松林。院坪和正殿共享同一口门、门柱、梁架和半实半透直棂窗。',
  '盘道顺坡而下。 m07 的八株后补树曾跨入下层净空。修枝单保留树名、实际侵入量和前后文件摘要。m08 没有改主地形、正殿或井。'],
 'shrine_hall':[
  'S12 地图 019 只有一间正殿。自 (45…47,18) 朝左下回 S8 (76,12)。南门为唯一出入口，东、西墙破口不作为门窗通道。室内没有二层、楼梯或可推拉机关。原作中的位置、器物数量和出现关系置信度高。',
  '北面小龛靠后，红陶小像和旧木牌在黄幔上方。龛前一座窄供案、一只粗陶碗和一个褪红跪垫，东北侧一口陶缸。中南部有一只三足炉，西侧散落一块倒匾、两盏残灯、向中间伸出的破栅，墙脚有干稻草，西北角有积蛛网。',
  '地面赭砖延续实机的朱红倾向，保留褐木立板、断撑、缝隙漏光和局部旧灰。按真实材质降低砖面饱和度，铜锈、磨斑、晨光透瓦方向均为美术设计。暗处保持可辨。原作不展示的屋顶内侧、抬梁结构和门背按外壳推定，置信度中等。',
  '实例局部原点与外坪相同。可见内壁约宽 10.7 米、进深 11.24 米。空间目录中房间以 (0,5.77,2.789) 为自身包围体中心，门、窗和通道坐标已按相对原点换算，不要对 Blender 物件再平移一次。俯视相机使用近裁切面查看室内，真实屋顶仍在原位。',
  '实机格到连续地坪采用分段插值，门口半格收束为同一开口，建筑本体未在内外地图间复制。供桌、匾框、破栅和炉体的周边空隙请看净距与原地转身实测。']}
def xyz(v):return '('+', '.join(f'{x:.4f}'for x in v)+')'
def short(f,origin):return Path(os.path.relpath(f,origin)).as_posix()
def make(k):
    key=SITES[k];root=stage(k);parent=root/'说明';file=parent/(k+'.md')
    parent.mkdir(parents=True,exist_ok=True)
    name=master(k);signature=sha(name)
    grid=load_grid(k);sp=space_data()[k];sheet=load(layout(k))[k]
    hard=load(root/(key+'_walk.json'));light=load(root/(key+'_lenses.json'))
    viz=load(root/'clearance'/(k+'.json'));w=hard[k];t=load(ROOT/'joined.json')
    assert t['instances'][key]==hard['project']==viz['project']==light['project']==signature
    day=load(root/(key+'_cues.json'))['alternate']
    def ref(title,f):
        assert f.is_file(),f
        if REV=='m11':return title+'（`'+short(f,parent)+'`）'
        return f'[{title}]({short(f,parent)})'
    instance='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space='+key+'&instance='+key
    page='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=hillroad&id='+k+'&instance='+key
    a=[f'# {TITLES[k]}｜环境使用说明','',f'空间 {NODES[k]}　实例 {key}　基准状态　工程 {version(k)}　交接 {REV}　[环境主页]({page})　[实例及下载]({instance})　{ref("布局",layout(k))}。',
      '',f'工程 SHA-256　{signature}','','## 方位和依据','']
    a+=['- '+q for q in REFS[k]]
    if REV in ('m10','m11'):
        if k=='hill':
            a+=['',f'两种药草均保留原物件格。枝、萼、叶和花穗已逐簇核对，查看{ref("三角面连接与扎地复测",HERE/"m09/plants.json")}和{ref("开档检测",root/"hill_lenses.json")}。实机采集后的消失由使用方按具体时点隐藏相应植物组，不改变道路地形。']
            if REV=='m11':
                meta=load(root/'surface.json')
                assert meta['project']==signature
                a+=['',f'夜景用 {meta["look"]} 和机位属性「曝光」。保留原有月光角度，浅洼有小块反光。雨后湿土的颜色、粗糙度、碎石和树叶各自受光。四组药草叶材独立于远林，花瓣按每片的中线和走向做纵纹，沿叶缘透光。叶片属性、三角面接触与每台相机的曝光详见{ref("表面检查",root/"surface.json")}。']
        else:
            verify=load(root/'stone_landings.json')
            assert verify['version']==signature and verify['supported']==88 and not verify['missing'] and not verify['exteriorMismatch']
            a+=['',f'门线以外的石台环绕木殿，东西约 14.85 米，南北约 15.08 米。实机见南、东两排台石及东北、西南边缘。西面和屋后被遮挡处由可见边界推断，置信度中等。{ref("另走四边的 24 个停步点",HERE/"evidence/resume730/stone/walk.json")}保留逐点帧号。{ref("石台落点",root/"stone_landings.json")}覆盖台面 88 格和再退一步的 56 个外沿格。相邻高差 {verify["minimum"]*100:.1f} 至 {verify["maximum"]*100:.1f} 厘米。{ref("铺石纹理坐标",HERE/"m10/slabs_uv.json")}按实际石材尺寸展开。', '',
                '门柱和格窗各是一个实体。定位时按使用侧分别读取「定位·庙外·…」与「定位·殿内·…」属性。原有的无侧别属性保留殿内位置。穿门时在同一实例内连续移动，勿另加载一座庙。']
            if REV=='m11':
                assert load(root/'west.json')['project']==signature
                a+=['',f'按{ref("实机西侧中窗",HERE/"evidence/resume730/stone/022.png")}，窗棂下沿和裙板底缘各有一处不齐暗缺。原画未明确能否看透，按保留深色内层复原。前、后两面共用同一处{ref("实际破损与石材复开记录",root/"west.json")}。', '',
                    '正面向北时井在左后方，位于西墙外约八米。门前是横向土路，西端转向井，坡道贴着西南崖沿下行。俯视图的太阳在画面右下方，前坡亮，后坡暗，井影向左上。门光落在殿内西半侧，从龛前反看门时转为画面右侧。']
                if k=='shrine_hall':
                    patch=load(root/'fixture.json')
                    assert patch['project']==signature
                    a+=['', '倒匾四字按「有求必應」复原，原字无法逐笔确认。龛内左、右小牌按磨损花纹复原，不添加臆测的人名。烛座在后龛上层，下方案面只有一只碗。炉身有短铸钉，双耳连续上挑。',
                      '',f'西墙脚从门向里依次是立灯、倒匾、横倒残灯、矮方木件和折栏。矮方木件的位置与短脚见{ref("西墙实机停步图",HERE/"evidence/resume743/west_wood/006.png")}。用途不明，外形参照矮凳，板面、榫销和四足尺寸属复原设计。四脚按地砖实际起伏定位。工程近看见{ref("西墙侧看",root/"close/west_wall.png")}和{ref("矮足落点",root/"close/west_foot.png")}。']
    a+=['','### 实机复走','',f'PAL98 柔情版　场景 {grid["map"]}　地图 {grid["resource"]:03d}。两次独立进场分别保存了{ref("第一条路线",HERE/"game"/("loop_"+k+"1")/"walk.json")}和{ref("第二条路线",HERE/"game"/("loop_"+k+"2")/"walk.json")}。停步坐标、按键、帧号和摘要随路线记录。',
        '',f'下列画面按实机次序从多次进场抽取。全网格访问、边界和出口见{ref("走格记录",HERE/"game/sweep"/k/"grid.json")}。', '',
        '| 地标 | 停步格 | 游戏帧 |','|---|---|---|']
    for run,j,tag in SAMPLING[k]:
        folder=HERE/'game'/('loop_'+k+str(run));z=load(folder/'walk.json')[j]
        assert z['map']==grid['map'] and sha(folder/z['frame'])==z['sha256']
        a.append(f'| {tag} | {z["u"]:g}, {z["v"]:g} | {ref("原画面 "+str(run)+"-"+str(j),folder/z["frame"])} |')
    a+=['','## 连接与标高','',
        '工程单位为米。+X 对应游戏右下，+Y 对应游戏右上，+Z 向上。同组坐标朝向一致。实机步幅是建模选择，游戏没有给出现实单位。',
        '',f'可走格中心包络从 {xyz(sp["min"])} 到 {xyz(sp["max"])}。此范围给出极值。实际边界按可走格并结合地表和实体确定，不能将整个矩形视作通路。',
        '',f'两场叠合以十里坡为零，将庙工程整体平移 {xyz(t["offset"])}，朝向不变，缩放 1。主入口落在 {xyz(t["hill"])}。两边均关 02 接景组，保留同一套远山、天空和日照。{ref("联看脚本",HERE/"linkview.py")}只在内存中对齐接缝，{ref("跨界采样",ROOT/"joined.json")}记录 {t["sharedVertices"]} 个共点、{len(t["crossings"])} 处过缝及对齐前后的残差。无需另存第三份工程。']
    if key=='temple':
        u=load(root/'threshold.json')
        assert u['project']==signature
        a+=['',f'常开门实测净宽 {u["door"]["width"]:.3f} 米、净高 {u["door"]["height"]:.3f} 米。檐下六扇固定格窗只提供视线和采光，无活动门扇及开闭行程。门框、格窗、横档和光孔见{ref("逐孔实测",root/"threshold.json")}。地坪到青石台约 0.18 米，门槛顶高 0.004 米。']
    a+=['','## 摄影与时段','',f'第 1 帧为{"三更" if k=="hill" else "破晓"}，第 {day} 帧为{"清晨" if k=="hill" else "三更"}。状态只改天光、灯及材质，地物原点和建筑保持不变。未发现本地点建筑另有毁损、火灾等状态，原作已破损的庙墙和栅栏是基准状态。','',
       '透视使用 36 毫米横向传感器。表中视点和落点采用实例局部坐标。正交图只读布局，空间定位和物件尺寸以测量文件为准。独立定装照片保留摄影纹理，对照图为从同一工程回读的 Cycles 空景，两者不承诺逐像素对应。','',
       '| 视图 | 相机 | 视点 → 落点 | 镜头或画宽 | 曝光 EV | 对照 |','|---|---|---|---|---:|---|']
    for j,q in ANG.items():
        v=sheet['views'][j];n=v['camera'];cam=light['scouts'][n]
        f=f"{v['span']:.2f} 米" if v['span'] else f"{v['lens']:.2f} 毫米"
        a.append(f'| {ref(q,home_file(k,j))} | {n} | {xyz(v["eye"])} → {xyz(v["target"])} | {f} | {cam.get("exposure","读相机属性")} | {ref("工程空景",figures(k)[q])} |')
    a+=['', ' · '.join(ref(n,v)for n,v in details(k).items()),'',
        f'同角度、两时段 sRGB 文件解码统计和暗亮部占比见{ref("光色比对",root/"color"/(k+".json"))}。暗部和亮部是图像码值统计，不代替现场照度。','',
        '## 站位、转身与物件余量','',
        f'{ref("实际碰撞记录",root/(key+"_walk.json"))}覆盖 {w["standing"]} 个可走格、{w["neighbours"]} 条相邻连接和 {w["blocked"]} 个边界阻挡。人体包络高 1.78 米，肩宽 0.46 米，步间隔不大于 0.165 米。在该包络下，刚体最近余量 {w["extrema"]["minimum"][0]*1000:.1f} 毫米，测到 {w["extrema"]["minimum"][1][2]}。脚底地表探针 {w["checks"]["foot"]} 次，边段插值 {w["checks"]["edge"]} 次。还原游戏阻挡采用实际地形和物件，不为触发区增加不可见墙。',
        '',f'{ref("等身双标尺",root/"clearance"/(k+".png"))}与{ref("量测原件",root/"clearance"/(k+".json"))}给出蓝、赭两个静态标尺，水平间距 {viz["spacing"]:.3f} 米。量测模型使用分段包络和每点 24 个转身落脚方向。低物件按可触达表面和要求的肩高检查，不涉及连续抓握或表演。','',
        '| 点位 | 实机格 | 脚底坐标 | 最近余量 mm | 原地转身包络 |','|---|---|---|---:|---|']
    for n,v in viz['stations'].items():
        a.append(f'| {n} | {v["at"][0]}, {v["at"][1]} | {xyz(v["xyz"])} | {v["clearance"][0]*1000:.1f} | {"净空满足" if v["turn"]else "有干涉"} |')
    a+=['','| 可接近物 | 实机格 | 肩高 m | 到表面 m | 状态 |','|---|---|---:|---:|---|']
    for n,v in viz['access'].items():
        if not v['measures']:a.append(f'| {n} | — | — | — | 无接近记录 |');continue
        q=v['measures'][0]
        a.append(f'| {n} | {q["uv"][0]}, {q["uv"][1]} | {q["chestHeight"]:.3f} | {q["span"]:.3f} | {"静态可达"if q["ability"]else "需另核"} |')
    a+=['','### 固定物坐标','','| 名称 | 工程对象 | 参考位置 m |','|---|---|---|']
    for n,(keyid,*v)in sheet['anchors'].items():a.append(f'| {n} | {keyid} | {xyz(v)} |')
    a+=['','### 依赖与交接','',
      f'相邻环境、穿门和同光联看采用本组 {REV} 的配对。场景底稿使用完整工程，布局与测量图用于定位。写实五向图用于美术参考。球面图、静态标尺和工程空景只用于勘景校核。景别、演员及逐镜背景由下游另行适配。','',
      f'Blender 5.2.3 LTS。母工程打包 {len(load(root/(key+"_included.json")))} 个文件贴图。另有{ref("打包清单",root/(key+"_included.json"))}、{ref("回读及依赖",root/(key+"_verified.json"))}和{ref("三个简化级的复测",levels_for(k))}。简化级用于预览，正式布景采用完整实例。未经实测的多人物动态、连续攀爬、武打和特效由下游在本版坐标中评估。',
      '', '部分纹理和植物来自 Poly Haven 的 CC0 素材，按米制展开并在工程内调色。Powered by Poly Haven · [许可](https://polyhaven.com/license)。','']
    text='\n'.join(a)
    if file.exists():assert file.read_text('utf8')==text,'交接已冻结，换版前先做影响分析'
    else:file.write_text(text,encoding='utf8',newline='\n')
    print(file,sha(file))
if __name__=='__main__':
    for k in sys.argv[1:]:
        locked(k);camera_light(k);make(k)
