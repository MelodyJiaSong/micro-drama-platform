from casting import *
from editing import stage,release,ffcmd,ThreadPoolExecutor,frames
from urllib.parse import quote
from bisect import bisect_right
movie=stage/'s1_summit_cut.mp4'
where=ep/'previews'
paths={'x48_review_s1':'summit_review_s1','x48_review_s1_s6':'summit_review_s1_s6','x48_photo_review':'summit_photo_review'}
labels={'summit_review_s1':'S1 · 木头剑 · 断崖追击分镜','summit_review_s1_s6':'第 1 集 · 三更之约','summit_photo_review':'真人故事板 · 全 47 场'}
def still(i):
 t=i['photoAt'];name=i['shot']
 folder=where/'summit_review_s1/_internal/frames'
 folder.mkdir(parents=True,exist_ok=True)
 f=folder/(name+'.jpg');small=f.with_suffix('.webp')
 ffcmd('-y','-ss',round(t,4),'-i',movie,'-map','0:v','-frames:v','1','-q:v',2,f)
 ffcmd('-y','-i',f,'-vf','scale=640:-2:flags=lanczos','-quality',88,small)
 return dict(t=i['t'],original=rel(f),image=rel(small),referenceUse='review-only')
def new_audio(info):
 oldid,k=info
 old=read(where/oldid/'audio_preview.json')
 dst=where/k
 f=dst/'_internal/sound.m4a'
 f.parent.mkdir(parents=True,exist_ok=True)
 if oldid=='x48_review_s1':ffcmd('-y','-i',movie,'-map','0:a:0','-c:a','copy','-movflags','+faststart',f)
 else:
  ffcmd('-y','-i',stage/'mix.wav','-ss',old['items'][24]['end'],'-i',root/old['audio'],'-filter_complex','[0:a]aresample=48000,aformat=channel_layouts=stereo[a];[1:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.02[b];[a][b]concat=n=2:v=0:a=1[out]','-map','[out]','-c:a','aac','-b:a','192k','-movflags','+faststart',f)
 return f
def prepare():
 ed=read(stage/'edl.json')
 assert read(stage/'qc.json')['sha']==sha(movie)
 now=read(bp);s=now['scenes'][0];t=ed['duration']
 order=[h['id']for h in s['shots']]
 rows=ed['marks']
 assert [x['shot']for x in rows if x['shot']in order]==order
 with ThreadPoolExecutor(4)as pool:
  stills=list(pool.map(still,rows))
  sound=list(pool.map(new_audio,paths.items()))
 base=read(where/'x48_photo_review/audio_preview.json')
 clips=[];restricted={};maps={}
 def pic(path):
  f=root/path
  return dict(path=path,mtime=f.stat().st_mtime_ns//1000000)
 for i,h in enumerate(s['shots']):
  key=h['id'];lo=next(j for j,x in enumerate(rows)if x['shot']==key)
  hi=next((j for j in range(lo+1,len(rows))if rows[j]['shot']in order),len(rows))
  stillset=stills[lo:hi];changes=rows[lo:hi]
  for rr in stillset:
   for fld in ('original','image'):restricted[sha(root/rr[fld])]=rr[fld]
  a=rows[lo]['t'];b=rows[hi]['t']if hi<len(rows)else t
  first=stillset[0];maps[key]=first
  h['image']=pic(first['original']);h['reviewOnly']=True
  h['inserts']=[dict(path=item['original'],at=round(item['t']-a,3),label='仅供审看') for item in stillset[1:]]
  h['duration']=round(b-a,4)
  h['point']=h['adaptation']=rows[lo]['title'].split(' · ')[-1]
  h['beats']=h['action']=''.join(it['detail']for it in changes)
  if key in ['st1','st23','st24','st25']:
   h['background']={'st24':'bg89','st25':'bg90'}.get(key,'bg88')
   h['sourceLinks']=[l for l in h['sourceLinks']if '白模'not in l['label']and '空间备选'not in l['label']and '梦境净景'not in l['label']]
   h['sourceLinks'].append({'label':'梦境净景','url':'/drama?drama=ai_videos/xianjian_retake&deck=dreamland&id=drealm'})
  clips.append(dict(t=a,end=b,title=key+' · '+h['point'],chapter='s1',shot=key,detail=h['action'],note=h['camera'],image=first['image'],frames=stillset,subtitle='　'.join(txt for x,y,txt in ed['subs']if a<=x+.18*(y-x)<b),flag='pending',badge=f'{b-a:.2f} 秒'))
 assert len(clips)==25
 s['total']=t;s['purpose']='逍遥靠机灵躲过追杀，却在山洞里够不到自己的剑。梦里想做大侠，醒来还记得把床脚修好。'
 now['links'][0]['href']='/episode-preview?path='+rel(where/'summit_photo_review')+'&audio=1'
 now['version']='summit_photo_review'
 now['notes'][0]='第一场使用本次试剪的静帧与声音。表演画面仅供审看，实际生成用图在各镜单独列出。'
 oldwho={c['shot']:c['who']for c in base['cues']if c['chapter']=='s1'}
 actors=['st25']*2+['st2','st2','st3','st4','st4','st6','st6']+['st7']*3+['st8']*2+['st9']+['st10']*2+['st11']*2+['st12']*2+['st13']*3+['st14']*3+['st15']*2+['st16']+['st17']*3+['st18','st19','st20','st20','st21']
 assert len(actors)==len(ed['subs'])
 if (work/'dialogue_order.json').exists():actors=read(work/'dialogue_order.json')
 cues=[dict(t=x,end=y,who=oldwho.get(actor,'李逍遥'),chapter='s1',shot=actor,text=text)for (x,y,text),actor in zip(ed['subs'],actors)]
 for (oldid,k),aud in zip(paths.items(),sound):
  old=read(where/oldid/'audio_preview.json');shift=t-old['items'][24]['end']
  new=copy.deepcopy(old)
  for group in ('cues','chapters','items'):
   for row in new[group]:
    if row.get('chapter',row.get('id'))=='s1':continue
    for col in ('t','end'):
     if col in row:row[col]=round(row[col]+shift,6)
    for fr in row.get('frames',[]):fr['t']=round(fr['t']+shift,6)
  new['cues']=cues+[i for i in new['cues']if i['chapter']!='s1']
  new['items']=clips+new['items'][25:];new['duration']=round(old['duration']+shift,5)
  new['audio']=rel(aud);new['title']=labels[k];new['tagline']='第一场 · X48 B · 断崖追击。点镜头看静帧和对白，所有表演画面仅供审看。'
  new['notes']=[dict(title='本次调整',items=['更新第一场的踏剑、两次追击、入洞及卧房表演。','预览图仅供审看。每一镜用作生成的图像已另列。'])]
  new['version']=str(len(new['items']))+' 镜 · 真人分镜'
  new['navigation']=[dict(label='李逍遥 B · 人物卡',href='/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c1'),dict(label='故事板与生成参考',href='/drama?drama=ai_videos/xianjian_retake&deck=board')]
  assert all(abs(i['end']-j['t'])<.05 for i,j in zip(new['items'],new['items'][1:]))
  assert len(new['items'])==len(old['items'])
  stream=float(probe(aud)['streams'][0]['duration'])
  print('preview',k,len(new['items']),stream,new['duration'],flush=True)
  assert abs(stream-new['duration'])<.16
  save(where/k/'audio_preview.json',new)
 save(work/'board_next.json',now)
 save(work/'maps.json',dict(maps=maps,restricted=restricted))
def push():
 obj=read(cc);links=read(nav);data=read(work/'maps.json')
 policy=read(reg)
 restricted=data['restricted'];hset=set(restricted)
 assert not hset.intersection(policy['allowed'])
 policy['review'].update(restricted)
 for doc in [obj,links]:
  for entry in doc['scenePreviews']:
   name=Path(entry['path']).name
   if name in paths:
    entry.update(path=rel(where/paths[name]),title=labels[paths[name]])
 obj['preview']=rel(where/'summit_photo_review')
 for g in obj['groups']:
  for c in g['cards']:
   for item in c.get('shots',[]):
    if item.get('scene')=='s1'and item.get('shot')in data['maps']:item['image']=data['maps'][item['shot']]['original']
 for key,value in data['maps'].items():
  thumb=value['image']
  links['frameThumbs']['s1/'+key]=dict(path=thumb,mtime=(root/thumb).stat().st_mtime_ns//1000000)
 d=read(work/'board_next.json')
 assert d['scenes'][1:]==read(bp)['scenes'][1:]
 save(reg,policy);compact(bp,d);compact(cc,obj);compact(nav,links)
if __name__=='__main__':
 if 'prepare'in sys.argv:prepare()
 if 'push'in sys.argv:push()

