from compose import *
import copy,shutil,collections,csv,re,zipfile,os
from PIL import Image
from urllib.parse import quote
def put(a,b):
 b.parent.mkdir(exist_ok=True,parents=True)
 if not b.is_file()or sha(a)!=sha(b):shutil.copyfile(a,b)
 return b
assert 'REOPEN OK' in (L/'reopen.log').read_text('utf-16')
assert sha(L/'maze.blend')==cal['layoutSha256']
layout=put(L/'maze.blend',V/'maze.blend');calfile=put(L/'calibration.json',F/'calibration.json')
src=P/'preview.json';prior=read(E/'previews/ep03_lotus114/audio_preview.json')['items']
catalog={q['name']:q for group in d['seedance']['groups']for q in group['inputs']if '位置图'not in q['role']}
catalog={k:dict(v)for k,v in catalog.items()};items=[];groups=[]
special={3:'机位在林口向外，人还在画外',6:'堤沿在左下，首叶在右前，重心留岸上',8:'蓝块上部只定脸的位置，眼神向下',13:'八角台四砖交点居中，缝内无光',16:'八角台在左，叶缘贴右侧，后脚尚未离台',19:'铜褐叶中心为双脚位置，靴子仍在原来那道叶脉上',21:'西折堤在前方，先从柱间看见一角',24:'灰麻包固定在右后胯，短锤正在出包',26:'红色锤面接第一尊石膝，石像在画右',29:'上方是裂痕和粉瓣，下方是带一粒白籽的绿蓬',30:'白色小球是落进掌心的莲子，后方莲蓬已空',31:'裂柱留在画右，褐叶远离它，绕过前方另一根柱',32:'从柱列另一边再靠近裂柱，粉瓣未动，莲蓬已经空了',33:'与取籽时同一侧同一花瓣，绿色莲蓬只余暗孔',35:'左右各有一片移动褐叶，中间是相接的两片青叶',36:'视轴保持不变，蓝块为换到右边褐叶后的落点',40:'横锤击到第三尊的腰甲，保留近身距离',43:'画中只取水面，白色几何体是倒影落区，白玉观音仍在岸上',45:'右手的锤悬在白玉座之前，与观音没有接触',46:'浅色石座正面深灰平面是刻字区域，摄影机越过肩膀，只看石座',49:'白点是左手托起的莲子，右手垂锤',50:'回忆客栈，暖黄色卧形体是婶婶，头在枕侧',54:'两台隔一整片深水，近端是碎石，远端站着第五尊',55:'脚尖到台边为止，深水中没有落脚点',57:'从左侧褐叶登第一片固定青叶',58:'人物由左往右，踩在第二片固定青叶上',59:'沿同一方向移到右侧褐叶，换乘完成',61:'第五尊在左，锤面抵住石膝，柄裂但仍连在一起',64:'锤头还在短柄上，他先看裂纹，再向远处抬眼',65:'黄纸露在青叶下，少年仍在旁边褐叶上',66:'左手取五张贴合的黄纸，锤在右手',67:'符纸集中在右后胯包口，仍拿着有裂纹的短锤',70:'从东北堤接近第六尊，足下仍在石台，锤举过头，尚未接触',71:'第六尊在左、人在右，锤面击中石膝后石身先裂再断柄',72:'从斜上方看，残石之外，红色锤头和棕色短柄已分开落地',73:'头部件停在原地，手中只有一截短柄',74:'两截重新分开放在残石旁，双手松开',76:'锤的两截留在东北折堤，身上只有腰刀和小包',77:'白色与蓝色体块在水面上标倒影位置，水里没有第二个人',78:'白色倒影仍是原来那尊观音，主体没离开台座',79:'闪回，取先前白玉台座碑面后半句，字在石头上',80:'闪回同一裂柱，取籽后莲蓬只剩暗孔',81:'闪回八角台，四块砖完好，台外没有桥',82:'闪回第一次踩砖，交缝仍暗',83:'回到现在，褐叶经过远处那根裂柱，空手折返',85:'少年先停在东南外圈，砖缝透光，水面还没有桥',86:'和第一次踩砖取完全相同的角度，中心受力后四砖同时亮',87:'只有紧贴台沿的第一根柱齐平，其他仍在水下',88:'长列白石柱从台沿连续升到对岸，图示完成时的落幅',89:'第一根柱顶与石台同高，少年这才落脚',91:'前方是覆苔岸线和桃林，桥面接入石堤',92:'回望来路，柱桥仍在，仙灵洞天刻石固定在径边',93:'灰白的石面为四字刻字区，少年在旁边读出声',95:'只拍转身和视线，林子深处留在画外'}
prev={}
def refs(n):
 if n==50:return ['李大娘病中','场景净景 · sick2']
 is_empty=n in {3,43,46,78,79,80,81}
 names=[] if is_empty else ['李逍遥']
 if n in {1,8,10,14,17,18,20,23,25,32,34,44,45,48,51,63,64,70,73,75,93,94,95}:names+=['选角近照']
 if not is_empty and n not in {6,9,13,19,29,30,33,49,55,65,66,82,86,89}:names+=['灰麻行囊','长身佩刀']
 if n<=2:names+=['林道净景','小叶妖']
 elif n<=11:names+=['堤头浮叶']
 if n in [12,13,14,15,16,17,18,81,82,84,85,86]:names+=['八角台 · 未启动']
 if 87<=n<=92:names+=['八角台 · 升桥后']
 if n in [15,16,17,18,19,20,21,22,*range(28,38),39,42,43,52,56,57,58,59,65,66,67,68,76,77,78,80,83,84]:names+=['铜褐荷叶 · 移动']
 if 23<=n<=27 or 37<=n<=41 or 52<=n<=55 or 60<=n<=62 or 68<=n<=72:names+=['石武士 · 同一尺寸']
 if (24<=n<=27 or n in [38,40,41,42,44,45,48,49,51] or 52<=n<=71):names+=['破天锤']
 if 72<=n<=75:names+=['断裂的破天锤']
 if n in [29,30,31,49,51]:names+=['雪莲子']
 if n in [65,66,67]:names+=['五灵符']
 if n in [43,44,45,46,47,48,51,77,78,79]:names+=['场景净景 · guanyin']
 if 92<=n<=95:names+=['场景净景 · peach1']
 if n in [8,10,17,18,20,34,64,93]:names+=['李逍遥 · 声线']
 return names
file=F/'angles.csv';out=file.open('w',encoding='utf-8-sig',newline='')
cw=csv.writer(out);cw.writerow('帧 场镜 秒 标题 画幅 焦距毫米 方位度 俯角度 机位X 机位Y 机位Z 目标X 目标Y 目标Z 落点 动作'.split())
for n,(t,r) in enumerate(zip(d['items'],rows),1):
 assert r['shot']==t['chapter']+'_'+t['shot']
 old=t['note'];act=detail(n,t)
 key=r['shot'];state=r['view'];gid=f'M{n:03}';home=F/gid;up=home/'upload';up.mkdir(parents=True,exist_ok=True)
 img=L/'views'/(key+'.png')
 assets=[];tags={};count=collections.Counter()
 def add(obj):
  f=copy.deepcopy(obj);path=Path(f['path']);name=f['name'];kind=f['kind'];count[kind]+=1
  assert f['sha256']==sha(path)
  tag='@'+('图片' if kind=='image'else'音频')+str(count[kind]);tags[name]=tag
  dst=put(path,up/('%02d_'%(len(tags))+kind+str(count[kind])+path.suffix))
  f.update(tag=tag,path=dst.as_posix(),bytes=dst.stat().st_size)
  assets.append({k:v for k,v in f.items()if k in ('path','name','tag','role','sha256','width','height','kind','bytes','duration')})
 add(dict(name=key.upper()+' 位置图',kind='image',path=str(img),role='机位位置图 · 只取空间位置、前后遮挡和接触面，不参考颜色或姿态',sha256=r['imageSha256'],width=1280,height=720))
 names=refs(n)
 for name in names:add(catalog[name])
 assert count['image']<=9
 who='暖黄色长块表示卧床的李大娘。' if n==50 else '蓝块表示李逍遥，棕色小方块是右胯包，细长深色条是左腰佩刀。' if n not in (3,43,46,78,79,80,81)else ''
 if n==1:who=who.replace('左腰佩刀','右手尚未收回的刀')
 env='仙灵岛，雨后薄雾，漫射天光。绿叶固定，铜褐色厚叶可移动，立柱和堤岸为灰色。' if 3<=n<92 and n!=50 else '雨后林道。' if n<3 else '回忆中客栈的病榻。'if n==50 else '雨后桃林与石径。'
 if '石武士 · 同一尺寸' in names:env+='深灰体是石武士，完整时高3.25米，少年站直高1.78米，六尊同一尺度。'
 if '破天锤' in names or '断裂的破天锤' in names:env+='红块为锤头，短棕条为锤柄。'
 prefix='写实古装电影，16:9，独立单镜。@图片1 为本镜位置图，只取机位、相对位置、遮挡与支撑。'+who+env+'体块颜色只区分身份。实拍材质、光线和自然的手脚动作由表演决定，不出现示意体块或图解。'
 if names:prefix+='\n'+'，'.join(k+tags[k]for k in names)+'。造型图只取外观，景图只取美术，音频只定声线。'
 c=r['contacts'];changes={}
 for k,v in c.items():
  if k in prev and prev[k]!=v:
   changes[k]=r['event'] or act
  prev[k]=v
 pos=f"{r['size']}，{r['lens']}mm，{angle(r)}。"+special.get(n,'位置在'+state['support'])
 event=r['event'].rstrip('。')
 line='@图片1 '+pos+'。'+(event+'。' if event and event not in act and event not in pos else '')+act
 for txt in changes.values():
  assert txt in line,(n,txt)
 suffix=('只说本镜引号里的台词一次，沿用定稿声线，同期收声。'if '李逍遥 · 声线'in names else '无口播和新增对白。')+'保留现场环境声，音乐和回忆声另混。画面无字幕或水印。'
 prompt=home/'prompt.txt';prompt.write_bytes(('\n'.join([prefix,line,suffix])).encode())
 stage=dict(view='@图片1',positions=pos,contacts=c,changes=changes,camera=r['camera'],key=key)
 groups.append(dict(id=gid,title=t['title'],prefix=prefix,suffix=suffix,seconds=max(4,math.ceil(t['end']-t['t']-.00001)),shots=[dict(item=n,staging=stage,text=line)],inputs=assets,promptPath=prompt.as_posix(),promptSha256=sha(prompt),space=dict(place='仙灵岛水阵摄影棚116',layout=layout.as_posix(),sha256=cal['layoutSha256'],mode='image',purpose='camera-view',calibration=calfile.as_posix(),calibrationSha256=sha(calfile))))
 items.append(dict(chapter=t['chapter'],shot=t['shot'],key=key,title=t['title'],image=assets[0]['path'],t=t['t'],end=t['end'],detail=act,note=pos,badge=f"{gid} · {r['size']} · {r['lens']} mm",flag='pending',subtitle=''))
 cw.writerow([n,key,round(t['t'],3),t['title'],r['size'],r['lens'],r['az'],r['tilt'],*r['eye'],*r['target'],state['support'],act])
out.close()
navigation=[dict(label='看无标注位置图',href='/episode-preview?path='+V.as_posix()+'&audio=1&view=seedance'),dict(label='对照原样片',href='/episode-preview?path='+P.as_posix()),d['navigation'][2]]
for board in [True,False]:
 seq=copy.deepcopy(items)
 if board:media=F/'mix.m4a'
 else:
  ident=sha(F/'camera.mp4')[:12];media=put(F/'camera.mp4',V/('camera_'+ident+'.mp4'))
  for j,it in enumerate(seq,1):it.update(image=card(j).as_posix(),referenceUse='review-only')
 info=dict(version=3,part='ep03',lang='zh',title='第 3 集 · 荷叶水阵 · '+('95 张位置原图' if board else '95 镜机位与俯视图'),tagline='空间专项 · 沿用 3 分 26 秒样片原声 · 点击「Seedance 镜头与参考」看本镜位置原图和拟用资料。未提交。',duration=d['duration'],items=seq,chapters=d['chapters'],sha256=sha(media),editVersion=sha(media)[:12],navigation=navigation,images=[dict(path=(V/'atlas.png').as_posix(),caption='荷叶水阵总图 · 只供审看')],seedance=dict(model='Seedance 2.5',format='16:9 · 720p · 逐镜独立',cutSha256=sha(media),groups=groups))
 if board:info.update(audio=media.as_posix(),cues=[])
 else:info.update(video=media.as_posix())
 dump(V/('audio_preview.json' if board else 'preview.json'),info)
print(len(items),sum(g['seconds']for g in groups),sum(len(g['inputs']) for g in groups),ident)
