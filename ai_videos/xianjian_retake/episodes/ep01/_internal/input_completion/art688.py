from base import *
from tools import asset_registry as ar
p=d/ar.SPACES;t=read(p);nodes=t['nodes']
notes="""altar|火把嵌在暗色块石墙面，方台高出地面。|火光只扫亮方台倒角与砖缝，保留侧廊黑位。
baihe|村边小径贴着陡石壁，草丛压向路沿。|压弯靠路的草梗，岸边留深色潮线和新旧脚印。
black|路牌竖在荒草与石道交界处，栅栏在暗处断开。|横扫的冷光掠过褪色木纹，留一处空荡的门洞。
canal|河道旁是砖驳岸，岸上有浅色墙与花窗。|用水面碎光照出靠水砖缝里的苔藓，岸上保留偏暖石面。
cavern|洞内窄路在岩壁之间折返。|石笋根部留水垢，湿石反射一线冷光，引导视线到分岔。
cemetery|破篱和低矮墓石夹在深草中。|让近处枯草局部遮住碑脚，后景只保留参差的碑顶。
crossing||在两股人流交汇处保留磨圆的路石和深浅不同的车辙。
ding|田宅室内的供桌两侧有绿植，器物沿墙摆放。|让烛芯焦黑、香灰微落，供果只在窗边有薄亮边。
dream||用前景湿松枝、云隙和远峰层叠表现高度，避免云雾遮住落脚点。
dry|瓦檐下放着两只大小不同的木盆。|外沿用晒白木纹，木盆底留一道深色水圈。
fruit||按成熟程度分筐，保留竹篾断口与果蒂压痕。
garden||从廊柱间分出近、中、远三层庭景，院石留雨后反光。
general|石阶下有粗石柱和堆叠的骸骨。|以微亮台阶侧缘划出下行方向，柱脚留下风化剥落层。
han|木屋门外是碎石路，近门处放了炉具。|把药渣和竹筛放在檐下，给通行处留出担架宽度。
hill|暗绿林径贴着高草与岩壁。|做出草叶前后光差，裸露树根沿坡势延伸。
island|木筏靠在有明显高差的草岸下。|筏绳吸水转深，水线以下木皮发暗，岸边细浪分两次回落。
jade|书格沿数道隔墙延伸。|经卷封套按使用频率褪色，侧光只亮书脊与木格棱线。
lane||低矮竹篱用麻绳错结，门前保留扫帚留下的弧形痕。
lin|红毯、折屏、圆案和供桌划分出前厅。|让毯面顺逆绒产生明暗变化，屏风遮住一部分侧门。
lotus|石桥有雕柱，桥头立像，水面可见莲叶。|桥头石面略干，靠水下缘转暗，莲叶背面接冷色散射光。
maze|窄道接八角石台，台侧直接临水。|明暗交错的湿石拼缝标出边界，水纹只扰动倒影。
mercy|水中八角台的中央有嵌石。|用水面反光提亮莲座下缘，保留雕刻背光面的凿痕。
mount||沿殿柱纵深控制光衰减，近处石阶留细微磨损。
opera|高台红帷下方是石面街道和台阶。|帷角压出重褶，侧面留换景绳与木楔，避免遮挡台口。
pharmacy|成排小抽屉、陶罐和长柜分出配药区。|常用屉口磨亮，案面留药杵划痕与半折包药纸。
port||水岸摊位沿坡错落，背阴处留新鲜鱼鳞反光，码头木桩留涨落水线。
rice_store|铺面紧挨河岸，瓦檐下是门板与招牌。|麻袋口露少量米粒，门槛磨亮，靠河瓦片有湿痕。
salt|瓦房外摆着低桌，旁边有晾衣绳。|墙脚形成浅盐霜，门下保留搬货磨出的浅沟。
shore||临水一侧保留潮痕，门边绳结和木桶以侧光勾边。
shuiyue|回访可见青灰石质墙面、红色长毯和成排药瓶。|门洞保留大块青灰石收边，石阶冷光与毯面暖色分离，禁止木门。
smith|铁砧、砌炉与整排坯料分区摆放。|把氧化皮聚在砧脚，炉芯仅照亮临近一侧工具。
suinn|朱色格扇和灯笼环绕灰砖大堂。|桌沿用磨亮暗木，灯影落在灰砖拼缝里。
sustreet|石街与临水柳树平行。|柳条分近远两层，水光只落在岸边几排路石上。
suzhou|栏杆沿长满莲叶的水面转折。|路边草茎压低，远处用湿雾分开树影与岸线。
temple||香炉积灰，檐下露出被雨水侵蚀的旧彩，门口石面保留苔斑。
tomb||墓前竹叶自然堆积，近墓石一圈露出新扫过的细土。
tower||近处石阶和远处塔身用雾层分开，保留塔底强烈的尺度参照。
well|井圈旁放木桶与盛菜的木盆。|井绳接触处磨出两道浅槽，地面水滴由近向远变少。
wildinn||门边保留风干泥点、系绳磨痕与错落的柴束。
yangzhou|两面青瓦坡屋顶在白墙上方相接。|瓦面干湿不均，瓦当边缘露脱釉细纹，走脊保留稳定落脚区。
yuhang|楼梯位于大堂侧面，朱色格扇沿二楼回廊排列。|楼梯扶手中段与踏步外缘磨亮，楼下冷灰砖面和楼上暖木地板拉开明度。
yuhang.hall|回廊下方能看见长木梯、箱笼与盆栽。|楼梯下压暗，柜台近侧留一束斜光照茶渍与算盘。
yuhang.loft||木栏和格扇在转角处留空，避免横移时遮住人物面部。
yuhang.kitchen||灶灰沿砖缝变暗，挂勺和竹筛避开门口走位。
shuiyue.pill|浅色瓶器成排放在两层架子上。|按新旧和油润程度区分釉面，柜脚留浅色磨粉。
shuiyue.palace|宽红毯经过青灰石柱之间。|在石柱根部留下细碎反光，毯边金线只在掠射光下可见。"""
for line in notes.splitlines():
 key,obs,design=line.split('|')
 if obs:nodes[key]['observed']=obs
 nodes[key]['design']=design
assert all(nodes[b['site']].get('design') for b in reg['buildings'].values())
for k,n in nodes.items():
 if k=='yuhang.bed':n['placement']=dict(origin=[7.5,4.,0.],yaw=0.,size=[5.,4.,3.6])
 if k=='yuhang.sickbed':n['placement']=dict(origin=[7.5,-4.,0.],yaw=0.,size=[5.,4.,3.6])
 if k=='yuhang.west':n['placement']=dict(origin=[-7.5,-4.,0.],yaw=0.,size=[5.,4.,3.6])
 if k=='yuhang.middle':n['placement']=dict(origin=[-7.5,0.,0.],yaw=0.,size=[5.,4.,3.6])
for k,z in [('f1',1.8),('f2',5.4)]:nodes[k]['placement']=dict(origin=[0.,0.,z],yaw=0.,size=[20.,12.,3.6])
for a in ['bed','sickbed','west','middle']:
 t['passages'].append(dict(start='yuhang.'+a,end='yuhang.loft',kind='门',startPoint=None,endPoint=None,width=None,height=None,evidence=None))
for a,b,kind in [('loft','hall','楼梯'),('hall','inn','门')]:
 t['passages'].append(dict(start='yuhang.'+a,end='yuhang.'+b,kind=kind,startPoint=None,endPoint=None,width=None,height=None,evidence=None))
r=ar.Registry.model_validate(reg);ar.SpatialCatalog.model_validate(t).validate_assets(r)
save(p,t)
print(len(t['passages']),len(notes.splitlines()))

