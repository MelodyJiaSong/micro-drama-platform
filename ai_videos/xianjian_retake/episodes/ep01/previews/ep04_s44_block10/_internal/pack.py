from pathlib import Path
import sys,hashlib,json,shutil,math
sys.path.insert(0,str(Path.cwd()))
from tools.visual_usage import VisualUsage
b=Path(__file__).relative_to(Path.cwd()).parent;a=b.parent;e=b.parents[2];art=e.parents[1]/'2_世界观人设'
def read(p):return json.loads(p.read_bytes())
def save(p,d):p.write_bytes((json.dumps(d,indent=2,ensure_ascii=False)+'\n').encode())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
v=b/'hall10.mp4';layout=b/'hall.blend'
old=read(e/'previews/ep04_promise09/preview.json')
items=old['items'][:8]
lines=[
'正面全景，青铜炉和烛台居后。右侧的姥姥迈三步踩过毯边金线，转身封住出口。逍遥收步，灵儿先扭头望去。到问话前一瞬停住。',
'姥姥胸像，目光越过灵儿钉住画外左侧的逍遥，抬手喝问，手落下才等回答。',
'双人中景，灵儿在前，逍遥在后。灵儿向右抢答，伸手挡住逍遥。说到不是坏人时手势放缓，他想开口又忍住。',
'姥姥面部近景，目光从逍遥移到灵儿，语气转低。微抬下巴，问到坏人二字时收紧眉心。',
'灵儿侧面近景，望向画外右侧。先依着师父的教诲慢慢解释，再急切说出救婶婶的缘由，最后看向姥姥等回应。',
'姥姥在画面右侧，留出左边视线空间。提起师父时手慢慢放下，想起托付，眼底由怒转忧。第二句略有停顿，最后等她回答。',
'逍遥中景，双手抬至胸前低身行礼，先替灵儿求情，后半句抬眼看向画外右侧的姥姥，仍保持欠身。',
'回到稍高的三人全景。逍遥缓慢直身，灵儿仍护在中间。姥姥指出破阵的后患，末句抬臂示意门口，两人都停住。']
names={1:'李逍遥',34:'赵灵儿',35:'姥姥'}
cast=[[1,34,35],[35],[34,1],[35],[34],[35],[1],[1,34,35]]
speakers=[None,35,34,35,34,35,1,35]
bg=art/'background/xianling/palace_v3/palacereverse/palacereverse.png'
wide={'camera':'总览','path':(b/'wide.jpg').as_posix(),'sha256':sha(b/'wide.jpg')}
anchors=['供案','铜炉','朱毯','立柱','门墙','造像']
views={f'ST{n}':sha(b/f'bg{n}.jpg') for n in range(1,9)}
cams=read(b/'cams.json');rows=[];groups=[]
cal=b/'calibration.json';appear=b/'appearance.json'
save(appear,{i['key']:dict(tag='@图片1',path=bg.as_posix(),sha256=sha(bg)) for i in items})
contacts={k:'前殿地面' for k in names.values()}
before='右侧来人尚未到毯边，青年与少女停步'
for n,i in enumerate(items,1):
 i.pop('frames',None);i['image']=(b/f'test{n}.jpg').as_posix();i['detail']=lines[n-1]
 gid='S44-ST'+str(n);folder=b/gid;upload=folder/'upload';upload.mkdir(exist_ok=True,parents=True)
 refs=[]
 def add(src,kind,tag,role,purpose=None):
  target=upload/(str(len(refs)+1).zfill(2)+'_'+src.name);shutil.copyfile(src,target)
  d=dict(path=target.as_posix(),tag=tag,role=role,kind=kind,name=target.name,bytes=target.stat().st_size,sha256=sha(target))
  if purpose:d.update(referenceUse='generation-reference',purpose=purpose)
  refs.append(d)
 add(bg,'image','@图片1','场景外观 · 前殿三尊造像、烛台、朱毯和青石墙','plate')
 prefix='写实古装武侠电影，水月宫前殿内。@图片1 只取青石殿堂、朱毯、铜炉、三尊造像和暖烛冷光，景别按本镜指示。'
 for m,k in enumerate(cast[n-1],2):
  tag=f'@图片{m}';add(next((art/'characters').glob(f'c{k}_*/views/*_views.png')),'image',tag,names[k]+' · 脸、发型与衣着','identity')
  prefix+=tag+' 是'+names[k]+'的同一人三视图，只出现一人。'
 speaker=speakers[n-1]
 if speaker:
  add(next((art/'characters').glob(f'c{speaker}_*/views/*_audio.mp3')),'audio','@音频1',names[speaker]+' · 只取音色，不复述样句')
  prefix+='@音频1 只取'+names[speaker]+'的声线，忽略样句和背景声。'
 pos=['面向供案，逍遥在毯左，灵儿居中，姥姥从右边截住他们。','只拍毯右的姥姥，脸朝画左。','灵儿居中偏右，逍遥落后一步在左，姥姥在画外右方。','只拍右侧姥姥，灵儿在她左前方画外。','只拍毯中的灵儿，姥姥在画外右侧。','只拍毯右的姥姥，左前方是画外的灵儿。','只拍毯左的逍遥，朝向画外右侧，双手完整入镜。','逍遥仍在毯左，灵儿在中间，姥姥在右侧挡住去路。'][n-1]
 span=i['end']-i['t'];text=pos+lines[n-1]+(f'起镜即说普通话，约{span:.1f}秒内说完。'+i['subtitle'] if speaker else '没有人说话。')
 suffix='单一连续镜头，末尾留反应。只保留指定对白、自然脚步衣料声和殿内微弱回响。无字幕，无旁白，禁止背景音乐或配乐。'
 p=folder/'prompt.txt';p.write_bytes(('\n'.join([prefix,text,suffix])).encode())
 cam='ST'+str(n);eye,target,lens=cams[n-1]
 local=[]
 for key,tag,role in [('bg','本地空景','场景主图'),('pos','本地机位','机位位置图')]:
  f=b/f'{key}{n}.jpg';local.append(dict(tag=tag,role=role+' · 仅供本地核对',name=f.name,path=f.as_posix(),sha256=sha(f),kind='image',bytes=f.stat().st_size,referenceUse='preview-only'))
 leave=['姥姥站定毯右，灵儿居中，逍遥在左','姥姥收手等回答','灵儿抬手护住逍遥','姥姥看着灵儿','灵儿收手等回应','姥姥放下手臂','逍遥欠身请求','逍遥直身，姥姥抬手指门'][n-1]
 rows.append(dict(index=n,shot=i['key'],camera=cam,eye=eye,target=target,lens=lens,fixed=anchors,enter=before,view=lines[n-1],exit=leave,event=lines[n-1],contacts=contacts,backgroundSha256=views[cam],imageSha256=local[1]['sha256']))
 before=leave
 stage=dict(key=i['key'],camera=cam,view='本地机位',positions=pos,contacts=contacts)
 master=dict(tag='本地空景',view=cam,views=views,anchors=anchors,wide=wide,layoutSha256=sha(layout))
 space=dict(place='水月宫前殿',mode='image',purpose='camera-view',layout=layout.as_posix(),sha256=sha(layout),master=master,localReferences=local,calibration=cal.as_posix())
 groups.append(dict(id=gid,title=i['title'],prefix=prefix,shots=[dict(item=n,text=text,staging=stage)],suffix=suffix,seconds=max(4,math.ceil(span)),inputs=refs,space=space,promptPath=p.as_posix(),promptSha256=sha(p)))
save(cal,dict(layoutSha256=sha(layout),appearanceSha256=sha(appear),wide=wide,anchors=anchors,geometry=anchors,shots=rows))
for g in groups:g['space']['calibrationSha256']=sha(cal)
d=dict(title='第 4 集 · S44 小子，站住',tagline='水月宫前殿 · 三维走位预演 10 · 仅供审看，未拍摄',lang='zh',part='ep04',version=3,editVersion=sha(v)[:12],video=v.as_posix(),sha256=sha(v),duration=items[-1]['end'],chapters=old['chapters'][:1],items=items,seedance=dict(model='Seedance 2.5',format='16:9 · 720p',groups=groups,cutSha256=sha(v)),notes=[dict(title='走位与机位',items=['土黄为逍遥，浅蓝为灵儿，紫色为姥姥。只核对站位、动作、视线和剪辑，不模拟口型。','声音来自 EP04 试剪 09。白模、字幕和混音均不上传。首镜无对白，其余各镜只附说话人的独立声样。'])])
q=a/'preview.json';u=VisualUsage(Path.cwd(),q,d)
for g,r in u.uploads:
 if r['kind']=='image':u.files[r['path']].update(referenceUse='generation-reference',purpose=r['purpose'])
d['seedance']['visualUsage']=u.files;save(q,d)
print(d['editVersion'],sum(g['seconds'] for g in groups),len(u.uploads))
