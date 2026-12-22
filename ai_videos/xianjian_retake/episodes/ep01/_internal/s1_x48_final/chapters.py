from screen import *
import copy
reel=ep/'previews/x48_photo_review';source=read(reel/'audio_preview.json')
dir=drama/'2_世界观人设/_internal'
navs=[dir/'review_navigation.json',dir/'continuity.json']
starts=[ch['t']for ch in source['chapters']]+[source['duration']]
catalog=read(navs[0])['scenePreviews']
def render(row):
 rid=row['id'];a,*b=[int(i[1:])for i in rid.split('-')]
 start=starts[a-1];end=starts[b[0] if b else a]
 if rid=='s1-s1':end=source['items'][4]['t']
 path=ep/('previews/x48_review_'+rid.replace('-','_'))
 path.mkdir(exist_ok=True)
 title=row['title'].replace('追逐版预览 v4','真人分镜').replace('34.47 秒分镜','真人分镜')
 audio=path/'_internal/sound.m4a'
 audio.parent.mkdir(exist_ok=True)
 if not audio.exists():
  ffcmd('-y','-ss',start,'-t',end-start,'-i',root/source['audio'],'-vn','-ar','48000','-ac','2','-c:a','aac','-b:a','192k',audio)
 assert abs(float(probe(audio)['streams'][0]['duration'])-(end-start))<.09,rid
 data=copy.deepcopy(source)
 data.update(duration=end-start,audio=rel(audio),title=title,version=path.name,tagline='真人分镜仅用于审看。生成参照另列在故事板下方。')
 for key in ['items','chapters','cues']:
  data[key]=[t for t in data[key]if start<=t['t']<end]
  for t in data[key]:
   t['t']-=start
   if 'end'in t:t['end']=min(end,t['end'])-start
   for frame in t.get('frames',[]):frame.update(t=frame['t']-start,referenceUse='review-only')
 assert data['items'][0]['t']==0 and data['items'][-1]['end']<=data['duration']+.001
 if not (a<=20 and (b[0]if b else a)>=16) and a<45:data['notes']=[]
 save(path/'audio_preview.json',data)
 return rid,dict(path=rel(path),title=title,audio=True)
with ThreadPoolExecutor(max_workers=3)as pool:
 results=dict(pool.map(render,[r for r in catalog if r['id']!='s1-s47' and '白模' not in r['title']]))
for p in navs:
 current=read(p)
 for entry in current['scenePreviews']:
  if entry['id']in results:entry.update(results[entry['id']])
 if p==navs[1] and not any(x['id']=='s1-s47'for x in current['scenePreviews']):current['scenePreviews'].insert(0,catalog[0])
 temp=p.with_suffix('.tmp');temp.write_text(json.dumps(current,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8');assert temp.stat().st_size<1000000;temp.replace(p)
save(work/'chapters.json',results)
print(len(results),'photo previews')

