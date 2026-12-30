from base import *
from PIL import Image
import re
old=copy.deepcopy(gs)
pool=read(F/'pool.json')
J=Z/'_internal';J.mkdir(exist_ok=True,parents=True)
cal=read(P/'_internal/calibration.json');frames=cal['shots']
views=read(F/'angles.json')
def put(file,path):
 src=Path(file);path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 if not path.exists()or sha(src)!=sha(path):shutil.copyfile(src,path)
 return path
wide=put(views['wide'],J/'wide.png')
cal['anchors']=gs[0]['space']['master']['anchors']
cal['wide']=dict(camera='CAM.WIDE',sha256=sha(wide),eye=[-34,-73,107],target=[0,9,0],lens=27)
camsha={c['camera']:sha(views[c['camera']])for c in frames}
assert len(set(camsha.values()))==len(camsha)==80
app={}
def appearance(j):
 if j<=2:return '8720a','雨后林道','雨后林地，树根沾泥，叶面挂水。地上只余枯叶。'
 if j<=11:return '27df0','青叶与断堤','厚荷叶从深水里自然长出，叶脉向外分叉，缺口和卷边各异，水珠在蜡质叶面滚动。古堤湿石有苔痕。'
 if j<=18 or 67<=j<=71:return 'a7c33','四砖与八角台','青灰老石铺成的八角台，四方砖嵌在台面，四周湿石有裂隙，水雾遮远山。'
 if 40<=j<=44:return 'cd7fd','白玉观音','白玉观音的面容、莲座、湿润玉纹按此图。远山云雾与水面相接。'
 if 72<=j<=76:return 'a7c33','柱身与水线','只取八棱柱的湿石纹理与水线，活动荷叶已经消散。柱路随动作逐根出现。'
 if j==79:return '2mazepost','回望池面','面向水道回望，肩后尽是水面薄雾与远处石柱，桃枝在身后。'
 if j>=77:return '366ef','雨后桃林','古木、湿润石径，花影被林间漫射光照亮，远处有湖雾。只见桃林岸。'
 if j in (19,20,21,22,28,29,30,31,32,33,34,39,49,50,51,52,58,59,60,61):return '2mazepost','荷叶与水道','深水里石柱布满苔痕，深碧叶上有露水，叶脉放射，边沿自然起伏。'
 return '27df0','湿石与青叶','只取湿石、青苔、水色与荷叶表面的真实肌理，石台和道路的形状取本机位。'
for j,(g,row) in enumerate(zip(gs,frames),1):
 gid=g['id']; out=J/gid;upload=out/'upload'
 key,title,look=appearance(j)
 src=Path(pool[key]);app[row['shot']]=dict(path=src.as_posix(),sha256=sha(src),tag='@图片1')
 cam=row['camera'];row['backgroundSha256']=camsha[cam]
 master=g['space']['master'];master.update(view=cam,tag='@图片2',views=camsha,wide=dict(**cal['wide'],path=wide.as_posix()))
 g['space']['place']='仙灵岛水阵 · 实景外观与机位分离 127'
 shot=g['shots'][0];stage=shot['staging']; originals=g['inputs']
 geo=originals[0]
 assert geo['role'].startswith('机位位置图')
 detail=[f for f in originals if f['kind']=='image' and f!=geo and not f['role'].startswith('场景主图')]
 if j in [3,40]:detail=[copy.deepcopy(f)for f in old[3]['inputs'] if f['name'] in ['李逍遥','灰麻行囊','长身佩刀']]+detail
 audio=[f for f in originals if f['kind']=='audio']
 files=[]
 def add(x,n,role):
  orig=Path(x);num=len(files)+1;tag='@图片'+str(num)
  path=put(orig,upload/('%02d'%num+orig.suffix.lower()))
  with Image.open(path)as a:
   width,height=a.size
  files.append(dict(tag=tag,name=n,role=role,kind='image',path=path.as_posix(),width=width,height=height,sha256=sha(path),bytes=path.stat().st_size))
  return tag
 add(src,title+' · 外观原图','场景外观 · 只取实景质地与天光')
 add(views[cam],'空景 · '+cam,'场景主图 · 本机位布景边界和水线，不作质感参考')
 names=[f['name']+add(f['path'],f['name'],f['role']) for f in detail]
 stage['view']=tag=add(geo['path'],geo['name'],geo['role'])
 assert len(files)<=9 and len(set(f['sha256'] for f in files))==len(files),(gid,names)
 for a in audio:
  path=put(a['path'],upload/'voice.mp3');files.append(dict(a,path=path.as_posix()));names.append('台词声线'+a['tag'])
 shot['text']=shot['text'].replace('@图片1',tag)
 orig=g['prefix'];extra=[s for s in orig.split('\n')[2:] if '为同一布景' not in s]
 oldform=orig.split('\n')[0].split('立柱和堤岸为灰色。')[-1] if '立柱和堤岸为灰色。' in orig else ''
 notes=oldform.split('体块颜色')[0].split('保持真实材质')[0].split('实拍材质')[0].replace('蓝块不画手臂，','').replace('蓝块省去手臂，','')
 prefix=['写实古装电影，16:9，真人实景，独立单镜。@图片1 是环境外观定稿，只取自然材质、光色和空气感，不照搬物体数量和摆法。'+look,
         '@图片2 是本镜空景，只对齐地形边界、透视和远近。'+tag+' 是机位位置图，只取遮挡、支撑、落点和取景。两张空间图均不提供材质、光线或动作姿势。']
 if names:prefix.append('，'.join(names)+'。人物和道具看各自定妆原图，动作表情由演员自然完成。')
 if j not in (68,72):
  prefix.append('位置图中蓝色代表李逍遥。'+('棕块是右胯灰麻包，左腰佩刀。'if any('灰麻行囊'in s for s in names)else ''))
 else:prefix.append('空镜，人物留在画外。')
 if 3<=j<=76:
  prefix.append('真人尺度，水面有风纹和碎倒影，湿石边缘深浅不一，远处薄雾分层。'+('固定青叶扎根，铜褐荷叶可以载人移动。' if 15<=j<71 else ''))
 if notes:prefix.append(notes)
 prefix+=extra
 if j in (58,59,60):prefix.append('空景仅示柱位，箱体在柱顶，箱盖开合与箱内物品以动作时序为准。')
 if j<=2:prefix.append('战斗已过，妖怪不再出现。')
 if j==3:prefix.append('从他身后掠过，保持人物真人背影，越过肩头再看见水面。')
 if j in (40,41,42,43,44):prefix.append('观音以外观图为准，空景只保留石台，位置按机位图。')
 if j in (3,34,36):prefix.append('堤面高出水面，湿润但无积水，水线止于石墙侧面。')
 if j in (5,10,11):prefix.append('青叶边沿有自然缺口。保持各自的落脚中心，卷边、叶径、虫孔和水痕各不相同，迎风有细小起伏。')
 if j in (10,33,50,51):prefix.append('移重前两脚分别踩实相邻叶片内侧，前脚踏稳后脚再离开。身体可以投影到缝隙，脚底始终有支撑。')
 if j in (67,68,69,70):prefix.append('四块砖中只让西北一砖明灭，其他砖始终不发光。')
 if j in (70,74):prefix.append('脚掌落在坚实顶面内侧，先踩稳再移重，鞋底贴实，没有悬空踩水。')
 if j in (72,73,74,75,76):prefix.append('柱顶升稳后与台面齐平，约高出水面二十厘米。各段石柱有不同的崩角、水垢和苔斑，水沿凿痕流下。')
 if j==71:prefix.append('先看清四砖中仅一块闪动，落脚踩实才有后续变化。')
 if j in (72,73,74,75,76):prefix.append('外观图里的褐叶已消失，按本镜进度控制露出水面的柱数。')
 prefix.append('按实景重新塑造自然轮廓、细致纹理、接触阴影和纵深。几何色标不入画。')
 g.update(inputs=files,prefix='\n'.join(prefix))
 t=out/'prompt.txt';t.write_bytes('\n'.join([g['prefix'],shot['text'],g['suffix']]).encode('utf8'))
 g.update(promptPath=t.as_posix(),promptSha256=sha(t))
 assert re.sub('@图片[0-9]+','',old[j-1]['shots'][0]['text'])==re.sub('@图片[0-9]+','',shot['text'])
 assert all(x in g['prefix'] for x in extra)
 assert set(x.name for x in upload.iterdir())==set(Path(f['path']).name for f in files)
dump(J/'appearance.json',app);cal['appearanceSha256']=sha(J/'appearance.json')
dump(J/'calibration.json',cal)
for g in gs:g['space'].update(calibration=(J/'calibration.json').as_posix(),calibrationSha256=sha(J/'calibration.json'))
doc['title']='第 3 集 · 荷叶水阵 · 循光踏阵 · 逐镜外观核对 127'
doc['tagline']='80 镜，电影预演和几何走位仅供审看。打开「Seedance 镜头与参考」核对每镜实传图和提示词。摘莲、观音台三句按原决定同期说，预演仍以字幕标示。'
oldv=doc['editVersion'];doc['editVersion']=sha(J/'calibration.json')[:12]
doc['navigation']=[dict(r,href=r['href'].replace(str(P.as_posix()),Z.as_posix()).replace(oldv,doc['editVersion']))for r in doc['navigation']]
doc['downloads']=[]
(Z/'preview.json').write_bytes(json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode('utf8'))
print(len(gs),sum(len(g['inputs'])for g in gs),len(set(x['sha256'] for x in app.values())))
for k in range(4):
 files=[(g['id']+label,next(f['path'] for f in g['inputs'] if f['role'].startswith(role)))for g in gs[k*20:k*20+20]for label,role in zip('ABC',['场景外观','场景主图','机位位置图'])]
 sheet(files,'audit'+str(k),6,263)
sheet([(g['id']+label,next(f['path'] for f in g['inputs'] if f['role'].startswith(role)))for j in (3,5,7,12,17,20,28,40,58,68,72,77) for g in [gs[j-1]] for label,role in zip('ABC',['场景外观','场景主图','机位位置图'])],'twelve',6,297)
