from airdraft import *
from airnav import write
from collections import defaultdict
import re
def project():
 file=R/rd(A/'_internal/continuity.json')['preview']/'audio_preview.json'
 assert file.parent.name=='abyss_photo_review'
 digest=sha(file);prev=rd(file);old=W/'original_all.json'
 if not old.exists():shutil.copy2(file,old)
 if prev.get('version','').startswith('leaf_ly45_'):prev=rd(old)
 assert not prev.get('version','').startswith('leaf_ly45_')
 crop=rd(ash/'preview.json');spring=rd(meet/'preview.json')
 times={x['id']:round(x['t']*24)for x in prev['chapters']}
 total=round(prev['duration']*24)
 n0,n1,n2,n3=[times[f's{k}']for k in [32,34,38,44]]
 r=930-(n1-n0);s=4484-(n3-n2)
 first=n0/24;second=(n2+r)/24
 reel=copy.deepcopy(prev);board=rd(SB)
 memo={};fresh=[]
 for loc,off in [(crop,first),(spring,second)]:
  for item in loc['items']:
   x=copy.deepcopy(item);sid=x['chapter'];sh=x['shot'];x['title']=x['title'].split(' · ',1)[1]
   for u in ['t','end']:x[u]=round((x[u]+off)*24)/24
   x['frames']=[dict(image=x['image'],original=x['image'],t=x['t'],referenceUse='review-only')]
   if sid=='s43'and sh=='st8':
    x['frames']+=[dict(image=rel(Z/'view.png'),original=rel(Z/'view.png'),t=off+4183/24,referenceUse='review-only')]
   mf=E/'scenes'/sid/'shots'/sh/'资料包/manifest.json'
   m=rd(mf)
   refs=[dict(path=z['src'],tag=z['tag'],role=z['role'],name=z['key'],mtime=int(Path(z['src']).stat().st_mtime*1000)) for z in m['refs'] if z['kind']=='image']
   x['referencePacks']=[dict(key=m['key'],kind='main',label='本镜生成参考',images=refs)]
   fresh.append(x)
  for q in loc['chapters']:
   memo[q['id']]=dict(id=q['id'],t=round((q['t']+off)*24)/24,title=q['title'])
 def shift(x):
  c=x.get('id')if 'id'in x and 'chapter'not in x else x['chapter']
  if c in memo:return
  a=int(c[1:]);d=(0 if a<32 else r if a<38 else r+s)/24
  q=copy.deepcopy(x)
  for key in ['t','end']:
   if key in q:q[key]+=d
  for j in q.get('frames',[]):j['t']+=d
  if 'id'in x and c.startswith('s') and 23<=a<=43:q['title']=re.sub('^第[0-9]+集 · ','',q['title'])
  return q
 reel['chapters']=[memo.get(x['id']) or shift(x)for x in prev['chapters']]
 reel['items']=sorted([v for x in prev['items'] if (v:=shift(x))]+fresh,key=lambda u:u['t'])
 positions=[(x['chapter'],x['shot']) for x in reel['items']]
 assert positions==[(x['id'],v['id'])for x in board['scenes']for v in x['shots']]
 assert max(abs(x['end']-y['t'])for x,y in zip(reel['items'],reel['items'][1:]))<.001
 voiced=rd(ash/'_internal/sources.json')['voiced']
 cues=[v for x in prev['cues'] if (v:=shift(x))]
 for x in fresh:
  who={x['shot']:v['dialogue'][0]['speaker'] for b in board['scenes'] if b['id']==x['chapter'] for v in b['shots']if v['id']==x['shot']and v['dialogue']}
  if who and x['subtitle'] and not x['subtitle'].startswith('（心声）'):
   cues.append(dict(t=x['t'],end=x['end'],who=who[x['shot']],text=x['subtitle'],chapter=x['chapter'],shot=x['shot']))
 if voiced:
  for t,e,c in subs:
   x=next(j for j in fresh if j['t']<=t+first<j['end'])
   cues.append(dict(t=first+t,end=first+e,who='李逍遥（心声）',text=c,chapter=x['chapter'],shot=x['shot']))
 reel['cues']=sorted(cues,key=lambda x:x['t'])
 name='leaf_ly45_'+crop['sha256'][:6]+spring['sha256'][:6]
 audio=file.parent/'_internal'/(name+'.m4a')
 if not audio.exists():
  def part(i,m,n,fade):
   return f'[{i}:a]atrim=start_sample={m*2000}:end_sample={n*2000},asetpts=PTS-STARTPTS,afade=t=in:d={fade},afade=t=out:st={(n-m)/24-fade:.5f}:d={fade}'
  graph=';'.join([part(0,0,n0,.055)+'[a]',part(1,0,930,.055)+'[b]',part(0,n1,n2,.055)+'[c]',part(2,0,4484,.055)+'[d]',part(0,n3,total,.055)+'[e]','[a][b][c][d][e]concat=n=5:v=0:a=1[mix]'])
  run(['-i',prev['audio'],'-i',crop['video'],'-i',spring['video'],'-filter_complex',graph,'-map','[mix]','-c:a','aac','-b:a','208k','-ar','48000','-movflags','+faststart',audio],R)
 assert abs(float(info(audio)[0]['duration'])-(total+r+s)/24)<.05
 reel.update(version=name,audio=rel(audio),duration=(total+r+s)/24,eyebrow='余杭镇与仙灵岛 · LY45',tagline='第三集林战、桃花泉与水月宫已同步。审看图与生成参考分开显示。')
 reel['navigation']=[dict(label=t,href=url(l))for t,l in [('第三集新版整集',whole),('林战动态白模',ash),('桃花泉初遇',meet),('实机林战',lit),('实机追雷',game)]]+prev['navigation']
 reel['notes']=[dict(title='第三集 · 本轮更新',items=['林战 26 镜和初遇 64 镜。请用上方链接看有动作和特效的整集。','已混入心声。'if voiced else'林战六句心声暂用字幕留时。','第十九场第二至第四镜、第二十场第五镜仍无临时对白。'])]
 write(file,reel,digest)
 print('master',len(positions),reel['duration'],first,second,rel(file),flush=True)
if __name__=='__main__':project()

