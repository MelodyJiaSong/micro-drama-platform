from pathlib import Path
import json,hashlib,subprocess
w=Path(__file__).resolve().parent.relative_to(Path.cwd());out=w.parent;p=out.parent;e=p.parent
read=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))
save=lambda f,d:f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
a=read(p/'ep05_arc_v7/audio_preview.json');items=a['items']
refs={x['name']:x['path'] for i in items for r in i['referencePacks'] for x in r['images']}
for num in [30,3]:
 f=next(e.parents[1].glob(f'2_*/background/yuhang/bg{num}_*/*.png'));refs[f.stem.split('_')[1]]=f.as_posix()
places=['十里坡山径']*8+['十里坡山神庙']*10+['余杭水岸']*2+['竹篱小巷']*2+['丁家堂屋']+['柜台与门']*2+['客栈回廊','密道开启']+['二楼中客房']*9
cast=['李逍遥','醉道士','白苗使者','王小虎','香兰','李大娘','蓝巾随从','青衣随从','赵灵儿 · LY45 全身三视图','LY45 · 正脸与侧脸','蜂巢']
actors='0 - 0 - 0 A 0 0 0 1 01 01 01 - 0 0 01 0 02 02 03 03 04 - 05 06 0 0 - 089 089 089 67 089 67 089'.split()
keys=[i['chapter']+'_'+i['shot'] for i in items]
a['cues']=[c for c in a['cues'] if c['voice']!='061_2']
items[20]['subtitle']=items[20]['subtitle'].split('　')[0]
for r in items+a['chapters']+a['cues']:
 for k in ('t','end'):
  if r.get(k,0)>110:r[k]=round(r[k]-6,5)
a['duration']=191.7
import sys,math,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.visual_usage import VisualUsage
from PIL import Image
directions="""远景跟进，逍遥沿小径靠左走出村口，灯火落在身后
微距贴低，路中的草叶轻颤，露珠滚到蜂足边
近景，逍遥在路左停步，先转眼再回头，发带扫过肩
贴树根望向路中，三只巨蜂一前两后逼近，停在胸口高度
路左逍遥横迈半步，以木剑从下向上扫开扑面蜂群
俯近景，碎蜂巢落在路中，蜡屑滚停，蜂声渐远
路左逍遥蹲下，指腹拨开草叶，避开花蕊
侧跟路左的逍遥上坡，他朝右侧石缝的红花瞥一眼，脚下不停
背后远景，逍遥停在阶下偏左，抬眼找右上方的庙檐
庙门右柱下，道士倚柱抱葫芦，先笑后睁眼
从右柱旁越肩看阶下左侧的逍遥，躬身作揖，空手摊开
道士靠右柱嗅壶，斜眼看向左下，说到酸酒才皱鼻
右柱边道士站直，笑意收住，右手并指抬至胸前，逍遥在阶下等
仰拍两人之间的空处，一柄长剑悬起，剑尖向下，向右划半弧，骤停再回收
近拍阶下左侧逍遥，眼睛先追半弧，右手悄悄并指学了一遍
阶下左侧逍遥双手抱拳，认真低头，等答复
道士在右柱旁回身摆手，转过柱后，逍遥留在左前景追问
固定全景，右柱旁已经无人，逍遥在阶下朝空处找，诗声渐远，最后才念出名号
岸边逍遥停在左侧，右侧使者迎面问路，目光越过他望向村子
逍遥在左指向身后村子，右侧使者追问，听到包下时笑容一顿
小虎从右后追到逍遥身边，仰脸问，逍遥在左骤停
近拍左侧逍遥朝右竖指，回望身后再压低声音
丁家门内香兰在右侧，眼下倦色，左侧逍遥俯身听完再宽慰她
从堂内看敞开的门，右边门闩悬空，婶婶先在画外开口
婶婶在右指向门闩，逍遥在左要比剑诀，伸到一半就收回来
廊左近处逍遥探头，门前蓝巾随从转头喝止，他立即缩回
俯看床边左前方，逍遥单膝撑地掀木板，先探脚再下去
从屋内低拍左前方暗门，逍遥撑住洞沿，探头确认门口无人
床前偏右麻袋局部顶起又落下，绳头擦过地板
左侧逍遥解开袋口，右侧灵儿仰脸，认出他的一瞬松开眉头
从灵儿肩上看左侧的逍遥，他努力辨认，问话却像在问陌生人
右侧灵儿撑地要起身，左侧逍遥侧耳听门外，赶紧示意她噤声
对门中景，蓝巾在门左先踏进来，青衣在门右堵住退路
逍遥由左移至灵儿身前，并指照庙前那一式，剑离掌划半弧停在门前，随即回手
门边青衣先侧退出门，蓝巾边放狠话边跟退，两人不同时挤过门
床前双人近景，灵儿在右急着拉他，逍遥在左反问，听见仙灵岛仍一脸茫然，留住她愣住的反应""".splitlines()
movie=out/'sword.mp4';cut=sha(movie);groups=[]
plan=dict(cutSha256=cut,model='Seedance 2.5',format='16:9 · 720p',groups=groups)
data=dict(title='第 5 集 · 御剑乘风来',part='ep05',version=out.name,editVersion='v8',lang='zh',tagline='仙剑奇侠传 · EP05 · 有声分镜粗剪 v8 · 待审，未锁片',video=movie.as_posix(),duration=191.7,sha256=cut,items=items,chapters=a['chapters'],cues=a['cues'],navigation=a['navigation'],seedance=plan,notes=[dict(title='审看说明',items=['沿用 v7 分镜与试听混音，小虎问完直接接逍遥噤声。','庙前教剑和客栈退敌的连续动作见镜头提示，画面为静帧。声线、音乐与拟音待定，未做独立审查。'])])
for c in a['chapters']:c['t']=round(c['t']*30)/30
for j,i in enumerate(items):
 n=j+1;key=keys[j];site=places[j];gid=f'G{n:02}';d=w/f'set{list(dict.fromkeys(places)).index(site)}';folder=w/gid;u=folder/'upload';u.mkdir(exist_ok=True,parents=True)
 m=read(d/'camera.json');row=next(x for x in m['shots'] if x['index']==n)
 for k in ('referencePacks','speakers','source','flag','frames'):i.pop(k,None)
 i.update(key=key,t=round(i['t']*30)/30,end=round(i['end']*30)/30,referenceUse='preview-only',original=i['image'],image=(w/f'board{j}.png').as_posix(),badge=gid+' · 分镜')
 inputs=[];local=[]
 def ref(f,tag,name,role):
  with Image.open(f) as im:width,height=im.size
  return dict(tag=tag,path=f.as_posix(),name=name,role=role,kind='image',sha256=sha(f),bytes=f.stat().st_size,width=width,height=height)
 for z,name in enumerate([site]+[cast[int(k,16)] for k in actors[j] if k!='-'],1):
  f=Path(refs[name]);dest=u/(str(z)+f.suffix)
  if not dest.exists():shutil.copyfile(f,dest)
  assert sha(dest)==sha(f)
  purpose='plate' if z==1 else 'prop' if name=='蜂巢' else 'identity'
  role={'plate':'场景外观，只取建筑、地貌及材质，忽略原图人物','prop':'蜂巢蜡壳与巢孔形状','identity':'人物定妆，保持五官、发式与衣着'}[purpose]
  inputs.append(dict(ref(dest,f'@图片{z}',name,role),purpose=purpose,referenceUse='generation-reference'))
 local=[ref(d/(key+'_bg.png'),'本地空景',site,'场景主图，仅校准'),ref(d/(key+'.png'),'本地机位',key,'机位位置图，仅校准')]
 master=dict(tag='本地空景',layoutSha256=m['layoutSha256'],view=key,views={r['camera']:r['backgroundSha256'] for r in m['shots']},anchors=m['anchors'],wide=m['wide'])
 space=dict(place=site,mode='image',purpose='camera-view',calibration=(d/'camera.json').as_posix(),calibrationSha256=sha(d/'camera.json'),layout=(d/'set.blend').as_posix(),sha256=m['layoutSha256'],master=master,localReferences=local)
 stage=dict(view='本地机位',key=key,camera=key,positions=directions[j],contacts=row['contacts'])
 light='月夜冷光' if n<=6 else '破晓微光' if n<=9 else '清晨自然光'
 prefix='写实古装仙侠，横屏单镜头，'+light+'。'+'。'.join(f["tag"]+' '+f["name"]+'，'+f["role"] for f in inputs)+'。'
 line=directions[j]+'。'+('按说话顺序自然对口型：'+i['subtitle'] if i['subtitle'] else '无对白。')
 suffix='保留现场环境声，不加音乐、字幕或文字。无定妆图拼版，人物不得重复，动作结尾留半拍。'
 txt=folder/'prompt.txt';txt.write_bytes(('\n'.join([prefix,line,suffix])).encode())
 groups.append(dict(id=gid,title=i['title'],seconds=max(4,math.ceil(i['end']-i['t']-.0001)),prefix=prefix,suffix=suffix,shots=[dict(item=n,text=line,staging=stage)],inputs=inputs,promptPath=txt.as_posix(),promptSha256=sha(txt),space=space))
target=out/'preview.json'
usage=VisualUsage(Path.cwd(),target.resolve(),data)
plan['visualUsage']=usage.files
for g,f in usage.uploads:usage.files[f['path']].update(referenceUse='generation-reference',purpose=f['purpose'])
save(target,data)

