from review import *
import urllib.request,os,json
def install():
 report=rd(B/'verified.json')
 hh=report['sha'];version=hh[:12]
 assert sha(out)==hh and report['before']==sha(V)
 prev=B/'before/preview.json'
 page=P/'preview.json'
 if not prev.exists():
  assert rd(page)['sha256']==sha(V)
  shutil.copy2(page,prev)
 q=rd(prev)
 target=P/f'screen_{version}.mp4'
 if not target.exists():shutil.copy2(out,target)
 assert sha(target)==hh
 q.update(video=rel(target),sha256=hh,editVersion=version,tagline='5 分 47 秒 · 720p · 迎客时首领的反应镜头修订')
 q['notes'][1]['items'][0]='02:21 李大娘让客人进屋，两名随从先行。首领默默打量逍遥，留在廊上，等掌柜走开才开口。'
 thumb=P/'_internal'/version/'still051.jpg';thumb.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(B/'mid.jpg',thumb)
 x=q['items'][51]
 assert x['shot']=='s2_st5' and x['t']<FIRST/24<LAST/24<x['end']
 x.update(photoAt=3408/24,image=rel(thumb))
 assert all((R/t['image']).exists() for t in q['items'])
 host='http://127.0.0.1:8766'
 url=host+'/episode-preview?path='+rel(P)+'&v='+version
 for media in [q['video'],rel(thumb)]:
  with urllib.request.urlopen(urllib.request.Request(host+'/api/media?path='+media,headers={'Range':'bytes=0-2047'}))as resp:
   assert resp.read(2048)==(R/media).open('rb').read(2048)
 with av.open(host+'/api/media?path='+q['video'])as v:
  st=v.streams.video[0]
  for k in [0,920,3389,3390,3408,3426,3427,4566,6200,8318]:
   v.seek(k*512,stream=st)
   f=next(f for f in v.decode(video=0) if f.pts>=k*512)
   assert f.pts==k*512
   print(k,next(t['shot']for t in q['items']if t['t']<=k/24<t['end']))
 tmp=thumb.parent/'new.json'
 tmp.write_text(json.dumps(q,ensure_ascii=False,indent=1)+'\n','utf8')
 assert rd(page) in (rd(prev),q)
 os.replace(tmp,page)
 assert json.loads(json.load(urllib.request.urlopen(host+'/api/file?path='+rel(page)))['content'])==q
 assert urllib.request.urlopen(url).status==200
 print(url)
if __name__=='__main__':install()

