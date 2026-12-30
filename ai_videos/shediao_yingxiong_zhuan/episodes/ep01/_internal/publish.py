from pathlib import Path
import hashlib,sys,json,shutil,subprocess as sp
from PIL import Image
I=Path(__file__).resolve().parent;E=I.parent;D=E.parents[1];repo=D.parents[1];W=D/'2_世界观人设';V=E/'previews'
def get(p):return json.loads(p.read_text('utf8'))
def rel(p):return p.relative_to(repo).as_posix()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8',newline='\n')
T=get(I/'timeline.json');P=get(I/'places.json')
M={};C={};B={};views={};items=[];chapters=[];groups=[];last={}
def still(r):return I/'sets'/r['place']/'refs'/('%03d.jpg'%r['n'])
for pl in P:
 root=I/'sets'/pl;M[pl]=meta=get(root/'scene.json');B[pl]=root/(pl+'.blend');assert sha(B[pl])==meta['model']==get(root/'wide.json')['blend'];assert (root/'wide.jpg').is_file()
 views[pl]={r['key']:sha(still(r)) for r in T if r['place']==pl}
 for x in meta['cuts']:C[x['n']]=x
def actor(k,n):
 rt=next((W/'characters').glob('c'+k+'_*'))
 if k in ['2','7']:
  f=rt/'定妆复校'
  if k=='2' and n<17:f=f/'八月轻装'
  return f/('c'+k+'_正面全身.png')
 return rt/(rt.name+'.png')
def package(r):
 n=r['n'];d=r['duration'];pl=r['place'];mt=M[pl];gid='G%03d'%n
 folder=I/'groups'/gid;upload=folder/'upload';upload.mkdir(exist_ok=True,parents=True)
 files=[]
 def add(p,name,role,video=False):
  q=upload/(name+p.suffix)
  if not q.exists() or sha(q)!=sha(p):shutil.copyfile(p,q)
  tag='@视频1' if video else '@图片'+str(len(files)+1)
  info={'tag':tag,'kind':'video' if video else 'image','name':q.name,'role':role,'path':rel(q),'bytes':q.stat().st_size,'sha256':sha(q)}
  if not video:
   with Image.open(q) as im:info.update(width=im.width,height=im.height);im.verify()
  else:info.update(seconds=d,width=1280,height=720)
  files.append(info);return tag
 add(still(r),'01_view','场景主图 · 同机位空景，取透视和固定结构')
 pre='写实南宋古装武侠，横屏，自然光，布衣和旧木有使用痕迹。@图片1 只定空间和遮挡。'
 for k,name in r['actorNames'].items():
  if int(k)>9:continue
  img=actor(k,n);tag=add(img,'0%d_c%s'%(len(files)+1,k),name+' · '+('复校造型参考' if k in ['2','7'] else '早期小样，造型未定'))
  pre+=tag+' 参考'+name+'的面貌与服装。'
 add(I/'clips'/('%03d.mp4'%n),'0%d_blocking'%(len(files)+1),'白模视频 · 仅取运动和相对位置，不取材质和人偶比例',True)
 pos=[];contacts={};changes={}
 for k,v in r['actors'].items():
  name=r['actorNames'][k];m=r['moves'].get(k);support={'sit':'座面','ride':'马背','up':'树上'}.get(v[3] if len(v)>3 else '', '地面')
  if m in ['down','drag']:support='门板' if m=='drag' else '地面卧姿'
  key='c'+k;contacts[key]=support
  if (pl,k)in last and last[pl,k]!=support:
   changes[key]=name+'由'+last[pl,k]+'转至'+support
  last[pl,k]=support
  pos.append(f'{name}({v[0]},{v[1]})朝{v[2]}°，{support}')
 pos='起始走位按地面米坐标，朝负Y为0°。'+'，'.join(pos)+'。'+'。'.join(changes.values())
 tx=f"{d}秒，{r['location']}，{r['time']}，{r['lens']}mm单镜。参照 @视频1 的全段机位运动。{pos.rstrip('。')}。{r['action']}"
 if r['text']:tx+=r['speaker']+('画外' if n==56 else '')+'说「'+r['text']+'」。'
 else:tx+='无人说话。'
 if r['fx']:tx+='现场声为'+r['fx']+'。'
 suffix='遵照真人重力和关节活动，手、衣袖及道具保持接触，避免穿模。环境声自然延续。不要配乐、字幕、题字或现代物品。'
 path=folder/'prompt.txt';path.write_bytes(('\n'.join([pre,tx,suffix])).encode())
 groups.append(dict(id=gid,title=r['key']+' · '+r['title'],seconds=d,prefix=pre,suffix=suffix,promptPath=rel(path),promptSha256=sha(path),inputs=files,space=dict(place=pl,mode='video',layout=rel(B[pl]),sha256=mt['model'],why=r['action']+'用连续帧核对镜内方位和透视。',master=dict(tag='@图片1',layoutSha256=mt['model'],anchors=list(dict.fromkeys(mt['anchors']))[:6],views=views[pl],view=r['key'])),shots=[dict(item=n,text=tx,staging=dict(view='@视频1',range=[0,d],positions=pos.rstrip('。'),contacts=contacts,changes=changes))]))
for r in T:
 n=r['n'];a=r['start'];d=r['duration'];key=r['key'];title=r['scene'].upper()+' · '+r['id']+'　'+r['title']
 assert C[n]['end']-C[n]['start']+1==d*24
 if r['id']=='st1':chapters.append(dict(id=r['scene'],title=r['scene'].upper()+' · '+r['location'],t=a))
 items.append(dict(chapter=r['scene'],shot=r['id'],key=key,t=a,end=a+d,title=title,detail=r['action'],note=f"第一回 L{r['line']}　{r['lens']} mm　{r['time']}",subtitle=(r['speaker']+'　'+r['text'] if r['text'] else ''),badge='预演',flag='pending',image=rel(I/'boards'/('%03d.png'%n)),referenceUse='review-only'))
 if 'groups'in sys.argv:package(r)
if groups:dump(I/'groups.json',groups)
labels={'film':'Blender 彩色','board':'故事板','python':'Python 纸影'}
def link(k):return '/episode-preview?path='+rel(V/(k+'_v1'))
for k,label in labels.items():
 if __name__!='__main__' or k not in sys.argv:continue
 root=V/(k+'_v1');path=root/(k+'.mp4');digest=sha(path)
 nav=[{'label':v,'href':link(j)} for j,v in labels.items()]+[{'label':'白模','href':link('film')+'&view=geometry'}]
 data=dict(title='射雕英雄传　第一集 · 风雪惊变',part='ep01',lang='zh',eyebrow=label+'　/　粗剪 v1',version='v1',tagline=label+' · 试剪 v1　｜　仅配乐与字幕，缺配音和音效。人物与动作待精修，未锁片。',duration=318,video=rel(path),sha256=digest,chapters=chapters,items=items,navigation=nav,downloads=[dict(label='下载本版',file=path.name)],notes=[dict(title='本轮审看',items=['第一回压缩改编，14 场 56 镜。请审看叙事取舍和节奏。','共用一条配乐。对白用字幕提示，声线、环境、打斗音效和正式混音待补。','三维版用人偶，门板、双剑、缴械、绳索及马背动作未精修。部分布景借用。纸影动作独立绘制。','参考页对应拟议的真人拍法。未上传、未提交，尚未进行独立审稿。'])])
 if (I/'groups.json').exists():data.update(seedance=dict(model='Seedance 2.5',format='拟用 16:9 · 720p · 仅本机审看',cutSha256=digest,groups=get(I/'groups.json')))
 if k=='film':
  pair=root/'pair.mp4';data['pairedPreview']=dict(path=rel(pair),sha256=sha(pair),cutSha256=digest);data['downloads'].append(dict(label='无字白模',file='white.mp4'))
 dump(root/'preview.json',data);print(k,digest[:12])