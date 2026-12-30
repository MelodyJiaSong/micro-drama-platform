from ovalstory import *
from collections import defaultdict
import datetime
T=U/'single_wide';Y=E/'previews/ep03_grove_wide_take';N=A/'_internal/review_navigation.json'
def atomic(f,value,before):
 temp=f.with_name(f.name+'.wide-stage');wr(temp,value)
 assert (sha(f)if f.exists()else None)==before
 temp.replace(f)
def publish():
 d=rd(U/'selection.json');v=rd(T/'video.json');probe=rd(T/'decoded.json');rv=rd(T/'watch.json')
 assert v['sha']==probe['sha']==rv['sha']==sha(T/'original.mp4')
 assert rd(U/'tested.json')['board']==rd(U/'viewcheck.json')['board']==d['board']==sha(Z/'audio_preview.json')
 trials=rd(T/'trial.json')['refs'];assert len(trials)==5 and [x['source']for x in trials]==[x['src']for x in d['candidates']]
 assert all(sha(R/x['upload'])==sha(R/x['source'])for x in trials)
 Y.mkdir(exist_ok=True)
 fp=Y/'preview.json';prior=sha(fp)if fp.exists()else None
 assert not prior or rd(fp)['sha256']==v['sha']
 rev=v['sha'][:12];dest=Y/f'trial_{rev}.mp4';st=Y/'_internal'/rev;st.mkdir(exist_ok=True,parents=True)
 if not dest.exists():shutil.copyfile(T/'original.mp4',dest)
 assert sha(dest)==v['sha']
 title='第 3 集 · 林战 · 五图试拍';chapterTitles=rv['chapters'];chapters=[];items=[];counts=defaultdict(int)
 dur=probe['duration'];fr=probe['frames'];times=rd(T/'times.json')+[dur];assert len(times)==fr+1;ht=next(z['height']for z in probe['streams']if z.get('height'))
 for j,(idx,c,l,desc,see)in enumerate(rv['beats']):
  end=rv['beats'][j+1][0]if j+1<len(rv['beats'])else fr
  assert idx<=see<end and (j or idx==0)
  tm=times[idx];stop=times[end];mark=times[see]
  img=st/f'frame_{see:04d}.jpg'
  subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-ss',str(max(mark-.002,0)),'-i',str(dest),'-frames:v','1','-q:v','2',str(img)],check=True)
  assert img.stat().st_size>2000
  if not counts[c]:chapters.append(dict(id=c,title=c.upper()+' · '+chapterTitles[c],t=tm))
  counts[c]+=1;sn='st'+str(counts[c])
  items.append(dict(shot=c+'_'+sn,chapter=c,title=c.upper()+' · '+sn+' · '+l,note=desc,t=tm,end=stop,badge=f'{stop-tm:.2f} 秒',subtitle='',photoAt=mark,image=rel(img)))
 nav=[dict(label=l,href=d[k])for l,k in [('五张位置图','refs'),('Blender 动作版','motion'),('实机 · 扑击与风咒','game')]]
 q=dict(title=title,lang='zh',part='ep03',version=3,tagline=f'{dur:.0f} 秒 · {ht}p · Seedance 原片 · 仅用五张远景位置图',duration=dur,items=items,chapters=chapters,notes=[dict(title='看这次试拍',items=rv['checks']),dict(title='本次输入',items=['K01、K04、K09、K11、K14 只提供场景、落点和距离。未上传白模、人物图、旧片或音频。','保留模型直接生成的画面和同期声。此段只看动作，不替换第三集正片。'])],navigation=nav,sha256=v['sha'],video=rel(dest),editVersion=rev,downloads=[dict(label='下载试拍原片',file=dest.name)])
 atomic(fp,q,prior)
 ns=sha(N);n=rd(N);ls=n['sceneCuts'];row=dict(id='s32-s33-v6',part='ep03',title=title,path=rel(Y))
 if row not in ls:
  assert not any(x['id']==row['id']or x['path']==row['path']for x in ls)
  where=next(j for j,x in enumerate(ls)if x['path'].endswith('/ep03_grove_guard_cut'))
  ls.insert(where,row)
  shutil.copyfile(N,T/('nav_'+ns[:9]+'.json'));atomic(N,n,ns)
 page='/episode-preview?path='+rel(Y)+'&v='+rev
 wr(T/'release.json',dict(page=page,review=sha(fp),title=title,nav=sha(N),timestamp=datetime.datetime.now().isoformat(),sha=v['sha']))
 print(page,len(items),len(chapters))
if __name__=='__main__':publish()
