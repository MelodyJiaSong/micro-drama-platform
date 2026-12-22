from edit3 import *
sys.path.insert(0,str(I.parent/'market_review/recut'))
import viewer
viewer.directory=R/'.audit/adhoc_agents/2026-12-22/ep03-island'
viewer.directory.mkdir(exist_ok=True,parents=True);viewer.work=I
f=T/'EP03.mp4';o=rd(T/'edit.json');sig=sha(f)
pairs=[];frames=T/'review';frames.mkdir(exist_ok=True)
for m in o['markers']:
 a,b=m['frame'],m['stop'];pairs.append((a+b)//2)
for e in o['entries']:
 if e['start']:pairs.extend([e['start']-5,e['start']+e['overlap']+4])
 if e['key']=='ep1_s27_g2':pairs.extend([e['start']+i for i in [218,234,256,270,280,289]])
if 'collect'in sys.argv:
 p=subprocess.Popen(['ffmpeg','-v','error','-threads','5','-i',str(f),'-filter_threads','3','-vf','scale=256:144','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
 keep=set(pairs);hist=[];last=None
 for i in range(o['frames']):
  a=np.frombuffer(p.stdout.read(256*144*3),np.uint8).reshape(144,256,3)
  if i in keep:cv2.imencode('.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,93])[1].tofile(str(frames/(str(i)+'.jpg')))
  lum=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
  hist.append([float(lum.mean()),float(lum.std()),float(np.mean(cv2.absdiff(last,lum))) if i else 0.])
  last=lum
 assert not p.stdout.read() and p.wait()==0
 single=[j for j in range(1,len(hist)-1)if min(hist[j][2],hist[j+1][2])>35]
 black=[j for j,v in enumerate(hist)if v[0]<6 and 15<j<len(hist)-20]
 frozen=[];start=None
 for j,x in enumerate(hist):
  if x[2]<.32 and start is None:start=j
  if x[2]>=.32 and start is not None:
   if j-start>20:frozen.append([start,j])
   start=None
 wr(T/'verified.json',dict(sha=sig,frames=len(hist),single=single,black=black,frozen=frozen))
 print('quality',len(hist),single[:16],black[:12],frozen[:10],flush=True)
assert rd(T/'verified.json')['sha']==sig
pics=[];times=sorted(set(pairs))
for j in range(0,len(times),42):
 name='view_'+sig[:8]+'_'+str(j);rows=[('%.2fs'%(k/24),frames/(str(k)+'.jpg'))for k in times[j:j+42]]
 grid(name,rows,6,246,138);pics.append(I/(name+'.jpg'))
brief='本轮唯一独立观众。上集逍遥在码头听香兰说婶婶出事，跑回客栈。根据第三集正片顺序抽帧和字幕台词，判断是否理解故事、愿意追下去。重点关注救婶动机、门口设局、过海、对战和道具、荷阵击破、雷光、求药到邀约的逻辑与人物连续性。图是不同秒数画面，部分处于短叠化，图片间有未抽到的连续动作。区分确定硬伤和需留意的风险。给证据，以通过或不通过开头，350字以内。不声称看过其余帧或听过录音。不要调用工具。'+chr(10)+'\n'.join('%.2f %s %s'%(m['a'],m['who'],m['text'])for m in o['lines'])
tag='island_cut_'+sig[:16]
viewer.ask(tag,brief,pics);result=rd(I/(tag+'.json'));assert result['source']==sha(result['evidence'])
wr(T/'review.json',dict(sha=sig,result=result))
