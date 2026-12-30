from select115 import *
from tools.preview_handoff import check
from copy import deepcopy
import cv2,numpy as np,re
cv2.setNumThreads(2)
def mapping(slots,items):
 chapters={};rows=[]
 for g,s in zip(P['groups'],slots):
  starts=[];loc=s['t0'];m=s['n'];origin=s['origin']
  options=[int(f-origin) for f in s['cuts'] if 4<f-origin<m-4]
  selected=s['adjustments'].get('breaks')
  local=deepcopy(items[s['first']-1:s['last']])
  for j,x in enumerate(local):
   cue=round((24*x['t']-s['expected'][0])*m/(s['expected'][1]-s['expected'][0]))
   if not j:at=0
   elif selected is not None:at=selected[j-1]
   elif len(options)==len(local)-1 and all(b-a>=10 for a,b in zip([0]+options,options+[m])):at=options[j-1]
   else:
    near=[t for t in options if abs(t-cue)<14 and t>starts[-1]+12 and t<m-9]
    at=min(near,key=lambda t:abs(t-cue)) if near else cue
   starts.append(at)
  assert starts[0]==0 and all(r>l for l,r in zip(starts,starts[1:]+[m])),s['key']
  for x,lo,hi in zip(local,starts,starts[1:]+[m]):
   x.update(t=(loc+lo)/24,end=(loc+hi)/24,subtitle='',badge=s['key']+' · Seedance 拍摄样片')
   chapters.setdefault(x['chapter'],x['t'])
   rows.append(x)
 return rows,chapters
def screen(n):
 root=W/('edit%02d'%n)
 f=read(root/'cut.json');movie=root/'cut.mp4';assert sha(movie)==f['hash']
 d=read(out/'preview.json')
 g=deepcopy(P['groups'][:n]);tag=f['hash'][:12];items,chapters=mapping(f['slots'],P['items'])
 dest=scene/('_internal/'+tag);dest.mkdir(exist_ok=True,parents=True)
 pick={round((x['t']+x['end'])*12):x for x in items}
 c=cv2.VideoCapture(str(movie),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
 count=round(f['duration']*24);assert round(c.get(7))==count
 contact=[];two=[]
 for fi in range(count):
  assert c.grab()
  if fi in pick:
   im=c.retrieve()[1];i=len(contact)+1;path=dest/f'still{i:03d}.jpg';assert cv2.imwrite(str(path),im,[1,95]);pick[fi]['image']=rel(path)
   contact.append(cv2.resize(im,(280,158),interpolation=cv2.INTER_AREA))
  if fi in {t for y in f['slots'][1:]for t in (y['t0']-3,y['t0']+2)}:
   two.append(cv2.resize(c.retrieve()[1],(280,158),interpolation=cv2.INTER_AREA))
 c.release()
 def sheets(frames,name,cols,per):
  for z in range(0,len(frames),per):
   block=frames[z:z+per];block+=[np.zeros_like(block[0])]*(-len(block)%cols)
   jpg=np.vstack([np.hstack(block[i:i+cols])for i in range(0,len(block),cols)])
   assert cv2.imwrite(str(root/(name+str(z)+'.jpg')),jpg,[1,94])
 sheets(contact,'frames',5,30);sheets(two,'join',4,24)
 assert len(contact)==len(items)
 destmp=scene/('film_'+tag+'.mp4')
 if not destmp.exists():shutil.copyfile(movie,destmp)
 assert sha(destmp)==f['hash']
 d.update(title='第 3 集 · 荷叶水阵 · '+('只剩最后一尊' if n==35 else '出林试叶'),tagline=f'Seedance 2.5 · 720p · 拍摄样片 · {n} / 35 组 · 未锁片',duration=f['duration'],sha256=f['hash'],editVersion=tag,video=rel(destmp),items=items,chapters=[dict(ch,t=chapters[ch['id']])for ch in d['chapters']if ch['id']in chapters])
 d['seedance'].update(groups=g,cutSha256=f['hash'])
 d['navigation']=[dict(label='对照精简故事板',href='/episode-preview?path='+rel(out)),*d['navigation'][:3]]
 d['notes']=[dict(title='拍摄与剪辑',items=['画面均来自本次 Seedance 实拍风格素材。青年现场说话和三段回忆分轨处理，沿用精简预览的配乐。','回忆里的刻字、空莲蓬和四块暗砖复用前面实际出现过的画面。升桥远景重新取景，桃林石刻末字经跟踪修正。','进度条沿用分镜编号。切到参考模式可查看当时提交的提示词和文件，实际连拍与剪辑取舍以视频为准。'])]
 for k in ('cues','images','spatialPlan'):d.pop(k,None)
 print(check(d))
 save(root/'screen.json',d)
 if 'publish'in sys.argv:
  prior=scene/'preview.json'
  if prior.exists():assert read(prior)['title'].startswith('第 3 集 · 荷叶水阵')
  save(prior,d)
  print('http://127.0.0.1:8766/episode-preview?path='+rel(scene)+'&v='+tag)
if __name__=='__main__':screen(int(sys.argv[1]))
