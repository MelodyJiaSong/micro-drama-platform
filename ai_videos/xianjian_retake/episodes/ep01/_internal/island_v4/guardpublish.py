from guardmedia import *
Z=E/'previews/ep03_grove_guard_cut';title='第 3 集 · 林中突围 · 正片审看'
nav=A/'_internal/review_navigation.json'
text={
'breakers':'海浪遮住了船，远处才看得见岛的轮廓。','look':'张四叫逍遥看前头，船进了湾。','bow':'船头沿着礁石向里靠。','dock':'船擦着湿漉漉的木桩靠岸。','rise':'船还没完全停稳，他已经探身要下船。','step':'脚踩实了，他才敢站直。','part':'张四还要在岸边等他回来。','leave':'逍遥应过一声，匆匆进林。','moss':'草间能听到赶路的脚步。','paws':'泥边的水洼起了涟漪。','halt':'他忽然停住，听身侧的响动。','cave':'他看向树根下的暗处。','suspicion':'什么也没看清，心里却有些不安。','eyes':'逍遥移开视线，草叶底下露出一点红光。','rustle':'绿叶一抖，那双眼睛藏了回去。','advance':'他小心地往前挪。','wind':'贴在泥地上的湿叶子居然飘了起来。','wrong':'他顺着叶子的方向看过去。','bud':'一堆落叶里露出了眼睛。','grip':'他盯住前方，悄悄握紧刀柄。',
'air':'他先低头喘了两口气，抬眼看向林子深处。','light':'他惦记着婶婶的病，喘匀了就继续赶路。','path':'湿漉漉的石道仍然看不到头。','boots':'脚步踩过烂泥，水声越来越清楚。','through':'前面透出一点天光，他放慢脚步。','bank':'他踏到石堤上，脚下就是池水。','pause':'石堤到了尽头，他不知道该怎么走。','water':'焦点从脸庞移到水上的荷叶。','edge':'他俯身看向岸边一片厚实的荷叶。','pearl':'一颗水珠滚进池里，水面起了涟漪。','pond':'镜头退远，雾气掩住了路。'}
def label(t):
 t=int(t);return f'{t//60:02d}:{t%60:02d}'
def make():
 p=ed/'final5.mp4';h=sha(p);rev=h[:12]
 q=rd(ed/'mix.json');check=rd(ed/'proof5.json')
 assert check['video']==h and not check['failed']and check['frames']==q['frames']
 frames=q['frames'];duration=frames/24;shots=q['shots']
 for f in (L/'ledger').glob('*.json'):
  j=rd(f);assert j['status']=='stored' and any(x['sha']==j['sha']for x in shots.values())
 for k,x in shots.items():assert sha(R/x['file'])==x['sha']
 dest=Z/('screen_'+rev+'.mp4');photos=Z/'_internal'/rev;photos.mkdir(parents=True,exist_ok=True)
 if not dest.exists():shutil.copyfile(p,dest)
 assert sha(dest)==h
 old=rd(vs/'edit/publish.json')
 link=rd(W/'published.json')
 goto='/episode-preview?path='+rel(Z)+'&v='+rev
 changes=rd(ed/'moment.json')
 chapters=[];items=[];ix=0
 for k,x in shots.items():
  if k in ['breakers','halt','C','path']:
   sid,cn={'breakers':('s31','雾海登岸'),'halt':('s32','叶底双妖'),'C':('s33','风咒破阵'),'path':('s34','林尽荷生')}[k]
   chapters.append(dict(id=sid,title=sid.upper()+' · '+cn,t=x['t']));ix=0
  beats=changes[k] if k in changes else [[x['cut'][0],x['title'],text[k]]]
  assert beats[0][0]==x['cut'][0]
  for j,(fr,short,note) in enumerate(beats):
   ix+=1;left=x['start']+fr-x['cut'][0];right=x['stop']if j==len(beats)-1 else x['start']+beats[j+1][0]-x['cut'][0]
   assert right-left>8 and (not items or abs(items[-1]['end']-left/24)<1e-6)
   s=left/24;e=right/24;at=(left+right)//2
   sub=' '.join(u for l,r,u in q['titles']if min(e,r)-max(s,l)>.2)
   items.append(dict(shot=f'{sid}_st{ix}',chapter=sid,title=f'{sid.upper()} · st{ix} · {short}',note=note,detail=note,t=s,end=e,badge=f'{e-s:.2f} 秒',subtitle=sub,photoAt=at/24,image=rel(photos/f'still{len(items):03d}.jpg')))
 assert abs(items[-1]['end']-duration)<1e-6
 video=cv2.VideoCapture(str(dest),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,4])
 keyframes={round(x['photoAt']*24):x for x in items}
 for j in range(frames):
  assert video.grab()
  if j in keyframes:
   ok,fr=video.retrieve();assert ok
   assert cv2.imwrite(str(R/keyframes[j]['image']),cv2.resize(fr,(704,396),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,90])
 video.release()
 notes=[dict(title='这版怎么听',items=['张四和逍遥在岸边的对话保留原声。五句心声沿用已听过的试配。','登岛、交手、荷池分别用游戏原曲 070、037、077。扑击、格挡和风咒保留现场声，再叠入游戏音效。']),dict(title='重点复看',items=changes['notes'])]
 navigation=[dict(label='实机 · 扑击与风咒',href=link['game']),dict(label='分段白模',href=link['clips']),dict(label='拍前预演',href=link['main']),next(r for r in old['navigation']if '荷池迷宫'in r['label'])]
 preview=dict(title=title,lang='zh',part='ep03',version=3,tagline=f'{label(round(duration))} · 720p · 登岛至荷阵入口',duration=duration,items=items,chapters=chapters,notes=notes,navigation=navigation,sha256=h,video=rel(dest),editVersion=rev)
 wr(ed/'publish.json',preview);wr(ed/'link.json',dict(main=goto,hash=h,review=True,locked=False))
 temp=Z/('preview_'+rev+'.tmp');wr(temp,preview);temp.replace(Z/'preview.json')
 x=sha(nav);r=rd(nav);collection=r['sceneCuts'];row=dict(id='s31-s34-v5',part='ep03',title=title,path=rel(Z))
 prior=[n for n in collection if n['id']==row['id']]
 if not prior:
  collection.insert(next(ix for ix,item in enumerate(collection)if item['id']=='s31-s34-v4'),row)
  f=nav.with_name('review_nav_'+rev+'.tmp');wr(f,r);assert sha(nav)==x;f.replace(nav)
 else:assert prior==[row]
 print(goto,len(items),chapters,duration,flush=True)
if __name__=='__main__':make()
