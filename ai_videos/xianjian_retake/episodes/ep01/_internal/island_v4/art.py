from scout import *
from concurrent.futures import ThreadPoolExecutor
jobs={}
def add(k,ref,desc,where=None):
 refs=[img(z) for z in ref]
 dest=where or (fold(ref[0])/'views/island'/f'{k}.png')
 jobs[k]=(dest,refs,desc)
mc={72:('绿叶小妖','贴地约小腿高，黄绿色湿叶有锯齿，尖叶向前覆住红眼，根须组成两侧抓地的短趾。','伏成一堆枯叶根趾扣地；前叶翘起、根趾绷紧；斜上扑咬，叶缘向前拢，后根离地；失手贴地滑开，根趾撑开制动，回头准备下一扑。'),73:('绿叶妖精','比小妖宽大，墨蓝绿多层革质叶裙，小片红眼在上层叶缝里，成对的粗藤向后卷曲，数根扭结的根脚承重。','侧根压住湿土蓄力，卷须收紧；解开一条长藤低位横扫；藤尖裹紧一枚咬了一口的红苹果，藤身绷成直线；藤梢断裂，两端回弹，主体失去平衡向左侧翻，叶片飞散。')}
for i,(name,design,moves)in mc.items():
 home=A/'characters'/f'c{i}_{name}'
 base='实拍仙侠电影植物精怪的造型部门参考。参考图1为本片已经定稿的唯一物种和材质，不要重新设计。'+design+'湿润的叶面有真实微虫孔、泥水、叶脉和纤维，所有角度特征一模一样。不要出现人、字、编号、图标、边框或任何额外生物，拒绝游戏渲染感。'
 add('c'+str(i),['p'+str(i-54)],base+'横幅超宽3:1，纯浅灰摄影棚，严格等宽三栏，左栏正面，中栏严格朝左的90度侧面，右栏180度背面（背面看不见眼睛）。一栏一个完整全身，正交，地面线齐，三只相同大小，轮廓完整留白，藤尖不越过各自三分之一画幅界线。自然接触阴影。',home/'_internal/turns.png')
 add('attack'+str(i),['p'+str(i-54),'path'],base+'参考图2的湿林地。横幅16:9，四个相等的实拍镜头2行2列，无文字的连续动作样张，机位锁定在侧面，地上同一块石头做尺寸标记，每格只有同一只精怪，不可站成人形。从左到右从上到下四个阶段。'+moves,home/'skills'/'attack'/'poses.png')
for k,ref,desc in [
 ('sick',['57'],'客栈二层病房，参考图1原木柱、红褥棕红被、暖棕帐幔的床和后侧格窗一丝不变。床沿右墙，床头靠画面右，门在对侧墙，方桌在窗前，床和门之间有一只矮凳。不要多出第二张床。'),
 ('salt',['58'],'余杭盐铺王家，复原图1里迎街敞门、靠墙货柜、竹匾、白盐袋、摆在门内的方桌和长柜。不要出现现代标志，柜上不放药。'),
 ('medicine',['47'],'洪氏药铺。严格保持图1的百子柜、木药柜台、两把椅子和门窗位置，药柜后的光从木格窗打过来。只有一座柜台，柜前可候诊。'),
 ('door',['14','30'],'余杭客栈正门门槛，图1的正门两根柱子、门扇朝里开，室内必须接到图2同一柜台。靠面对客栈左门柱外侧放一条窄的矮木凳，凳面空着。'),
 ('wood',['path','forest'],'仙灵岛海滩和莲池之间的湿林，沿用图1石径外观，图2远处池水。两条粗树根从路右侧大榕树脚伸到路中央，左侧一块大灰石，石与树之间可供人侧身通过。'),
 ('boat',['landing','59'],'一艘小的实木乌篷船，竹编弧顶占船尾半长，船头是露天木板甲板，一卷粗麻绳，一支长木橹，固定形制，船头微翘。图一的短栈桥，图二只是参考近景船体。'),
 ('alchemy',['pill','pillclose'],'水月宫石砌丹室。图一中的两层白瓷瓶架和图二的灰青石壁。窗在药桌左边，柜架贴远墙，中央有小长方形石药桌，桌面空，木质建筑禁入。'),
 ('dock',['23','54'],'余杭港。同一座短栈桥接石岸，一条乌篷船拴在末端。图一为基准，图二为远处石堤。树沿河岸，帆船始终在外河。')]:
 extra='第一格正门外斜视，第二格门内看内景，第三格从里面反打门口，第四格从高处斜俯室内交代出入口和家具关系。'
 if k in ('wood','boat','dock'):extra='第一格正向远景，第二格反向看路，第三格侧面中景，第四格高机位斜俯展示空间关系。不额外盖建筑。'
 if k=='alchemy':extra='第一格门内广角，第二格从窗边看架子，第三格药架方向反打看门口，第四格高处斜俯展示空间。'
 add(k,ref,'中国古装真人电影实景勘景照片，横幅16:9，四个等尺寸16:9照片上下左右各两格，拼成2x2满版无缝组照，同一物理空间旋转机位，不做任何改建。'+desc+extra+'固定日照方向，相同材料尺度，写实摄影，有空气感，空景，无人、无怪物、无字、无水印、无边框、无示意线。')
add('lingzhi',['47'],'写实电影道具单品定妆照，横幅16:9。图一药铺中木柜面，一棵完整野生赤棕色灵芝横放在摊开的一张无字粗黄药纸上，扇形菌盖同心橙棕细纹、外缘淡米白，短柄弯成钩，窗光擦出柔和光泽。近景，只有这件物品，无人无手无字，保持原木柜台质感。',A/'props'/'p28_赤棕灵芝'/'p28_赤棕灵芝.png')
add('knife',['p17'],'实拍武侠片武器资产定妆，16:9横幅，无人、无手、无字，完整一把刀和一具空鞘平行平放在深木桌面。沿用参考图一的刀头形状、铜护手、黑缠布柄、朴素木鞘，以及刀脊的弧度，严格修正比例为长身单刃佩刀，刀刃长约七十二厘米是握柄的四倍，鞘的长度与整个刀刃完全匹配，刀身不折断，刀把在左侧。俯拍，展示全长。',A/'props'/'p29_长身佩刀'/'p29_长身佩刀.png')
def make(k):
 dest,refs,text=jobs[k];dest.parent.mkdir(exist_ok=True,parents=True);p=I/'art';p.mkdir(exist_ok=True)
 if dest.exists():return
 ticket=p/(k+'.json')
 if ticket.exists():print('check existing',k,flush=True);return
 cmd=[sys.executable,'tools/codex_image.py','--out',rel(dest),'--prompt',text]
 for f in refs:cmd+=['--ref',rel(f)]
 wr(ticket,dict(target=rel(dest),refs={rel(x):sha(x) for x in refs},prompt=text))
 with open(p/(k+'.log'),'wb')as log:r=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
 print(k,r.returncode,dest.exists(),flush=True)
if __name__=='__main__':
 assert next(z for z in rd(I/'models.json')['models'] if z['id']=='codex_image')['available']
 keys=sys.argv[1:]or ['sick','c72','c73','door','medicine','salt','lingzhi','boat','wood','attack72','attack73','knife','alchemy','dock']
 with ThreadPoolExecutor(4)as pool:list(pool.map(make,keys))
