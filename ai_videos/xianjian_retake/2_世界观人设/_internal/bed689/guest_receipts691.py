"""复用同栋工程的跨门检测，每个房间另起独立实机路线和五向定装。"""
from pathlib import Path

extras={
 'sickbed':{'门外向内看':'threshold','床畔反向':'bedside','门槛等身排演':'blockdoor','绕椅等身排演':'blockturn','床边等身排演':'blockreach','床头长枕':'headboard','门外大堂':'exit','卧姿近景':'rest','卧姿全景':'couch','头颈贴枕侧面':'profile','揭被看双臂':'uncover'},
 'hall':{'柴房出门':'from_store','梯前两门':'from_stair','账台细节':'counter','东侧茶桌':'east','回看梯口':'return','梯口俯看全堂':'diagonal','柜后视角':'service','绕行 · 接近柜面':'register_approach','绕行 · 箱柜之间':'register_gap','绕行 · 柜后通道':'register_behind','绕行 · 转身':'register_pivot','探账 · 客人方向':'register_ledger','探账 · 掌柜方向':'register_reverse'},
 'loft':{'西侧梯口':'landing','东向卧房':'toward_bed','西廊':'west','回廊转角':'cross','端盘入西间':'blockwest','端盘入中间':'blockmiddle','端盘入东卧房':'blockbed','端盘转向':'blockturn','转角到梯口':'blocklanding','梯脚起步':'blocklower','上楼中段':'blockstair','下楼中段':'blockdescend','上层落脚':'blockupper'},
 'west':{'西墙立轴':'scrolls','门廊望入':'entrance','西间茶桌':'desk','床头双窗':'bedscreen','深色盆中棕竹':'palm','两组窗间立柜':'lattices','西北角全景':'corner','向北对桌与窗':'tablecut','两柜与盆栽':'cabinet','门里望梯侧':'back_sill'},
 'middle':{'西墙立轴':'scrolls','门廊望入':'entrance','中间茶桌':'desk','入门跨槛':'posethreshold','椅背侧行':'posechair','桌角回身':'poseturn','走近床前':'posebedside','出门回拍':'poseout','门外转身':'posejunction'},
 'kitchen':{'砖廊入内':'walk','灶台与柴':'fire','菜案和碗架':'shelves','大堂端盘入廊':'corridor','廊内回望大堂':'return','转向后厨':'bend','持盘过门':'sill','桌旁转身':'turn','空手探至锅前':'reach'},
 'inn':{'门额与雨檐':'lintel','洗衣处':'wash','屋瓦搭接':'roof','门口向外':'cut','巷口向里':'lane','街道回看':'street','巷尾转折':'bend'},
}
crossViews={"hall_floor":"一楼整层剖面","loft_floor":"二楼整层剖面","loft_three":"北廊三间房的门序","loft_locwest":"梯口与西客房剖面","loft_locmiddle":"中客房与北廊剖面","loft_locbed":"逍遥卧房和廊端剖面","hall_kitchenturn":"从账台到后厨剖面","hall_under":"梯脚、李大娘房和柴房剖面","hall_outrooms":"楼下两间补景剖面"}
for tag,more in {"inn":{"穿过巷口":"depth","横街西望":"westlane","横街东望":"eastlane","长巷望回客栈":"backlane","正门外向堂内":"doorin"},"hall":{"楼梯口看账台":"corner","大堂望后厨砖廊":"port","沿柜脚望廊口":"ledgerfoot","账台内回看楼梯":"ledgerout"},"loft":{"越过堂口看北廊":"fromdoor"},"west":{"床头与双窗":"bedscreen","柜边盆栽与棕竹":"palm","立柜两侧窗棂":"lattices","西厢斜俯近景":"corner"},"middle":{"南椅取距":"edgesouth","东椅取距":"edgeeast","近床柱":"edgepost","近桌面":"edgetable","近格门":"edgedoor","近花架":"edgeplant","靴底与槛":"edgesill","床柱侧向":"edgepostside","椅背侧向":"edgesouthside","花架侧向":"edgeplantside","门扇侧向":"edgedoorside"},"kitchen":{"盘沿和门扇":"overtray","门后看托盘":"trayback","手与锅沿":"handpan","锅沿侧向":"panside","入廊持盘":"before","廊内转身":"swing","转向灶台":"face","持盘跨槛":"cross","过门最窄处":"pass","通过后回看":"inside"}}.items():extras.setdefault(tag,{}).update({k:v for k,v in more.items()if v not in extras.get(tag,{}).values()})
angles=dict(zip(['正向','反向','侧向','广角空间总览','俯视布局'],['front','reverse','side','wide','plan']))
dimensions=['比例与方位','陈设与用途','相邻空间','动作与机位','材质与光色','画面连续性']
neighbours={
 'lower':{'厨房看砖廊':'kitchen_reverse','后厨与大堂相接':'hall_port'},
 'annex':{'从梯侧看大堂':'hall_from_stair','账台方向看梯脚':'hall_return'},
 'sickbed':{'楼梯与北墙两门':'hall_front','从梯脚望病房':'hall_from_stair'},
 'middle':{'北廊门序':'loft_reverse','廊口门序':'loft_front','端盘进中客房':'loft_blockmiddle'},
 'west':{'楼梯上口':'loft_landing','向东望两间客房':'loft_toward_bed','梯边望入':'loft_passage','廊上看转角':'loft_across','持盘过西门':'loft_blockwest','持盘在转角':'loft_blockturn','托盘到梯头':'loft_blocklanding','上层落脚':'loft_blockupper'},
 'kitchen':{'柜台和廊口':'hall_counter'},
 'hall':{'门外迎面':'inn_front','灶间望廊':'kitchen_reverse','楼上俯看':'loft_wide','近门西格架':'sickbed_reverse'},
 'loft':{'一楼楼梯':'hall_front','中客房门前':'middle_entrance','西客房门前':'west_entrance'},
 'inn':{'从屋内回拍前门':'hall_reverse'}
}
observations={
 'lower':[
 '一楼西端补景。游戏复走核对相邻厨房与厨区进出口，尚未找到这间屋子的独立游戏入口。房间的开间和进深按整楼结构设定。',
 '西侧靠门悬巾、向北挂笠，其后有壁柜。北窗居西，靛青帐床居东，盆栽置于床窗之间的小柜上。方桌西、南各一椅，白瓷壶配三只茶盏。',
 '房门偏西，开在南侧格扇一端。门外是后厨一侧的砖廊。剖面可以核对门洞、隔墙、邻房和楼上位置。',
 '门外入内沿西侧走到床前，回身后折返到门外，再核对柜前转身。以实体轮廓复测挂巾和竹笠的间隔。',
 '北窗亮，照出台面陶釉和西墙编篾的暗纹。深蓝帐布、暖白被面与粗麻巾区分远近。光色和旧化以写实定装为准。',
 '正反方向核对单门、桌椅与西墙。此为补景设计，房内物件并非实机确认的原作陈设。'
 ],
 'annex':[
 '一楼梯后补景。实机复走核对大堂、梯脚及相邻区域。没有发现可证明本房内部布置的游戏入口。房间尺度按一楼开间设置。',
 '北侧从西到东为格窗、花盆小柜和米色帐床，床上蓝被和圆枕。南侧偏东开双扇门，东墙靠门有巾架与面盆，桌边两椅。',
 '房门向大堂梯侧。站在室内反看，可见梯扶手与楼板下方。南侧双扇门与西端客房的偏西单门有别。',
 '实测从门外过槛，走方桌的东侧到床前，回身再出门，另测柜前转身，检查袖口与椅背、桌角以及两脚支撑。',
 '北窗的日光从靠窗侧铺到桌面。米色布幔和蓝灰床品区别于西端客房。器物的釉色和材质按定装图。',
 '从俯视、反向和大堂方向核对楼梯投影、门序和室内朝向。把补景实测与游戏相邻区域分开。'
 ],
 'middle':[
 '二楼中段。空间宽约七米半、进深六米半。桌与床靠右，入口在南侧偏西，北墙东端为帐床。',
 '西墙两处盆栽之间仅三幅立轴，南北两端为竹，中央为折梅。方桌的椅在南、东两边。一壶三盏是布景补足。床用浅粉帐与灰蓝被。',
 '从南门出来接二楼北廊，向西过西客房至梯口，向东过回廊去李逍遥卧房。拍反打时门外可见栏杆。',
 '以门槛、桌角、两把椅背及帐床为约束核对实机落点。按门边进退路线排演穿衣替身，门外照和向内的反打成对核查。',
 '地板用棕褐旧木，格扇旧朱色。窗上留白与床幔低饱和粉色供实景调色，夜景另控窗光。',
 '根据游戏第三轮覆盖的完整西墙由四轴修为三轴。茶盏花纹、画芯笔法均为补足。朝桌拍时空出桌北和西侧，不借西客房的花瓶和第三把椅。'],
 'west':[
 '二楼登梯后第一间可进的客房。入口靠南墙西侧，北墙右段是帐床。门内西北角与床边有柜、盆栽和立柜。',
 '桌北、西、南各一把靠背椅，桌上另置一小瓶花。西墙两件开架间挂三轴，中间为墨竹，两侧为疏梅。绛红床幔和暗红被。按实机保留独立三屉柜与灰釉花瓶，柜右留出木墙。第一组双窗下有深色盆栽，铜扣衣柜与近床双窗依次在东侧。不把入口整排格扇移到窗墙。',
 '南门外是楼梯口和折廊。出门往东先到中客房，再往最东卧房。门洞外栏杆不能作为室内陈设。',
 '按门扇侧边、桌边座位和靠床一段走道复测转身。门外向内与室内反打互查。肩袖按一米七七的站立替身计算。',
 '北窗下的灰泥、开扇外柳枝与瓦面、绛红束帐作为调色基准。灯罩、格纸和苇席的花纹为实景补足。',
 '常态置一壶三盏与一瓶花。两窗之间立高柜，西北角屉柜上置花盆，棕竹在第一组窗下。'],
 'kitchen':[
 '厨房在一楼西边。灶靠北墙，南墙格门偏西。中央木案前后留可站空间，门外接灰砖通道。',
 '两座双眼灶共四口锅。西墙从北向南为带盖水缸、菜案、多格碗柜。柜顶由近门处起放深蓝、浅色、红褐三罐。东端为柴。',
 '从大堂柜台旁西行穿过灰砖廊，抵厨房门口右转向北入内。廊西端木桶和北墙工具区分属门内外。上方承接另一侧的木梯。',
 '端木盘从柜前穿过砖廊、转弯、过门、绕木案，另在放下托盘后空手靠近西灶。测量离散姿态及指尖下方的锅面，不模拟热源、平衡和抓握。',
 '砖灶和灶灰有深浅变化，铁锅压暗，红褐木格透光。两组后窗及炉膛余光为布景补光，按写实定装控制明度。',
 '不留遮挡炉灶的独立柱。复核案上菜序、容器和柜格。门扇收在两侧，不能让斜开的门扇占用走道。水缸比例为布景选物。'],
 'hall':[
 '一层大堂宽约十八米半，主入口向南，梯在西北。三张桌分居东侧两席与中席，柜台靠近西南角。按可达位置和桌椅之间的通道确定比例。',
 '平日营业态三席，北席黑陶壶、中席白壶四盏、南席净瓶。柜后置酒坛、碗，台面有账册与红果，梯下留木桶和盆栽。',
 '门前接院子。北侧从西向东有一楼卧房、柴房门，西边经柜旁过道通厨房。木梯上去转入二楼回廊。',
 '核对店门、梯脚、柜台内外以及沿茶桌绕行的通路。按梯前两门、南门反打、楼上俯拍三组方向比较遮挡。',
 '灰砖地面留磨损，东侧格窗向大堂投下斜光。暖色木桌、暗朱格扇及低处青砖各自保留使用痕迹。',
 '营业时茶盏与长凳直立。冲突后翻倒的茶盏与长凳属于另一实例。两种状态下楼梯、廊门和柜台的位置保持一致。'],
 'loft':[
 '从西侧上梯，转过北廊，沿着中空大堂北面通至东端。楼板高于大堂约三米六。廊宽按转角与实机步幅推定。',
 '木地板、朱色格扇、木栏、梯口和两端盆栽要同时保留。北廊靠房一侧作进出，靠栏一侧俯看大堂。',
 '楼梯口邻西客房，向东经过中客房，尽头是李逍遥的房门。廊外与楼下三席使用同一座实体工程。',
 '核对门槛、栏杆收口、转角、全身走位及向下取景。坡梯的位置由上下层相反方向互证，走位数据不证明快速下梯动作。',
 '老木梁保留深浅边和磨亮扶手，朱红格扇与米色格纸交替。拍摄用从下层反射的暖光托起暗部。',
 '从三处房门反打栏杆时，下层席位不反向。不同房门形制相似，依据楼梯、栏杆和盆栽定位。'],
 'inn':[
 '客栈临街主入口朝南。实机覆盖门廊和前街石板路，街区远端未按一比一测绘。两层檐口、门柱和门槛用于对齐内外。',
 '主门两侧纸格、门灯、瓦当和旧木门柱。院中保留井、木桶与洗衣用具，远处街景为布景补景。',
 '由街上越过门槛进入大堂。院内朝北和大堂朝南取景互为反向。门柱与门槛从同一栋工程测量。',
 '核对由街面到门槛的活动区域，井边转身、廊下行走与入店位置。不能以可达点推断全镇每条街都做过复原。',
 '灰瓦、木檐、旧灰泥和斜射日光构成院落的用色。重点检查树下阴影、搭在浅盆上的织物和井圈层次。',
 '实机从院内面向正门看，井在右，小屋在左。按本片定装，井改在门轴以西 4.12 米，小屋换成隔院门屋。浅盆和桶分井边、东侧两组，井沿提桶、红蓝晒衣和巷道转角是布景设计。'],
 'sickbed':[
 '大娘的卧房在一楼，略宽于进深。桌、床、盆花都靠东，门内西侧的空场留给多人进出。模型范围约 9.08 × 7 米，尺寸由游戏格数、家具和门宽换算。',
 '一张方桌，一把木椅，桌面留壶与碗。西墙近门为四列木架，中段留空，靠窗为两列木架。上层开格下层抽屉。床侧矮柜上是盆花，下方一盏低灯。枕头为一根横放长圆枕，浅驼布套和深色两端连在一起。灯罩编法及格窗纹样以近景定装为准。',
 '南面两扇格门打开，门外是灰砖大堂。出门向东是柴房，往西到上楼的木梯。卧房在一楼，没有借用逍遥卧房的楼板和暗口。',
 '等身替身高 1.77 米。检查跨门槛、绕过椅背、靠近床边、前倾探手及三处转身。另做五组卧姿，检查后脑与颈部同枕套的间隙、脚跟位置、侧面支撑、揭被后双臂的位置以及近景的脸部遮挡。门口斜向全身机位会被门扇遮挡，拍入室先在门外取正，再向东跟随。',
 '保留灰砖、木梁和暗朱格扇。北边四扇窗透光，瓦面和树影入景。用棕红被面、淡米色帷帐和暗木色床框。连续拍摄按定装的窗影与桌边受光。',
 '保留游戏的东北床区，沿东墙纵向放置帐床。门口向东北取景能同时看见床和桌。反打时桌退到画左，门外露出大堂。实景灯笼罩材与模型有细微差别。'
 ]
}
def assemble(card,meta,R,m,d,read,ref,er,tree,instance='yuhang'):
 assert instance in ('yuhang','yuhang_after')
 after=instance=='yuhang_after'
 home=meta.environments[card]
 if after:
  assert card in ('hall','loft')
  home=home.variants[instance]
 assert home.instance==instance
 text=list(observations[card])
 if after:
  text[1]='打斗后中席有四只茶盏，其中一只侧倒，桌面留下茶渍。靠南的凳子翻倒并移位。四凳均保留。白壶、北席黑陶壶、南席净瓶与柜台的算盘、账册均保持原位。'
  text[5]='事后状态下，楼梯、柜台、门洞和三处茶席沿用常态结构。倒凳、倒杯与泼洒茶水须同步出现。'
 key='yuhang.'+card
 root=m/'inspection'
 def still(pose):
  folder='plans_'+instance if pose=='plan' else 'house_'+instance
  return ref(root/folder/(card+'_'+pose+'.jpg'))
 comparisons={n:still(shot)for n,shot in angles.items()}
 details={n:still(shot)for n,shot in extras.get(card,{}).items()}
 parent=er.INN_EXTENSION.get(key,key).split('.')[-1]
 game=R/'game'/('walkable_'+('apron' if card=='inn' else parent)+'.json')
 survey=read(game)
 ckpt=ref(d/survey['checkpoint'])
 assert ckpt['sha256']==survey['sha']
 measurements=dict(sections=ref(m/(instance+'_sections.json')),survey=ref(game),evaluation=ref(m/(instance+'_survey_'+parent+'.json')),traversal=ref(m/(instance+'_through.json')),visibility=ref(m/(instance+'_visibility.json')),envelope=ref(m/(instance+'_light_envelope.json')))
 if card=='sickbed':measurements.update(blocking=ref(m/'yuhang_blocking_sickbed.json'),resting=ref(m/'yuhang_rest_sickbed.json'))
 if card!='sickbed':measurements.update(rehearsal=ref(m/f'{instance}_actor_{card}.json'))
 if card=='loft':measurements.update(gallery=ref(m/(instance+'_gallery.json')),neighbourRoutes={q:ref(m/f'{instance}_actor_{q}.json')for q in ('west','middle','bed')})
 if card in ('hall','loft','inn'):measurements.update(dressing=ref(m/(instance+'_state.json')))
 if card=='hall':measurements.update(counter=ref(m/(instance+'_counter.json')))
 if card=='middle':measurements.update(middlePass=ref(m/'yuhang_middlepass.json'),middleEdge=ref(m/'yuhang_middleedge.json'))
 if card=='west':measurements.update(northWall=ref(m/'yuhang_windowaudit.json'))
 if card=='kitchen':measurements.update(carrying=ref(m/'yuhang_kitchen_carry.json'),kitchenDetail=ref(m/'yuhang_kitchen_detail.json'))
 if card=='inn':measurements.update(exteriorWalk=ref(m/'yuhang_actor_branch.json'))
 for name in er.SECTION_ROOMS[card]:details[crossViews[name]]=ref(root/('house_'+instance)/(name+'.jpg'))
 for title,source in neighbours.get(card,{}).items():details[title]=ref(root/('house_'+instance)/(source+'.jpg'))
 footage=[]
 if card in ('loft','west'):measurements['leaves']=ref(m/(instance+'_leaves.json'))
 if card=='loft':
  details['北廊纵深']=still('drama')
 if card=='west':
  measurements['gallery']=ref(m/'yuhang_gallery.json')
  measurements['neighbourRoutes']={q:ref(m/f'yuhang_actor_{q}.json')for q in ('loft','middle','bed')}
 return dict(schemaVersion=er.RULE,space=key,instance=instance,project=home.blender.sha256,layout=home.layout.sha256,spatial=er.spatial_fingerprint(tree,key),viewFiles={n:v.sha256 for n,v in home.views.items()},comparisons=comparisons,details=details,footage=footage,measurements=measurements,checkpoint=ckpt,observations=dict(zip(dimensions,text,strict=True)),limits='依据实机、写实定装和整楼工程核对静态空间。真实尺寸和道具用法中无法辨明的部分为本片设定。采样不代表动态动作安全。')

