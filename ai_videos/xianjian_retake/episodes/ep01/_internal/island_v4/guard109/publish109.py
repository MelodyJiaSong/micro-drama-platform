from base109 import *
import copy,cv2
from tools import preview_handoff
d=copy.deepcopy(orig)
out.mkdir(exist_ok=True)
movie=W/'review.mp4';h=sha(movie);version=h[:12]
mp=out/('forest_'+version+'.mp4');shutil.copy2(movie,mp)
fr=out/'_internal'/version;fr.mkdir(exist_ok=True,parents=True)
d.update(video=rel(mp),sha256=h,editVersion=version,duration=2381/24,title='第 3 集 · 登岛与林战 · 迎风反击',tagline='审看版 109 · 前九组沿用正片，最后两组用 Blender 预演 · 未出新片')
d['navigation']=[dict(label='实机 · 格挡与暴击',href='/episode-preview?path='+rel(game)),dict(label='上版 · 对照小妖位置',href='/episode-preview?path='+rel(pre/'ep03_grove_native108')+'&scene=s32&shot=st5')]
d['notes']=[dict(title='这次看三处',items=['01:05　树根边和路中两只小妖在同一全景。看清树边那只起跳、越过少年、落到身后。','01:28　横刀正面接风。预览里的风柱只帮助判断时机，待上传的白模不含风效。','01:34　沿用原片同期喊声试听。新镜头要求现场喊出「拼了！」，再冲上前跳劈。']),dict(title='镜头与参考',items=['G01–09 展示已拍的原提示词与原件。G07 删掉造成位置误读的短近景，按新剪辑显示进度。','只准备重拍 G10 和 G11。参考片只交代站位、方向、接触与大姿势，手脚细节、风效交给 Seedance。未提交。'])]
d['seedance']['cutSha256']=h
items=d['items']
for j,title,detail in [(32,'两只都在前面','切至林道另一端。两只小妖都在少年前方，树根和路面各一只。'),(33,'两头封路','沿用同一个全景。路中小妖牵住少年的注意，树根边那只压低准备起扑。'),(34,'从头顶越过','树根那只从左侧扑出，少年跨步低头。它越过肩头后落在画面右后方。'),(35,'回身追空','他转身迎路中的小妖，一刀挥空。刚越过去的那只还在远处。')]:
 items[j-1].update(title=f'镜头 {j} · {title}',note=detail,detail=detail)
edges=[0,44,79,132,168,185,203,210,264]
beats=[
('风柱压来','接上一镜，右侧大妖压低叶冠，立刻卷出有形的竖直龙卷，顶端张开，底端卷起泥水。风柱迅速从画右向左逼近。中全景，两端同框。'),
('正面硬接','少年左臂抵住持刀的右前臂，横刀护胸，双脚前后撑住。第 2.70 秒风柱正面撞上刀身，刀背震向胸口，鞋底在泥里向后犁出两道痕。人始终在风路正中。'),
('险些跪倒','风又重压一次。他膝盖快撑不住，咬牙重新顶住，刀身震颤。风柱在他面前散开，衣带和落叶渐渐落下。他脚下仍是原来的路。'),
('拼了！','风落，少年喘一口气，目光锁住画右大妖。切同侧中近景，他俯身压低刀，约第 6.5 秒当场开口短促喊出「拼了！」，尾音一落就蹬地。'),
('抢步蓄力','接上句喊声结束的瞬间。少年在左、大妖在右，相隔数步。少年从刚才的苦撑转为主动，俯身抢步加速，最后一步深屈膝，双手合握刀柄，蹬地起跳。'),
('腾空举刀','保持全身和大妖同框，不切镜。少年双脚清楚离地，向前跃过空隙，刀举过头顶，随身体下落奋力劈向叶冠前缘。动作一气呵成，不悬停。'),
('重劈落地','刀锋在下落末段劈中大妖前侧，叶片震开，大妖这时才被砍退。少年双脚落地，屈膝压低，刀随身体向下收住。只中一刀。'),
('大妖倒地','接同一落点。大妖向画右翻倒，藤鞭软落。少年稳住身体，仍朝右持刀戒备，看清叶冠不再动，喘息收尾。')]
for u,(title,note) in enumerate(beats):
 items[43+u].update(title=f'镜头 {44+u} · {title}',note=note,detail=note,subtitle='拼了！' if u==3 else '',t=(2117+edges[u])/24,end=(2117+edges[u+1])/24,badge=('G10'if u<4 else 'G11')+' · Blender 预演')
common='\n@视频1 仅指示站位、距离、大姿态、刀向和接触节奏。白色为青年，深绿为大妖，地面两团浅绿是原来倒地的两只小妖。真人步幅、屈膝、脚掌着地、手腕、手指握刀、腰腹发力和面部细节由你自然设计。忽略几何体外观和滑移。镜头始终在动作轴同一侧，青年从画左看向右，保持同一把实物长刀。'
for n,g in enumerate(d['seedance']['groups'],1):
 key=g['id']
 if n<10:
  g['title']='已拍 · '+g['title']
  continue
 path=fr/'seedance'/key;upload=path/'upload';upload.mkdir(parents=True,exist_ok=True)
 g.pop('sourcePrompt',None)
 g['prefix']=g['prefix'].split('\n')[0].replace('凭本能挡、闪、砍','凭本能防守、砍击')+common
 if n==10:
  g.update(title='待审 · 迎风硬挡',seconds=7)
  g['prefix']+='\n风咒的形状、光影与环境作用由你完成，白模特意不画风。湿叶、泥水、衣料、头发受风方向一致。青年始终正面承受风压，不侧闪、不绕开、不施法，不出现光盾。@音频1 仅取青年音色，使用自然普通话，不复述样音。'
  g['suffix']='青年仅在风停后喊指定的一句，现场原声，口型同步，嘴部无遮挡。风声让位于人声。保留呼吸、刀响和环境声，无配乐、旁白、字幕或水印。'
 else:
  g.update(title='待审 · 跃起重劈',seconds=4)
  g['prefix']+='\n风咒已结束。正常速度实拍感，跃起、劈中和落地保持同一全身机位，腾空有重量，落地后才切近。'
  g['suffix']='只收脚步、衣料、破风、劈中叶甲的闷响和呼吸。上一镜喊声已经结束，本镜无对白，无重复喊声、配乐、旁白、字幕或水印。'
 for s in g['shots']:
  j=s['item']-44;r=0 if n==10 else 168
  s['text']=f"镜头 {44+j}（组内 {(edges[j]-r)/24:.2f}–{(edges[j+1]-r)/24:.2f} 秒）"+beats[j][1]
 for a in g['inputs']:
  src=Path(a['path']);p=upload/src.name
  if a['kind']=='video':
   src=W/(key+'.mp4')
   a.update(name='迎风格挡 · 无风效'if n==10 else '冲步跃劈 · 全身',role='只看大姿势、位置、时机和刀向。手脚细节由模型表演。',source=rel(src),seconds=g['seconds'],sha256=sha(src),bytes=src.stat().st_size)
  assert sha(src)==a['sha256']
  shutil.copyfile(src,p);a['path']=rel(p)
 txt=path/'prompt.txt'
 txt.write_bytes('\n'.join([g['prefix'],*(s['text']for s in g['shots']),g['suffix']]).encode('utf8'))
 g.update(promptPath=rel(txt),promptSha256=sha(txt))
cap=cv2.VideoCapture(str(mp))
for n,i in enumerate(items,1):
 t=round((i['t']+i['end'])*12)
 t={34:1637,45:2185,46:2206,47:2278,49:2311,50:2320}.get(n,t)
 assert i['t']*24-.01<=t<i['end']*24+.01
 cap.set(cv2.CAP_PROP_POS_FRAMES,t);ok,b=cap.read();assert ok
 p=fr/f'frame_{n:02d}.jpg';cv2.imencode('.jpg',b)[1].tofile(str(p));i.update(image=rel(p),referenceUse='review-only')
cap.release()
print(preview_handoff.check(d))
save(fr/'mix.json',rd(W/'audio.json'));save(fr/'copy.json',d);save(out/'preview.json',d)
print(version)

