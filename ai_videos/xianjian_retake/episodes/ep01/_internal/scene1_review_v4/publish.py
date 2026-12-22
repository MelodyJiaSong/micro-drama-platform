from cut import *
import copy,datetime
qc=read(cache/'qc.json')
review=read(cache/'audience.json')
movie=cache/'s1_v4.mp4';digest=sha(movie)
assert qc['sha']==digest and qc['reviewed_sha']==review['sha'] and qc['reviewed_decoded_identical']
assert not qc['decode_issues'] and len(qc['rejected_invalid_variants'])==6
thumbs=pkg/'frames';thumbs.mkdir(exist_ok=True,parents=True)
items=copy.deepcopy(cue)
duration=round(total/fps,6)
navtitle='S1 · 木头剑 · 追逐版预览 v4'
dest=release/movie.name
assert not dest.exists() or sha(dest)==digest
shutil.copy2(movie,dest)
assert sha(dest)==digest
for name in ['qc.json','qc.log','mix.json','zh.srt','audience.json']:
 shutil.copy2(cache/name,pkg/name)
shutil.copy2(cache/'prior/audience.json',pkg/'audience_first.json')
def expand(i):
 m=items[i];a=m['t'];b=cue[i+1]['t'] if i+1<len(items) else duration
 assert b>a
 ss='　'.join(t for l,r,t in subs if a<=l+.2*(r-l)<b)
 thumb=thumbs/(m['shot']+'.webp')
 frac={'st7':.84,'st25':.72,'st30':.26,'st31':.21,'st35':.68,'st36':.8,'st21':.33}.get(m['shot'],.44)
 ff('-ss',round(a+(b-a)*frac,4),'-i',movie,'-map','0:v:0','-frames:v','1','-vf','scale=480:270:flags=lanczos','-quality','88',thumb)
 assert thumb.stat().st_size>1300
 static=m.pop('kind')=='board'
 badge='审看图' if static else '动态画面'
 m.update(end=b,badge=f'{badge} · {b-a:.2f} 秒',image=rel(thumb),subtitle=ss,note=m['detail']+('　这张图只供审看，不用作生成参考。' if static else ''))
with ThreadPoolExecutor(3) as ex:list(ex.map(expand,range(len(items))))
changes={
 'st26':'从云雾背后露出紫袖和施术者，手掌推出紫光，向逍遥身后追去。与前一镜山形、云层和逆光相接。',
 'st27':'反打，飞行速度不减。眼角先感到紫光，笑意收住，回头找来路。让神态从得意自然过渡到惊觉。',
 'st28':'远景同时交代追击的来向、山壁与洞口。紫光击碎他原来航线旁的岩石，他低身偏转飞剑，朝洞口抢过去。',
 'st29':'跟住背影穿入洞口。光从身后收窄到一点，湿岩反射紫光，飞剑继续靠惯性向前。',
 'st30':'沿剑尖视线看去，过弯才看见前方突然逼近的石壁。给逍遥察觉危险、来不及收势的反应。',
 'st31':'剑尖撞入岩缝时先溅火花，再是金属震颤。红柄留在外面，剑刃停住，不从岩缝弹脱。',
 'st32':'同一撞击的侧面，靴底离开剑脊，身体仍向前上方冲，收势不及，向下方石台跌落。',
 'st25':'停在岩缝里的红柄始终高于逍遥的手。他抓了个空，追来的紫袖遮住视线，喊声先入，接卧房。',
 'st7':'仍在地上仰头，床头柜旁立着木剑。婶婶握着锅铲，随着责问压低手腕。',
 'st33':'局部看手掌压实床沿，另一手按膝，重心由地面移到脚下。木剑保持原位，锅铲垂在婶婶身侧。',
 'st35':'跟着肩膀上移，逍遥从躬着腰到站稳，先看向婶婶，再等她的反应。',
 'st36':'两人站在床边，婶婶说到木工师傅时瞥一眼柜边，逍遥顺着她的视线看。保持手中锅铲和柜边木剑分离。',
 'st34':'沿视线切柜边斜靠的木剑，清楚交代木纹和粗钝的木剑格。木剑在这一段没有被拿起。',
 'st8':'接婶婶数落他时用空着的手掸掉他肩上的木屑。与上一双人镜保持同侧，锅铲在另一只手，木剑仍靠柜。',
 'st21':'他把先前看见的木楔推回床脚。正式补拍时同一视角留到木楔卡稳、床脚不再晃动。'}
draft=[]
for c,m in zip(cue,items):
 draft.append(dict(shot=m['shot'],start=m['t'],end=m['end'],title=m['title'],dialogue=m['subtitle'],direction=changes.get(m['shot'],m['detail']),preview_frame=m['image'],kind=c['kind'],reference_use='review_only',generation_references=[]))
save(pkg/'board.json',dict(scope='ep01/s1',sha256=digest,status='preview_only',shots=draft))
plan=dict(fps=fps,duration=duration,edits=edl,marks=items,subs=subs,sources={k:dict(file=rel(inputs[k]),sha256=sha(inputs[k])) for k in sorted({x['source'] for x in edl})})
save(pkg/'edl.json',plan)
save(pkg/'delivery.json',dict(review='pending_director_review',sha256=digest,scope='ep01/s1',board=sha(pkg/'board.json'),edl=sha(pkg/'edl.json'),validation=sha(pkg/'qc.json'),prior=rel(ep/'previews/s1_cut_v8'),created=datetime.datetime.now().isoformat(timespec='seconds'),source=rel(here),seedance_submissions=0))
page=dict(title='第 1 集 · 木头剑',tagline='S1 追逐版 · 剪辑预览 v4 · 02:04 · 含 6 幅审看图',lang='zh',video=rel(dest),duration=duration,items=items,chapters=[dict(id='s1',t=0,title='S1 · 木头剑')],notes=[
 dict(title='这一版看哪里',items=['00:19 云海追击。谁在出手，逍遥为什么改道？','00:30 剑尖撞壁后，留意剑和人各自去了哪里。','00:55 床前的三个人物动作是回头、起身、掸灰。木剑一直靠在柜边。']),
 dict(title='预览素材',items=['本场混剪已有动态镜头与 6 幅新画的审看图。图片只供审看，不作为生成参考。','沿用游戏开场风声、游戏原曲和《床脚那片木楔》。对白沿用原剪辑，婶婶用 L4。']),
 dict(title='审片状态',items=['起身第一拍还有短暂停顿，换机位后人物左右关系变化略快。收尾只看见木楔推到床脚。','整集预览沿用前版。正式剪辑 v8 仍可在「5_剪辑」查看。'])],version=release.name,sha256=digest)
save(release/'preview.json',page)
print('preview',len(items),digest,flush=True)
paths=[show/'2_世界观人设/_internal'/fn for fn in ('review_navigation.json','continuity.json')]
todo=[]
for p in paths:
 data=p.read_bytes()
 doc=json.loads(data);targets=[x for x in doc['scenePreviews'] if x['id']=='s1']
 assert len(targets)==1
 target=targets[0]
 if target['path']==rel(release):continue
 assert target['path']==rel(ep/'previews/ep01_blocking_v3_s1') and target['audio']==True
 prior=target.copy()
 s=data.decode('utf8')
 start=s.index('"'+target['title']+'"',s.index('"scenePreviews"'))
 end=s.index('}',start)
 new=s[:start]+s[start:end].replace(prior['title'],navtitle).replace(prior['path'],rel(release)).replace('"audio": true','"audio": false')+s[end:]
 target.update(path=rel(release),audio=False,title=navtitle)
 assert json.loads(new)==doc
 todo.append((p,data,new,prior))
if todo:save(here/'nav_prior.json',{rel(p):dict(previous=prior,hash=hashlib.sha256(data).hexdigest()) for p,data,new,prior in todo})
for p,data,new,prior in todo:
 tmp=p.with_suffix('.scene1.tmp');tmp.write_bytes(new.encode('utf8'))
 assert p.read_bytes()==data
 tmp.replace(p)
 print('nav',p.name)

