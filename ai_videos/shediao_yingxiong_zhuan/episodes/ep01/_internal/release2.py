from filmcut import *
labels={'board':'高清故事板','cine':'电影混剪实验','blocking':'动作复剪'}
def link(k):return '/episode-preview?path='+rel(fp(k).parent)
def groups():
 original=get(I/'groups.json')
 for g,r in zip(original,TL):
  n=r['n'];dur=r['duration'];dest=V/'groups'/g['id'];upl=dest/'upload';upl.mkdir(exist_ok=True,parents=True)
  for a in g['inputs']:
   p=R/a['path'] if a['kind']=='image'else V/'clips'/f'{n:03}.mp4'
   if a['kind']=='video':
    a['seconds']=length(p);assert abs(a['seconds']-dur)<.01,(n,a['seconds'],dur)
   q=upl/p.name;shutil.copyfile(p,q);a.update(name=q.name,path=rel(q),sha256=sha(q),bytes=q.stat().st_size)
  sh=g['shots'][0];sh['staging']['range']=[0,dur];g['seconds']=max(4,math.ceil(dur))
  timed=f'按自然速度一次连续拍摄，成片采用{r["frames"]}帧（24fps，约{dur:.2f}秒），多余时长只留首尾余量，禁止慢动作、抽帧和重复发力。'
  sh['text']=re.sub(r'^\d+秒，',timed,sh['text'])
  if r['n']==31:
   sh['text']+='剪辑另用柴房门前两道拖痕作为省略。'
  prompt=dest/'prompt.txt';prompt.write_bytes(('\n'.join([g['prefix'],sh['text'],g['suffix']])).encode())
  g.update(promptPath=rel(prompt),promptSha256=sha(prompt))
 dump(V/'inputs.json',original)
def package(k):
 draft=get(P/'board_v1/preview.json');path=fp(k);content=sha(path)
 chapters=[];qc=[]
 for item,r in zip(draft['items'],TL):
  n=r['n'];p=src(n);assert p.exists(),p
  with Image.open(p)as im:
   assert im.width>=1280 and im.height>=720 and im.width>im.height;sz=im.size;im.verify()
  qc.append(dict(n=n,source=rel(p),sha256=sha(p),size=sz,frame=r['frame'],length=r['frames']))
  item.update(t=r['start'],end=r['start']+r['duration'],image=rel(p),note='第一回 L%d　%s mm　%d 格'%(r['line'],r['lens'],r['frames']),badge='镜头初剪')
  if n==31:item['detail']='门前木板与雪地两道平行的拖痕交代救人经过。'
  if r['id']=='st1':chapters.append(dict(id=r['scene'],title=r['scene'].upper()+' · '+r['location'],t=r['start']))
 assert len(set(a['sha256']for a in qc))==56
 dump(V/'selection.json',qc)
 nav=[dict(label=v,href=link(j))for j,v in labels.items()]+[dict(label='白模',href=link('blocking')+'&view=geometry'),dict(label='上一版',href='/episode-preview?path='+rel(P/'film_v1'))]
 status={'board':'56 张独立 Codex 电影剧照，逐镜硬切。','cine':'高清剧照、动态粒子和 5 段 Blender 道具动画，人物仍为静帧。','blocking':'原三维人偶按发力点重剪，含同机位白模。'}[k]
 draft.update(version='v2',eyebrow=labels[k]+'　/　v2',tagline='v2　'+status+' 配乐和字幕试剪，未配音，未锁片。',duration=T,video=rel(path),sha256=content,chapters=chapters,navigation=nav,downloads=[dict(label='下载本版',file=path.name)],notes=[dict(title='本版范围',items=[status,'审看画面与拟提交参考各自独立。没有提交 Seedance。','原图按实际分辨率留存，输出尺寸不等于原画分辨率。白模与剧照构图、动作没有逐像素校准。','配音、音效、混音及独立审稿尚未完成。'])])
 draft['seedance']['cutSha256']=content;draft['seedance']['groups']=get(V/'inputs.json')
 if k=='blocking':
  p=path.with_name('pair.mp4');draft.update(pairedPreview=dict(path=rel(p),sha256=sha(p),cutSha256=content))
  draft['downloads'].append(dict(label='无声白模',file='white.mp4'))
 dump(path.parent/'preview.json',draft)
 print(k,T,content[:12],flush=True)
if __name__=='__main__':
 for k in sys.argv[1:]:
  if k=='groups':groups()
  else:package(k)