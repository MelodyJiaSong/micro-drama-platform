from cutlib import *
from concurrent.futures import ThreadPoolExecutor
from viewer import ask
from asr import voicecheck
def release(n):
 name=[None,name1,name2][n];st=d/f'edit{n}';ed=read(st/'edl.json');qc=read(st/'qc.json')
 movie=st/(name+'.mp4');assert sha(movie)==qc['sha'] and not any(qc[k]for k in ('black','silence','freeze'))
 target=ep/'previews'/name;images=target/'_internal/frames';images.mkdir(exist_ok=True,parents=True)
 shutil.copy2(movie,target/movie.name)
 for f in ('edl.json','mix.json','qc.log','qc.json','zh.srt'):shutil.copy2(st/f,images.parent/f)
 marks=ed['marks']
 def card(pair):
  m,nd=pair;end=nd['t'];pic=images/(m['shot']+'.webp')
  ffcmd('-y','-ss',round(m['photoAt'],4),'-i',movie,'-map','0:v','-frames:v','1','-quality',93,pic)
  assert pic.stat().st_size>1500
  m.update(end=end,badge=('%.2f 秒'%(end-m['t'])),subtitle='　'.join(x for l,r,x in ed['subs']if m['t']<=l+.15*(r-l)<end),image=rel(pic),note=m['detail'])
 with ThreadPoolExecutor(4)as pool:list(pool.map(card,zip(marks,marks[1:]+[{'t':ed['duration']}])))
 title=['','S1 · 木头剑 · 追影与梦醒','S2 · 五百文 · 客栈来客'][n]
 q=read(activeFilm/'preview.json')
 q.update(title=title,tagline='第 1 集 · Seedance 720p · 剪辑审看',video=rel(target/movie.name),duration=ed['duration'],items=marks,chapters=[dict(t=0,id='s'+str(n),title=title)],version=name,sha256=qc['sha'],notes=[],links=[dict(label='本场有声故事板',href='/episode-preview?path='+rel(entry if n==1 else src2)+'&audio=1')])
 save(d/(name+'.json'),q)
 print(name,stamp(),flush=True)
def watch(n):
 st=d/f'edit{n}';mov=st/([None,name1,name2][n]+'.mp4')
 tr=voicecheck('final'+str(n),mov);print('transcript',n,len(tr['text']),flush=True)
def reviewcut():
 files=[]
 for n,a,dur,rate,k in [(1,0,33,1,'chase'),(1,33,32,1,'wake'),(1,65,8,3,'sleeve'),(1,73,23,1.5,'stay'),(1,96,33,1,'floor'),(2,0,33,1,'welcome'),(2,33,31,1,'coins')]:
  sheet(d/f'edit{n}/picture.mp4',k,a,dur,rate,214,6);files.append(d/'screen'/f'{k}.jpg')
 prompt='作为唯一独立审片观众，这是连续两场的成片抽帧和实际配音字幕。只看画面和叙事衔接，不推测音质。开场追击梦醒，婶婶第一次放下手，再次担心他要离开时整理他的领子，他安慰，接着她把手放下。第二场三位客人入住，逍遥收赏钱后却又被使唤，醉汉待在门口尚未交涉。检查是否能看懂，是否有直接破坏观感的接戏问题。区分阻断问题和建议。给出明确通过或不通过，200字以内。不使用工具。'+''.join((d/f'edit{n}/zh.srt').read_text('utf8')for n in (1,2))
 ask('inn_final_a_'+sha(d/'edit1/qc.json')[:7]+sha(d/'edit2/qc.json')[:7],prompt,files)
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:
  tasks=[pool.submit(reviewcut),pool.submit(watch,1),pool.submit(watch,2)]
  for i in (1,2):release(i)
  for task in tasks:task.result()
