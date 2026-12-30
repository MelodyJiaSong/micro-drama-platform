from airmedia import *
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import re
carry=216
src=s0['items']
M=U/'special.json'
def soundpond():
 # Use the mixed dialogue with the editorial trim at the gate. Add nine seconds of music and spatial water perspective.
 mix,s=sf.read(I/'island_release/spring_door.wav',dtype='float32')
 assert s==48000 and len(mix)==4268*B
 x=17*sr;b=carry*B;ov=sr*2
 y=np.zeros((len(mix)+b,2),'f')
 y[:x+ov]=mix[:x+ov];y[x:x+ov]*=np.linspace(1,0,ov)[:,None]
 y[x+b-ov:]=mix[x-ov:];y[x+b-ov:x+b]*=np.linspace(0,1,ov)[:,None]
 music=wav(score(77,'A'))[x:x+b]
 y[x:x+b]+=edge(music,2,2)*gain(music,-27)
 water=wav(files['38_g1'])
 for u,v,d,lv in [(.14,16.56,1.73,-29),(6.17,17.81,2.47,-31),(2.24,19.44,2.91,-26),(.11,22.21,1.76,-23),(4.08,23.95,1.37,-20),(5.76,25.34,1.45,-24),(7.27,31.8,1.6,-27),(4.73,33.6,1.72,-28),(8.13,35.7,1.13,-23),(7.97,37.9,1.22,-24),(8.2,38.93,1.09,-22)]:
  a=water[round(u*sr):round((u+d)*sr)]
  j=round(v*sr);y[j:j+len(a)]+=edge(a,.12,.2)*gain(a,lv)
 # A short gust lifts the loose cloth. Footsteps retreat before the empty bank.
 cloth=wav(files['32_g1'])[int(6.7*sr):int(7.45*sr)]
 y[round(42.45*sr):round(42.45*sr)+len(cloth)]+=edge(cloth,.05,.2)*gain(cloth,-27)
 for n,t in enumerate([70.78,71.16,71.59,72.12]):
  f=water[int(5.22*sr):int(5.53*sr)]
  y[round(t*sr):round(t*sr)+len(f)]+=edge(f,.015,.08)*gain(f,-23-n*2.5)
 y*=min(1,.94/np.max(np.abs(y)))
 sf.write(W/'pond.wav',y,s,subtype='PCM_24')
def shots(early=False,test=False):
 lookup={}
 base=rd(M)['frames']
 assert base==[[8,13,15,17]]+[list(range(i,i+4)) for i in range(32,60,4)]
 for j,ids in enumerate(base):
  if early and j or test and j>3:break
  pic=U/('m%02d.png'%j)
  if j==5 and (Z/'bottle.png').is_file():pic=Z/'bottle.png'
  if j==7 and (Z/'promise.png').is_file():pic=Z/'promise.png'
  if j==0 and (Z/'brow.png').is_file():pic=Z/'brow.png'
  if (W/'overrides.json').exists():pic=R/rd(W/'overrides.json').get(str(j),rel(pic))
  assert pic.exists(),pic
  for n,k in enumerate(ids):lookup[k]=(pic,n)
 if (Z/'breeze.png').exists():
  for j,k in enumerate([10,11,16,14]):lookup[k]=(Z/'breeze.png',j)
  lookup[12]=lookup[16]
 else:
  lookup[11]=(R/src[11]['image'],None);lookup[12]=(R/src[16]['image'],None)
  lookup[14]=(R/src[18]['image'],None);lookup[16]=(R/src[5]['image'],None)
 result=[];idx=Counter();ticks=0
 def add(i,d,asset=None,title=None,detail='',cue=None,first=0):
  nonlocal ticks
  old=src[i];c=old['chapter'];idx[c]+=1;shot=idx[c]
  text=old.get('subtitle','')if cue==None else cue
  name=title or old['title'].split(' · ',2)[-1]
  raw,cell=asset if asset else (R/s0['video'],None)
  img=meet/'_internal'/(c+'_st%02d.png'%shot)
  line=fc('s',ticks,ticks+d,name,c,shot,img,text,detail or name)
  start=round(old['t']*24)+first
  result.append(dict(source=rel(raw),cell=cell,idx=i,start=start,d=d,entry=line,frame0=ticks))
  ticks+=d
 for i,x in enumerate(src):
  if early and i>=12 or test and i>=44:break
  n=round((x['end']-x['t'])*24)
  if i==5:add(5,72,(Z/'water.png',0),'桃雾里一截青苔桩','越过花枝，看见岸边树桩、泉池和放在岸上的蓝衫。','')
  if i==5:
   add(5,n,(Z/'water.png',0),'靛蓝外衫与白花簪','沿树桩切近，盘扣和白色花簪清楚可辨。','');continue
  if i==7:add(7,52,(Z/'water.png',1),'木瓢舀起一片花瓣','木瓢从清水里捞起落花，水珠溢出边沿。','')
  if i==8:
   add(8,92,(Z/'water.png',2),'泉中净发','只取侧脸。她合上眼，水珠从湿发梢落下。','')
   add(8,43,(Z/'water.png',3),'石径传来脚步','先听见石子轻响，再见她睁眼。','')
   add(8,n-43,lookup[8],'她在听','她听见了第二声，目光转向画左。','')
   continue
  if i==9:
   add(9,n,(R/x['image'],None),'逍遥慌忙背过身','先避开视线，再背过身。');continue
  if i==10:add(i,n,lookup.get(i),'风掀起外衫','树桩在他左前方，浅沟边的衣角正往下滑。');continue
  if i==11:add(i,n,lookup[i],'伸手接住蓝衫','他背对泉水，接住将要滑下的衣服。');continue
  if i==12:add(i,n,lookup[i],'衣物放回原处','灵儿抬眼时，外衫已经重新摆到白花簪旁。','');continue
  if i==14:add(i,n,lookup[i],'空手求丹','他双手已空，仍背对池水，急着表明来意。');continue
  if i==16:add(i,n,(Z/'breeze.png',2),'蓝衫与花簪都在','确认没有拿走任何东西。');continue
  if i==20:add(i,n,None,'树桩空了','给观众看树桩。逍遥在远处背对泉水，听见一阵渐远的脚步声。');continue
  if i==22:add(i,n,None,'低头走回树桩','脚步声已远，他呼唤无人答，低头转身，走近才发现人已经离开。');continue
  if i==44:add(i,n,lookup[i],'他想先拜观音','逍遥看见浮雕，举手要拜。');continue
  if i==56:add(i,n,lookup[i],'出岛的海门','她扭头看向窗外，海门外有一艘小船。这里的门是岛界。');continue
  if i==49:add(i,n,lookup[i],'她讲明服法','取回丹药，低声交代服法。');continue
  if i==50:add(i,n,lookup[i],'双手接药','药在两人手里交接。');continue
  add(i,n,lookup.get(i))
 if test:assert len(result)==48 and ticks==3178;return result
 assert (ticks==4484 and len(result)==64) if not early else (ticks==1133 and len(result)==16)
 return result
def render(test=False):
 soundpond()
 roll=shots(test=test);wr(W/'board_edit.json',roll)
 inputs={z['source']:sha(z['source']) for z in roll}
 body=rd(I/'reeds/pondplan.json')
 words=body['cues']+[[a+167/24,b+167/24,c] for a,b,c in rd(P/'first_meeting_zl75/_internal/edits.json')['subs']if a>=77.04]
 fixed=[]
 for a,b,t in words:
  if not(30.33<=a<57.5 or a>=84):continue
  if t.startswith('是我姥姥'):a+=.145
  t=t.replace('是我姥姥。她最讨厌','我姥姥，她最讨厌').replace('只问一句。问完就还。','先把衣裳放好，再问她。').replace('拿人家的东西求人，真糊涂。','糟了，她一定是误会了。')
  if t.startswith('（心声）可这岛上')and not (Z/'breeze.png').is_file():continue
  fixed.append((a+9,b+9,t))
 captions('pool',fixed)
 wr(W/'subtitles45.json',fixed)
 # All original moving shots, including the seven lightning cues, stay in their original order and speed.
 plan=[];v=R/s0['video'];assert inputs[rel(v)]==s0['sha256']
 for j,x in enumerate(roll):
  if x['source']==rel(v)and plan and plan[-1][0]==rel(v) and plan[-1][1]+plan[-1][2]==x['start']:
   plan[-1][2]+=x['d'];plan[-1][3].append(x);continue
  plan.append([x['source'],x['start'],x['d'],[x]])
 bits=W/'slices';bits.mkdir(exist_ok=True)
 def render_one(job):
  i,item=job;src0,offset,n,xs=item;outfile=bits/('part_%03d.mp4'%i)
  cache=outfile.with_suffix('.ok.json')
  sig=[3,inputs[src0],offset,n,xs[0]['cell'],xs[0]['frame0']]
  if cache.exists() and rd(cache)==sig and all(Path(x['entry']['image']).exists()for x in xs)and outfile.exists():return outfile
  if src0==rel(v):
   args=['-ss',f'{offset/24:.7f}','-i',src0]
   vf='setpts=PTS-STARTPTS,fps=24,setsar=1'
   for x in xs:shutil.copy2(src[x['idx']]['image'],R/x['entry']['image'])
  else:
   x=xs[0];cell=x['cell'];args=['-i',src0]
   base=''
   if cell!=None:base=f'crop=floor(iw/2)-12:floor(ih/2)-12:floor(iw/2)*{cell%2}+6:floor(ih/2)*{cell//2}+6,'
   if cell!=None and x['idx'] in [8,13,15,17] and Path(src0).name=='m00.png':
    base+='crop=trunc(iw*0.68/2)*2:trunc(ih*0.68/2)*2:(in_w-out_w)/2:(in_h-out_h)*0.43,'
   if x['idx']==5 and x['d']!=72:base+='crop=trunc(iw*.53/2)*2:trunc(ih*.53/2)*2:(in_w-out_w)*.67:(in_h-out_h)*.41,'
   if x['idx']==9:base+='crop=trunc(iw*.48/2)*2:trunc(ih*.48/2)*2:(in_w-out_w)*.365:(in_h-out_h)*.56,'
   if x['idx']==16:base+='crop=trunc(iw*.59/2)*2:trunc(ih*.59/2)*2:(in_w-out_w)*.96:(in_h-out_h)*.53,'
   base+='scale=1600:900:force_original_aspect_ratio=increase:flags=lanczos,crop=1600:900,setsar=1'
   run([*args,'-vf',base,'-frames:v',1,'-threads','1',x['entry']['image']],R)
   args=['-i',x['entry']['image']]
   zoom='1.008+0.039*(1-cos(PI*on/%d))/2'%n if i%3 else '1.042-0.031*(1-cos(PI*on/%d))/2'%n
   vf="scale=3200:1800:flags=bicubic,zoompan=z='"+zoom+"':x='(iw-iw/zoom)*0.5':y='(ih-ih/zoom)*0.45':d="+str(n)+":s=1280x720:fps=24,setsar=1"
  run(['-threads','2',*args,'-vf',vf+',format=yuv420p','-an','-frames:v',n,'-c:v','libx264','-threads','2','-preset','veryfast','-crf','14','-g',36,outfile],R)
  assert int(info(outfile)[0]['nb_frames'])==n, (i,n)
  wr(cache,sig)
  return outfile
 with ThreadPoolExecutor(3)as pool:chunks=list(pool.map(render_one,enumerate(plan)))
 if test:
  print('test shots',len(roll),flush=True);return
 (W/'reel.txt').write_text('\n'.join("file 'slices/"+f.name+"'" for f in chunks),'utf8')
 assert (Z/'view.png').is_file()
 inputs[rel(Z/'view.png')]=sha(Z/'view.png')
 vf='[0:v]settb=1/24,setpts=N[main];[2:v]scale=3200:1800,zoompan=z=1+0.00065*on:x=(iw-iw/zoom)/2:y=(ih-ih/zoom)/2:d=68:s=1280x720:fps=24,settb=1/24,setpts=N+4183[island];[main][island]overlay=eof_action=pass:repeatlast=0:enable=between(n\\,4183\\,4250),subtitles=pool.ass,fade=out:st=186.25:d=0.55,format=yuv420p[final]'
 run(['-f','concat','-safe','0','-i','reel.txt','-i','pond.wav','-i','art/view.png','-map','[final]','-map','1:a','-filter_complex',vf,'-c:v','libx264','-threads',6,'-g',36,'-crf','15','-preset','veryfast','-c:a','aac','-b:a','224k','-movflags','+faststart','spring.mp4'])
 hits=[n+carry for n in body['hits']]
 assert len(hits)==7 and hits[-1]<next(z['frame0'] for z in roll if z['idx']==32)
 wr(meet/'_internal/edits.json',dict(source=inputs,shots=roll,hits=hits,add=carry,identity=sha(fold('c34')/'赵灵儿正侧面选角第一轮/LY45.png'),views=sha(U/'full.png')))
 publish(meet,W/'spring.mp4',[x['entry']for x in roll],'桃花泉初遇 · LY45','听见泉水，看到岸上的蓝衫。风掀衣角，他帮忙接住，刚还回去就听到一声质问。',{x['id']:x['title']for x in s0['chapters']},['LY45 的正脸、两侧面和蓝白造型用于本版故事板。人物以眼神、湿发和脸部近景呈现。','实机的七声雷保留原相对间隔。她取回外衫后离开，雷声停止，才在他面前现身。','这是有声故事板。人物试镜声音和现有配乐用于审看片段。'],[('游戏素材 · 桃花泉与雷咒',game),('第三集完整连看',whole),('林战白模',ash)])
if __name__=='__main__':render('test'in sys.argv)
