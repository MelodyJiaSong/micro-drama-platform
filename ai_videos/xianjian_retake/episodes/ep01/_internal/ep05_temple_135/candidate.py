"""Compile the native preview and corresponding single-shot Seedance inputs.
The preview is allowed to reference candidates. No change to the shooting registry, acceptance or authorization here.
"""
from film import *
from direction import *
from functools import lru_cache
from tools import seedance_schema as ss,preview_handoff as ph
from tools.visual_usage import VisualUsage
from tools.asset_registry import check_pointers
from tools.seedance_audit import checks,ERRORS
from tools.scene_assets import Marker,action_type
STAGES={s['instance']:s for s in get(Z/'sources.json')['stage']}
SPACE={k:get(Z/f'survey/m11/{k}/measured.json')for k in STAGES}
RECORDS=get(A/'live.json')['rows']
R0,ASSETS,PACKAGES=reg()
PERFORMER={C1:'李逍遥 X48B',C6:'醉道士 J43',C36:'白苗使者'}
BIND={
 '酒葫芦':'只取葫芦上小下大、褐色旧皮、细绳与掌心的比例。左手所持和左腰所挂是同一只。',
 '铁剑':'只取直身双刃、短护手、握柄和尖端的比例。分剑同形，空手起式，无剑鞘。',
 '木头剑':'只取旧实木的端面、圆钝剑尖、剑格和手柄。全程木纹可见。'}
CONFIG={3:'只按四只蜂的先后、落差和进退方向拍摄。蜂翅透明，拒绝灰色几何外形。',4:'取撤步、稳足、双手抬木剑的力度和节拍。手球只是接触点，补足真人手掌。',12:'取道人跨石沿的落脚、左手持壶、右手示意和少年退步。以真实人体、手指与服装完成。',13:'整段三十秒连续取用。同一镜头的摄影机、两人重心、手球接触与剑的数量、朝向和落点逐帧随动。真人面貌服装依整卡。',17:'只取少年在空坪的站位、转头和呼吸幅度。远处的声音没有画内人物。'}
ANCHORS={'hill':['镇口','岔口老树','路边露草','龙涎草','止血草','过山脊'],'temple':['东门柱','门楣','前檐枋','外门线','门前草地','下山口','使者来处']}
PLACE={'hill':'十里坡山径','temple':'山神庙与前坪'}
VOICE={C1:'青年男声，发音松快，气息清亮',C6:'成年男声，笑音里略带沙，收声有力',C36:'年轻女声，清楚利落，问话有礼'}
@lru_cache(None)
def digest(path):
 return sha(path)
def check_file(p,h):
 assert p.is_file() and p.stat().st_size>0 and digest(p)==h,p
def make_inputs(i,doc):
 cut=CUT[i];key=KEYS[i];d=DIRECTION[i];inp=[];cnt=collections.Counter()
 target=PARTIAL/key;floor=doc['site'];label=PLACE[floor] if i<18 else '庙东隘口'
 def add(slot,role,use,name=None,filename=None,uid=None):
  kind='audio'if slot=='voice'else 'video'if slot=='motion'else 'image'
  if uid:
   asset=ASSETS[uid];version=asset['version']
   p=Path(asset['path']);check_file(p,asset['sha256'])
   assert asset['kind']==kind and asset.get('slot')==slot and asset['status']=='current'
   assert asset.get('character')==name
  else:
   p=Path(filename)
   # local UUID keyed to these actual candidate bytes only. Not a current registry pointer.
   uid=f'slt135_{key}_{slot}';version='v2-'+digest(p)[:10]
  cnt[kind]+=1
  item=dict(asset=uid,assetVersion=version,slot=slot,character=name,kind=kind,tag=f'@{ss.KINDS[kind]}{cnt[kind]}',role=role,usage=use,
   purpose=ss.PURPOSE[slot],referenceUse='generation-reference',path=p.as_posix(),name=p.name,sha256=digest(p),bytes=p.stat().st_size)
  if slot=='card':item['emotions']=['开心','悲伤','愤怒']
  inp.append(item)
 plate=doc['plate'];check_file(Path(plate['path']),plate['sha256'])
 assert plate['requestId'] and plate['sha256']==RECORDS[key]['receipt']['sha256']
 add('plate',f'场景主图 · {label} · '+doc['focus'],'取本镜真实地形、材质和景深。保留'+doc['focus']+'的轮廓，以指定时刻的光照拍人。',filename=plate['path'])
 add('overhead',f'机位俯视图 · {label}','只取前后关系。白色机位扇面面向表演区，绿方是固定物。色块、扇线、网点均不入画。',filename=target/'overhead.png')
 add('blocking',f'带景位置图 · {label}','只取可见标记与场景的位置关系，画外站位看俯视图。去掉全部标记，勿照搬空镜。',filename=target/'blocking.jpg')
 for actor in d['actors']:
  p=PACKAGES[PACK[actor]]
  add('card','人物整卡 · '+PERFORMER[actor],actor+'只有一人，顺序为开心、悲伤、愤怒。取同一人的脸、发型、衣着和比例，不要拼版。',actor,uid=p['card']['id'])
 for obj in PROPLIST.get(i,[]):
  add('prop','道具 · '+obj,BIND[obj],uid=PROPS[obj])
 if i in MOVES:
  rec=MotionRecord.model_validate(get(target/'unity.json'))
  assert rec.instance==floor and rec.outputSha256==digest(motion(i))and rec.durationMs==cut['generate']*1000
  assert rec.camera.model_dump()==doc['camera'] and rec.blender.sha256==STAGES[floor]['blender']['sha256']
  add('motion',f"无声白模视频 · {cut['generate']} 秒 · 24 fps",CONFIG[i],filename=motion(i))
 for speaker in dict.fromkeys(x['actor']for x in cut['dialogue']):
  voice=PACKAGES[PACK[speaker]]['voice']
  add('voice','人物声样 · '+speaker,VOICE[speaker]+'。只取音色与语气，台词按本镜，声样内容不复述。',speaker,uid=voice['id'])
 return inp
def text_line(cue):
 return dict(speaker=cue['actor'],delivery=MANNER[cue['track']],**{k:cue[k]for k in ['startMs','endMs','words','voiceOver']})
def shot(i,item,folder):
 cut=CUT[i];key=KEYS[i];d=DIRECTION[i]
 s=key.removeprefix('ep05_');target=PARTIAL/key
 doc=get(target/'survey.json');site=doc['site'];stage=STAGES[site]
 check_file(Path(stage['layout']['path']),stage['layout']['sha256'])
 check_file(Path(stage['blender']['path']),stage['blender']['sha256'])
 check_file(Path(doc['survey']['projection']['path']),doc['survey']['projection']['sha256'])
 markers={m['subject']:m for m in doc['picks']}
 for m in doc['markers']:Marker.model_validate(m)
 refs=make_inputs(i,doc);cam=doc['camera']
 act=[dict(name=n,marker=markers[n]['marker'],appearance=LOOK[n],performance=direction)for n,direction in d['actors'].items()]
 people=list(dict.fromkeys([*d['actors'],*(cue['actor']for cue in cut['dialogue'])]))
 packages={n:PACK[n] for n in people}
 for n,code in packages.items():
  assert PACKAGES[code]['status']=='current'and PACKAGES[code]['character']==n
 positions=d['marks']+''.join(d['change'].values())
 beats=[];tick=0
 for period,mov,actn in d['beats']:
  beats.append(dict(startMs=tick,endMs=period,movement=mov,action=actn));tick=period
 assert tick==cut['generate']*1000
 spec_shot=dict(key=s,positionReference='@图片3',actors=act,scene=d['scene'],frameZero=d['start'],positions=positions,beats=beats,
   camera=f"全画幅 {cam['lensMm']} 毫米。"+d['camera'],light=d['light'],sound=d['sound'],dialogue=[text_line(c)for c in cut['dialogue']],endFrame=d['end'])
 spec=dict(id=key,mode='scene',seconds=cut['generate'],ratio='16:9',shots=[spec_shot],
    style='真人古装武侠电影。自然皮肤和织物，远山有水汽。动作受力准确，保留现场风声和人物呼吸。',
    negatives=['字幕水印','界面','定位色标','白模外观','额外人物','多肢畸手','换装换脸','镜像换手','闪切',*d['ban']],
    requirements='一镜到底，连续三十秒，仅一条摄影机轨迹。严格先后顺序，绝无转场或暗切。所有剑尖、握点和人物动线按无声视频，音效依实际接触。' if i==IDX else '一次连续拍摄，人物、物件和光源保持连续。对白只按原文，不添加解说。')
 obj=ss.Prompt.model_validate(spec);uploads=ss.Uploads.model_validate(dict(inputs=refs))
 ss.validate_pair(obj,uploads)
 prefix,bodies,suffix=ss.render(obj,uploads)
 script='\n'.join([prefix,*bodies,suffix]);data=script.encode('utf8')
 p=folder/'_internal/prompts'/(key+'.txt');p.parent.mkdir(exist_ok=True,parents=True)
 p.write_bytes(data)
 if action_type(script)!='普通'and i not in MOVES:print('Check action',key,action_type(script))
 layout=stage['blender']
 group_space=dict(place=site,mode='image',layout=layout['path'],sha256=layout['sha256'],
   master=dict(view=key,tag=refs[0]['tag'],anchors=ANCHORS[site],layoutSha256=layout['sha256'],views={
      k:d0['receipt']['sha256']for k,d0 in RECORDS.items() if d0['instance']==site}))
 audit=target/'audit.png'
 bound=dict(item=item,text=bodies[0],part='ep05',characterPackages=packages,
    inputViews={k:refs[j]['sha256']for j,k in enumerate(['plate','camera','figures'])},
    overhead=dict(path=audit.as_posix(),name=audit.name,kind='image',role='俯视与机位测量 · 仅本地审看',tag='俯视核对',referenceUse='preview-only',bytes=audit.stat().st_size,sha256=digest(audit)),
    staging=dict(key=s,camera=cam['name'],view='@图片3',positions=positions,contacts=d['support'],changes=d['change']))
 g=dict(id=key,title=d['title'],seconds=tick//1000,promptSpec=spec,inputs=refs,shots=[bound],prefix=prefix,suffix=suffix,promptPath=p.as_posix(),promptSha256=digest(p),space=group_space)
 ss.BoundGroup.model_validate(g)
 return g
def plan(indices,folder,source):
 groups=[shot(i,n+1,folder) for n,i in enumerate(indices)]
 data=dict(model='Seedance 2.5',schemaVersion='seedance-inputs/v1',format='16:9 · 720p',cutSha256=digest(source),visualUsage={},groups=groups)
 ss.require_compiled(data)
 return data
