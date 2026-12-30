"""建立 B 版独立审看候选。只组装本地原件，绝不调用生成服务。"""
import json,hashlib,shutil,math,collections
from pathlib import Path
from PIL import Image
H=Path(__file__).resolve().parent.relative_to(Path.cwd());E=H.parents[2]
V=E/'previews/ep01_inn050';R=E/'previews/ep01_inn052';D=R/'_internal';D.mkdir(exist_ok=True,parents=True)
def rd(p):return json.loads(p.read_bytes())
def write(p,d):p.write_bytes((json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def copy(src,dst):
 shutil.copyfile(src,dst)
 assert sha(Path(src))==sha(dst)
 return dst

data=rd(V/'audio_preview.json');plan=data['seedance']
catalog={x['name']:x for g in plan['groups'] for x in g['inputs'] if '位置图' not in x['name']}
bg=E/'scenes/s2/groups/g5/资料包/upload/05_image5.jpg'
with Image.open(bg) as im:
 catalog['大堂 BG6']=dict(name='大堂 BG6',path=bg.as_posix(),role='取柜台、楼梯、回廊和桌椅的造型，位置以本镜空间图为准',sha256=sha(bg),kind='image',width=im.width,height=im.height,bytes=bg.stat().st_size)
assert data['sha256']==sha(Path(data['audio']))
audio=copy(data['audio'],D/'ep01-review.wav')
layout=copy(H/'inn.blend',D/'inn.blend')
cal=rd(H/'calibration.json')
assert cal['layoutSha256']==sha(layout)
assert 'REOPEN OK 28' in (H/'reopen.log').read_text('utf-16' if (H/'reopen.log').read_bytes().startswith(b'\xff\xfe') else 'utf8')
assert len(cal['shots'])==len(data['items'])==28
oldtime=sum(g['seconds'] for g in plan['groups'])
# 保留原始混音的切点。跨切点对白只由开口镜录一次，后镜不从头重复。
names={'李逍遥':'李逍遥声样','酒剑仙':'酒剑仙声样','婶婶':'婶婶声样'}
roles=['右柱单人','走近双人','低机位收步','双人中景','酒剑仙近景','酒剑仙近景','堂内双人全景','逍遥回头','转身双人','酒剑仙近景','逍遥反应','携壶入堂','闻香','降低视线','交壶','饮尽','还壶','试倒','认错','落壶','酒剑仙近景','逍遥反应','酒剑仙近景','逍遥追问','起身','跨门槛','望向空院','院外反打']
calfile=D/'calibration.json';groups=[]
for j,(item,row) in enumerate(zip(data['items'],cal['shots']),1):
 key=item['key'];assert key==row['shot'] and row['index']==j
 if j>1:assert cal['shots'][j-2]['exit']==row['enter']
 if not row['event']:assert row['enter']==row['view']==row['exit']
 gid=f'B{j:02}';group=D/gid;up=group/'upload';up.mkdir(exist_ok=True,parents=True)
 refs=[];tags={};nums=collections.Counter()
 def add(f):
  kind=f['kind'];nums[kind]+=1;tag='@'+('图片' if kind=='image' else '音频')+str(nums[kind])
  src=Path(f['path']);assert sha(src)==f['sha256']
  dest=copy(src,up/(f'{len(refs)+1:02}_{kind}{nums[kind]}'+src.suffix))
  refs.append(dict(f,tag=tag,path=dest.as_posix()));tags[f['name']]=tag;return tag
 img=H/'views'/(key+'.png')
 assert sha(img)==row['imageSha256']
 with Image.open(img) as im:
  assert im.size==(960,540)
  pix={col:n for n,col in im.getcolors(100000)}
 colors={'c1':(83,127,180),'c6':(52,139,106),'jug':(194,138,55)}
 vis={k for k,v in colors.items() if pix.get(v,0)>500}
 assert ('c6' in vis)==(j<=26) and ('c1' in vis)==(j not in (1,5,6,10,21,23))
 assert ('jug' in vis)==(12<=j<=20 or j in (22,24,25,26,28))
 row['visible']=sorted(vis)
 row['contacts']={'c6':row['view']['support']} if j<=26 else {}
 if j<=24:
  assert row['gap_m']==0 and row['view']['elder']==[.895,0,0,1.04]
  assert 0<row['contactPx'][0]<960 and 0<row['contactPx'][1]<540
 role='机位位置图 · 只取空间、相对位置与接触物。蓝色为逍遥，绿色为酒剑仙，赭色为瓷壶。'
 add(dict(name=key+' 位置图',role=role,kind='image',path=img.as_posix(),sha256=sha(img),width=960,height=540,bytes=img.stat().st_size))
 item.update(image=refs[0]['path'])
 if 'c1' in vis:
  for name in ('李逍遥全身','李逍遥近照','店巾'):add(catalog[name])
 if 'c6' in vis:
  for name in ('酒剑仙全身','随身葫芦'):add(catalog[name])
 if 'jug' in vis:add(catalog['白瓷酒壶'])
 scene='大堂 BG6' if j==28 else '院落 BG25';add(catalog[scene])
 cues=[z for z in data['cues'] if item['t']<=z['t']<item['end']]
 prev=[z for z in data['cues'] if z['t']<item['t']<z['end']-.045]
 for z in cues:
  nm=names[z['who']]
  if nm not in tags:add(catalog[nm])
 spans=item['end']-item['t']
 secs=max(4,math.ceil(spans-.00001),*[math.ceil(z['end']-item['t']-.00001) for z in cues])
 item.update(badge=f"原片 {item['sourceFrame'][0]//1440:02d}:{item['sourceFrame'][0]/24%60:05.2f} · 取 {spans:.2f} 秒")
 mapping=[]
 if 'c1' in vis:mapping.append('蓝色占位体代表李逍遥')
 if 'c6' in vis:mapping.append('绿色占位体代表酒剑仙')
 if 'jug' in vis:mapping.append('赭色小体块代表瓷酒壶')
 prefix='真人古装电影，余杭客栈，16:9，单一连续镜头。@图片1 是本镜位置图，只取人物、物件的相对位置、遮挡与接触关系。'+'，'.join(mapping)+'。灰色几何体表示建筑和陈设。形状与颜色只作识别，成片为真人实景，手脚表演、色彩、光影自然发挥。'
 prefix+='\n'+'，'.join(name+tag for name,tag in tags.items() if tag!='@图片1')+'。角色参考只取身份与造型，道具只取形制。'
 if cues:prefix+='声音参考只取说话人的音色。'
 prefix+=('从院外朝堂内看，原右柱在画左，后方是柜台、桌椅、楼梯和回廊，不出现院子。' if j==28 else '从堂内向外拍。门槛内右侧是带石座的独立圆木柱 P1，门扇在柱外向院内敞开，铁环属于门扇。院景图只取低瓦房、晾衣架、柳树和井等地标。')
 if 'c6' in vis:prefix+='随身葫芦系在酒剑仙腰间。'
 pos=item['note'];detail=item['detail']
 if j in (1,5,6,10,21,23):
  pos='只见酒剑仙坐地靠右柱 P1，左方的逍遥在画外'
  if j in (21,23):pos+='，空壶在取景范围之外'
 if j==1:detail='先看门槛边的醉客。婶婶的声音来自画外，醉客无言。'
 if j==5:detail='酒剑仙忍住笑，说自己只想讨酒。'
 if j==14:detail='逍遥在他身边蹲下，终于动摇。'
 if j==16:detail='酒剑仙仰饮一口喝完，逍遥来不及拦。'
 if j==20:detail='逍遥气急索赔，把已盖好的空壶放到地板，之后无人再碰。'
 if j==25:
  pos='起幅酒剑仙仍坐地靠右柱 P1，逍遥在左侧，空壶留在槛内左侧'
  detail='逍遥先起身，担心被发现，回望堂内。趁他回头，酒剑仙起身离柱。位置图为本镜落幅，酒剑仙只起一次。'
 if j==26:
  pos='起幅两人已经站起，逍遥在槛内左侧，酒剑仙从右柱前跨过门槛'
  detail='画中位置是跨槛途中。酒剑仙边走边说出约定，向院内离画，逍遥转回。空壶留在门内。'
 if j==27:detail='青年循声追到门口，望着空院，听完约定的尾音再自问。酒剑仙只闻其声，已经离画。'
 if j==28:detail='逍遥听到堂内婶婶呼唤，依旧留在门槛内，身后柜台在画面左侧。只有青年一人入画。'
 if j in (15,17):detail+='位置图对应交接瞬间。'
 if j==20:detail+='位置图对应放下之后。'
 if j==2:detail='逍遥笑意收住，走向门口。'
 item.update(note=pos,detail=detail)
 text=f'@图片1　{pos}。{detail}'
 parts=[]
 if prev:parts.append('开头承接上镜'+prev[0]['who']+'的画外尾音，尾音由剪辑衔接，本镜不重说。')
 for z in cues:
  who=z['who'];talk='（画外）' if who=='婶婶' else ''
  parts.append(f"{z['t']-item['t']:.2f}秒 {who}{talk}「{z['text']}」")
 if not cues:parts.append('本镜无新增台词，人物自然反应。')
 suffix='\n'.join(parts)+'\n只说指定台词一次，听者闭口。余时保留自然反应，不加配乐、文字、图形、水印。'
 if j==26:suffix=suffix.replace('只说指定台词一次','离画后说完约定，整句只说一次')
 if not cues:suffix=suffix.replace('只说指定台词一次，听者闭口。','')
 stage=dict(view='@图片1',positions=pos,contacts=row['contacts'],camera=row['camera'],key=key)
 if j==25:stage['changes']={'c6':'起身离柱'}
 prompt=group/'prompt.txt';prompt.write_bytes(('\n'.join([prefix,text,suffix])).encode())
 groups.append(dict(id=gid,title=key.upper().replace('_',' · ')+'　'+roles[j-1],seconds=secs,prefix=prefix,suffix=suffix,shots=[dict(item=j,staging=stage,text=text)],inputs=refs,promptPath=prompt.as_posix(),promptSha256=sha(prompt)))
write(calfile,cal)
for g in groups:
 g['space']=dict(place='余杭客栈正门',layout=layout.as_posix(),sha256=cal['layoutSha256'],mode='image',purpose='camera-view',calibration=calfile.as_posix(),calibrationSha256=sha(calfile))
plan.update(groups=groups,format='16:9 · 720p · 24 fps · 逐镜独立')
total=sum(g['seconds'] for g in groups)
data.update(audio=audio.as_posix(),title='EP1 · 酒剑仙｜同一客栈，28 个机位',tagline=f'蓝 · 逍遥　绿 · 酒剑仙　赭 · 瓷壶　｜　原片摘段 95.92 秒，逐镜拟生成 {total} 秒，未提交。第 12 镜跳过客房段。')
write(R/'audio_preview.json',data)
print('groups',len(groups),'nominal',oldtime,total,'assets',sum(len(g['inputs']) for g in groups),'prompts',max(len(Path(g['promptPath']).read_text('utf8')) for g in groups))

