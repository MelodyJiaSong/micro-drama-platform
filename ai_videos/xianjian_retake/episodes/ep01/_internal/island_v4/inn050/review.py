"""从 EP1 混音与 inn051 的平面图重建候选。先运行 Blender coordinates.py 和 Python maps.py，不连接生成服务。"""
from pathlib import Path
import hashlib,json
def rd(path):return json.loads(path.read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path,data):path.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
from collections import defaultdict
import subprocess,math,shutil,wave
from PIL import Image
U=Path(__file__).resolve().parent.relative_to(Path.cwd());E=U.parents[2]
R=E/'previews/ep01_inn050';V=E/'previews/ep01_threshold_cut'
D=R/'_internal';D.mkdir(parents=True,exist_ok=True)
v=rd(V/'preview.json');movie=Path(v['video']);assert sha(movie)==v['sha256'] and v['sha256'].startswith('bf21cbc5367a')
audio=D/'ep01-review.wav'
ranges=[(4566,5373),(6824,8319)]
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(movie),'-filter_complex',';'.join(f'[0:a]atrim=start_sample={a*2000}:end_sample={b*2000},asetpts=PTS-STARTPTS[a{j}]' for j,(a,b) in enumerate(ranges))+';[a0][a1]concat=n=2:v=0:a=1[mix]','-map','[mix]','-c:a','pcm_s16le',str(audio)],check=True)
items=[];chapters=[];cues=[];groups=[];off=0
def tm(t):
 h,m,s=t.split(':');return int(h)*3600+int(m)*60+float(s)
for a,b in ranges:
 for row in v['items']:
  first,last=round(row['t']*24),round(row['end']*24)
  if not a<=first<b:continue
  item={k:row[k] for k in ['title','detail','chapter','shot']}
  item.update(flag='pending',t=(first-a+off)/24,end=(last-a+off)/24,sourceFrame=[first,last],badge=f'原片 {first//1440:02d}:{first/24%60:05.2f}')
  if not chapters or chapters[-1]['id']!=item['chapter']:
   chapters.append(dict(id=item['chapter'],title=next(x['title'] for x in v['chapters'] if x['id']==item['chapter']),t=item['t']))
  items.append(item)
 for line in (U.parent/'inn046/one.ass').read_text('utf-8-sig').splitlines():
  if not line.startswith('Dialogue:'):continue
  parts=line.split(',',9);t,end=tm(parts[1]),tm(parts[2])
  if end<=a/24+.01 or t>=b/24:continue
  cues.append(dict(t=max(0,t-a/24)+off/24,end=min(b/24,end)-a/24+off/24,text=parts[-1]))
 off+=b-a
assert len(items)==28
print(len(cues),[x['text'][:5] for x in cues])
actors='娘李道道道李道道李道李道李道李道李李李道李娘'
assert len(cues)==len(actors)
for entry,actor in zip(cues,actors):entry['who']={'娘':'婶婶','李':'李逍遥','道':'酒剑仙'}[actor]
cues[0]['text']='别耽误咱们做生意。'
for idx,x in enumerate(items):
 x['subtitle']=' '.join(z['text'] for z in cues if z['t']<x['end']-.02 and z['end']>x['t']+.02)
assets={}
for sc,gn in [(2,5),(3,1),(3,2),(5,2),(5,3),(6,1),(6,2),(6,3)]:
 folder=E/f'scenes/s{sc}/groups/g{gn}/资料包'
 for r in rd(folder/'manifest.json')['refs']:
  k=r['key'].split('_')[0]+('a' if r['kind']=='audio' else '')
  src=folder/r['upload']
  if k in assets and sha(src)!=sha(assets[k][0]):print('variant',k,sc,gn)
  assets[k]=(src,r)
layout=D/'inn.blend';shutil.copyfile(U/'inn.blend',layout)
N=U.parent/'inn051'
assert rd(N/'coordinates.json')['layout']==sha(layout)
directions="""酒剑仙在门槛内右柱旁|逍遥循婶婶的话发现醉客。婶婶的后半句从画外传来。
逍遥从大堂左侧靠近，酒剑仙仍在右侧|逍遥刚才的得意劲儿消了，又有差事。
逍遥停在门槛内偏左，酒剑仙在他右边|逍遥差点撞上挡道的醉客，及时停住。
逍遥在左，酒剑仙在右|刚得了五百文，逍遥却先哭穷，想赶走醉客。
逍遥留在左边，酒剑仙仍在右边|酒剑仙忍住笑，说自己只想讨酒。逍遥一怔。
逍遥在左，酒剑仙在右|酒剑仙趁势恳求。
逍遥从左边退向堂内，酒剑仙留在右边|酒剑仙见他要走，借口走不动，赖在原处。
逍遥在堂内左前方，酒剑仙在门边右后方|逍遥怕婶婶骂，急着拒绝。
逍遥停在大堂左侧，酒剑仙在门边右侧|逍遥想走又犹豫，接住上句尾音。
逍遥在左前方，酒剑仙在右后方|酒剑仙再求一小口。
逍遥仍在左前方，酒剑仙在右后方|逍遥心软，没答应也没走。
逍遥带壶从大堂左侧过来，酒剑仙在右|酒剑仙闻到酒香。
逍遥和壶在左，酒剑仙在右|逍遥循声停下。酒剑仙只惦记那壶酒。
逍遥在左边靠近酒剑仙，壶在逍遥这侧|两人距离拉近，逍遥终于动摇。
逍遥在左，酒剑仙在右，壶在两人之间|逍遥怕被发现，低声叮嘱只能喝一口，才把壶交给酒剑仙。
逍遥在左，酒壶到了右侧酒剑仙处|酒剑仙一口气喝完。逍遥来不及阻拦。
逍遥在左，酒剑仙在右，壶回到两人之间|酒剑仙满足地赞叹，把壶还给逍遥。
空壶回到左侧逍遥处，酒剑仙在右|逍遥发现酒一滴不剩，愣了一瞬才喊出来。
逍遥与空壶在左，酒剑仙在右|逍遥上句刚收尾，酒剑仙理直气壮地认错。
逍遥在左，空壶从他身边放到门槛内左侧地板|逍遥气急索赔，放下空壶。
逍遥在左，酒剑仙在右，空壶留在左侧地板|酒剑仙忽然认真，点破逍遥想学剑的心事。
逍遥在左，酒剑仙在右，空壶原地|逍遥忘了索赔，急着问他怎么知道。
逍遥在左，酒剑仙在右，空壶原地|酒剑仙答应破例指点剑法。
逍遥在左，酒剑仙在右，空壶原地|逍遥追问，既期待又不敢信。
逍遥在左侧，酒剑仙从右柱旁起身离柱，空壶留在原地|逍遥怕被婶婶发现，注意力转回堂内。酒剑仙趁此起身一次，准备离开。
酒剑仙跨过门槛来到院中，逍遥在槛内偏左|酒剑仙边离开边说出约定，随后离开画面。
逍遥在门槛内中央，右柱旁和院里已无人|逍遥追到门口，院外只传来约定的尾音。他找不到人，轻声自问。
逍遥还在门槛内中央，酒剑仙已离开|从院里反打大堂，原右柱在画面左边。逍遥听到堂内婶婶呼唤。""".splitlines()
assert len(directions)==28
names=dict(c1='李逍遥全身',c1B='李逍遥近照',c6='酒剑仙全身',bg25='院落 BG25',p5='店巾',p7='随身葫芦',p27='白瓷酒壶',c1a='李逍遥声样',c6a='酒剑仙声样',c2a='婶婶声样')
titles=['门槛边的醉客','讨酒','一步也走不动','循香','一口到底','说破心事','起身','赴约与回望']
for n,(lo,hi) in enumerate([(1,2),(3,6),(7,11),(12,14),(15,18),(19,22),(23,25),(26,28)],1):
 gid=f'G{n:02}';folder=D/gid;up=folder/'upload';up.mkdir(exist_ok=True,parents=True)
 refs=[];tags={};nums=defaultdict(int);rows=[]
 def add(src,name,role,kind):
  nums[kind]+=1;tag='@'+('图片' if kind=='image' else '音频')+str(nums[kind])
  path=up/(f'{len(refs)+1:02}_{kind}{nums[kind]}'+src.suffix);shutil.copyfile(src,path)
  ref=dict(tag=tag,name=name,role=role,kind=kind,path=path.as_posix(),bytes=path.stat().st_size,sha256=sha(path))
  if kind=='image':
   with Image.open(path) as im:ref.update(width=im.width,height=im.height);im.verify()
  else:ref['seconds']=float(subprocess.check_output(['ffprobe','-v','error','-of','csv=p=0','-show_entries','format=duration',str(path)]))
  refs.append(ref);return tag
 for j in range(lo,hi+1):
  item=items[j-1];key=item['shot'];item['key']=key;item['shot']=key.split('_')[1]
  tags[j]=add(N/'maps'/(key+'.png'),key+' 位置图','位置图 · 只取人物、物件的相对位置和倚靠关系','image')
  item['image']=refs[-1]['path']
 keys=['c1','c1B','c6','bg25','p5','p7']+(['p27'] if n>=4 else [])+(['c2a'] if n==1 else ['c6a'] if n==4 else ['c1a','c6a']+(['c2a'] if n==8 else []))
 for k in keys:
  src,r=assets[k];tags[k]=add(src,names[k],'只取院中地标，门扇与柱子的相对位置按位置图' if k=='bg25' else r['role'],r['kind'])
 base=items[lo-1]['t'];end=items[hi-1]['end'];secs=math.ceil(end-base)
 orig='，'.join(names[k]+tags[k] for k in keys)+'。声样仅取音色。'
 prefix='真人古装电影，余杭客栈。16:9，24帧。\n各镜位置图只表示人物和物件的大致相对位置、谁靠着什么。图上方是院子，下方是大堂。按剧情自然表演，手脚动作、姿态、构图、色彩和光线由你自由处理。图示角度、图形和文字都不入画。\n'+orig+'人物只取身份和造型，道具只取形制，院景只取地标。\n从堂内看，门槛内右侧有独立圆柱 P1，柱下有石座。门扇在柱外，朝院中敞开。门环在门扇上。院里是低瓦房、晾衣架、柳树和石井。'
 if n<=7:prefix+='酒剑仙坐在地板上，背靠右柱 P1，葫芦随身。'+('只在本组最后一镜起身。' if n==7 else '本组保持这个位置。')
 else:prefix+='起幅酒剑仙已在右柱旁站起，接着往院里走。'
 if n>=4:prefix+='场上只有一把瓷酒壶，和酒剑仙随身的葫芦分开。'
 if n>=7:prefix+='空酒壶留在槛内左侧地板。'
 for j in range(lo,hi+1):
  item=items[j-1];pos,action=directions[j-1].split('|')
  if j<=24:pos+='，酒剑仙坐地靠右柱 P1'
  st=dict(view=tags[j],positions=pos,contacts={'c6':'P1' if j<=24 else 'free'})
  if j==25:st['changes']={'c6':'起身离柱'}
  text=f"镜{j-lo+1}（{item['t']-base:.2f}–{item['end']-base:.2f}秒）{tags[j]} {pos}。{action}"
  rows.append(dict(item=j,staging=st,text=text));item['note']=pos;item['detail']=action
 lines=[]
 for z in cues:
  if not base<=z['t']<end:continue
  who=z['who'];line=z['text']
  lines.append(f"{z['t']-base:.2f}秒 {who}"+('（画外）' if who=='婶婶' else '')+'「'+line+'」')
 suffix='按下列时间起句，口型对齐，跨镜不断句，听者闭口。\n'+('\n'.join(lines))+'\n余时留反应，无配乐、字幕、标注和水印。'
 prompt='\n'.join([prefix,*[r['text'] for r in rows],suffix]);file=folder/'prompt.txt';file.write_bytes(prompt.encode())
 groups.append(dict(id=gid,title=titles[n-1],seconds=secs,prefix=prefix,suffix=suffix,shots=rows,inputs=refs,promptPath=file.as_posix(),promptSha256=sha(file),space=dict(place='余杭客栈正门',layout=layout.as_posix(),sha256=sha(layout),mode='image',purpose='positions-only')))
 print(gid,secs,len(refs),len(prompt),[x[:10] for x in lines])
data=dict(title='EP1 · 酒剑仙门口戏｜站位审看',tagline='上方为院子，下方为大堂。只核对人物和物件位置。播放沿用原片混音，第 12 镜跳过客房戏。',lang='zh',duration=off/24,items=items,chapters=chapters,cues=cues,audio=audio.as_posix(),sha256=sha(audio),source=dict(path=v['video'],sha256=v['sha256'],fps=24,ranges=ranges),seedance=dict(cutSha256=sha(audio),model='Seedance 2.5',format='16:9 · 720p · 24 fps',groups=groups))
write(R/'audio_preview.json',data)
print(R)
