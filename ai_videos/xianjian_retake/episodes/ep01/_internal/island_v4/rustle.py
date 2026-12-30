from lake import *
from watchwind import U
import lake, json
base=rd(V/'published.json')
baseh=base['sha256']
assert sha(filmout)==baseh and baseh.startswith('50a84129679e')
step=getsource('ep1_s32_g1');walk=cam('31_g2');g1=cam('31_g1');path=cam('31_st5')
day='eq=brightness=-.036:saturation=.78,colorbalance=bs=.031:rm=-.025'
sprig=U/'underbrush.mp4'
blocks=[
(g1,17,117,'eq=brightness=-.025:saturation=.84,colorbalance=bs=.025:rm=-.025','船头破浪','船头顶着浪，远处的岛岸还隔着一层雨。'),
(cam('31_st2'),0,118,'eq=saturation=.91:brightness=.007','快到了','水花散开，沿岸的竹林终于看得清了。张四的声音从身后传来。'),
(g1,160,94,sea,'贴上栈桥','木船慢慢靠上栈桥。风雨小了，岸上的小路一直通进林子。'),
(walk,0,75,sea,'临别的叮嘱','张四仍在船里，隔着一小段水望着栈桥上的逍遥。'),
(walk,128,112,day,'离开渡口','他转过身，沿湿漉漉的小路往前走，海浪声渐渐远了。'),
(path,0,117,'null','老树下的小路','视线越过石坎和老树根，斜伸出来的枝叶擦过眼前。'),
(step,0,53,'null','脚步停了','踩过湿土。树根旁传来一声窸窣，脚步收住。'),
(sprig,0,82,'eq=gamma=1.24:saturation=.88:brightness=.017,colorbalance=bs=.044:gs=.01:bm=.023','草丛动了一下','草丛近处的蕨叶向下一沉，弹回原处。后面的草却几乎没动。'),
(step,107,42,'null','谁在看我','他屏住气，眼睛往林子里扫，手搭在剑柄上。'),
(step,53,49,'null','反常的落叶','树根边几片落叶突然离地。风从哪边来？')]
marks=np.cumsum([0]+[x[2]for x in blocks]).tolist()
pre=marks[-1];shift=(pre-480)/24;count=total+pre-480
timepoints=[z/24 for z in marks];t=timepoints
drop=t[7]+1.55
shore=t[3]-2.70
# 张四喊完，船靠稳后再叮嘱。远景里两人都能听到对方。
slots=[[5.64,8.82,'瞧前头！快到了。'],*[ [round(a+shore,3),round(b+shore,3),txt]for a,b,txt in speech0 ],[round(drop+.17,3),round(t[9]+.62,3),'（心声）奇怪……怎么总觉得，有什么东西在盯着我？'],*[[round(a+shift,3),round(b+shift,3),txt.replace("怪了……","")]for a,b,txt in wordline[2:]]]
assert all(a[1]<b[0] for a,b in zip(slots,slots[1:]))
cut=blocks+fd[6:];movie3=U/'draft.mp4'
def render():
 if not sprig.exists():
  assert all((U/'grove'/('%03d.png'%i)).exists() for i in range(1,83))
  run(['-framerate',24,'-start_number',1,'-i','grove/%03d.png','-frames:v',82,'-c:v','libx264','-pix_fmt','yuv420p','-crf',10,'-threads',5,'underbrush.mp4'],U)
 assert int(info(sprig)[0]['nb_frames'])==82
 captions('rustle',slots)
 (U/'grove.ass').write_text((W/'rustle.ass').read_text('utf-8-sig').replace('YaHei,37,','YaHei,39,'),'utf-8-sig')
 assert rd(tpath/'preview.json')['sha256']==baseh
 save(U/'before.json',base)
 lake.V=U;lake.current=baseh;lake.fd=cut;lake.total=count;lake.wordline=slots
 frame_cut(U,baseh,cut,count,slots)
def frame_cut(V,current,fd,total,wordline):
 assert rd(tpath/'preview.json')['sha256']==current
 save(V/'before.json',rd(tpath/'preview.json'))
 assert (V/'grove.ass').exists()
 cmd=[];vf=''
 for i,(p,l,n,fx,ti,dt)in enumerate(fd):
  v=next(s for s in info(p)if s.get('width'))
  assert int(v['nb_frames'])>=l+n and int(v['width'])>=1280 and int(v['height'])>=720 and 'crop='not in fx
  cmd+=['-threads','2','-i',p]
  vf+=f'[{i}:v:0]trim=start_frame={l}:end_frame={l+n},settb=1/24,setpts=N,{fx},scale=1280:720:flags=lanczos,setsar=1,format=yuv420p,settb=1/24,setpts=N[z{i}];'
 vf+=''.join(f'[z{i}]' for i in range(len(fd)))+f'concat=n={len(fd)}:v=1:a=0,settb=1/24,setpts=N,subtitles=grove.ass,fade=out:{total-13}:12,format=yuv420p[v]'
 run([*cmd,'-filter_complex_threads',3,'-filter_complex',vf,'-map','[v]','-an','-c:v','libx264','-r','24','-threads',8,'-preset','veryfast','-crf','14','-g','24','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','picture.mp4'],V)
 assert int(info(V/'picture.mp4')[0]['nb_frames'])==total
 save(V/'timing.json',dict(frames=total,shots=[[rel(p),l,n,fx,ti,dt] for p,l,n,fx,ti,dt in fd],voice=wordline,assets=[sha(p)for p,*x in fd]))
def sound():
 dialogue,fx,music=[np.zeros((B*count,2),'f') for _ in range(3)]
 def use(p,at,a,d,level,attack=.08,fade=.22,pan=0):
  v=wav(str(p))[span(a):span(a+d)]
  y=edge(v,attack,fade)*gain(v,level)*np.array([1-max(pan,0),1+min(pan,0)],'f')
  fx[span(at):span(at)+len(v)]+=y
 use(g1,.0,.38,5.14,-28,.12,.45)
 use(cam('31_st2'),4.84,.015,4.92,-26.6,.11,.6)
 use(g1,9.33,3.96,2.82,-30,.42,.82)
 use(walk,14.19,5.83,2.93,-35,.65,.61)
 use(walk,t[4]+.48,5.86,4.11,-25,.38,.31)
 use(path,t[4]-.77,.23,4.48,-32,.71,.94)
 use(path,t[5]-.33,.0,4.88,-28.6,.41,.53)
 use(step,t[6]-.035,.02,2.25,-24,.13,.21)
 use(path,t[6]+1.68,.07,4.49,-35.8,.48,.42)
 use(path,t[7]+1.13,2.94,.93,-25.4,.17,.29,.48)
 use(step,t[8]+.03,4.48,1.59,-28.3,.17,.38)
 use(step,t[9]-.34,5.31,2.51,-28.6,.27,.46)
 # Link the moving leaf to the wide 3D rehearsal, with the whole original game action track intact.
 a=wav(str(V/'ambience.wav'))[480*B:]
 fx[pre*B:]+=edge(a,.29,.054)
 d=edge(wav(str(V/'dialogue.wav'))[:span(5.245)],.49,.055)
 dialogue[span(shore):span(shore)+len(d)]=d
 j=wav(str(game(70)))[:span(28.57+shift)-span(shore+5.70)]
 music[span(shore+5.70):span(28.57+shift)]=edge(j,.009,4.06)*gain(j,-24.2)
 applycurve(music,[(0,0),(t[6],0),(t[7]+.52,-1.4),(t[7]+1.36,-4.2),(t[8]+1.56,-4.2),(t[9]+2.05,-1.75),(t[-1]+4.01,-2.8),(t[-1]+8.36,-1.)])
 a=wav(str(V/'music.wav'))[span(29):]
 music[span(29+shift):]=a
 record=rd(V/'mix.json');tracks=record['music']
 tracks[0].update(start=shore+5.70,end=28.57+shift,ms=len(j)/48,gain=float(gain(j,-24.2)))
 for r in tracks[1:]:
  r['start']+=shift;r['end']+=shift
 for r in record['fx']:r['at']+=shift
 used=[]
 if (U/'aligned.json').exists():
  for data in rd(U/'aligned.json'):
   idx=data['slot'];start,end,words=slots[idx]
   p=R/data['file'];src=wav(str(p))[span(data['start']):span(data['end'])]
   assert sha(p)==data['sha']and words==data['words']
   x=span(start+data.get('delay',.01));assert x+len(src)<=span(end+.18)
   dialogue[x:x+len(src)]+=edge(src,.014,.046)*gain(src,-16.9)
   used.append(idx)
 save(U/'script.json',dict(lines=slots,used=used,voicePending=[k for k in [0,3,4,5,6,7]if k not in used]))
 for n,v in [('music',music),('ambience',fx),('dialogue',dialogue),('full',edge(dialogue+fx+music,.02,.34))]:writewav(U/(n+'.wav'),v)
 save(U/'mix.json',dict(fx=record['fx'],music=tracks,voice=rd(U/'script.json'),audio=sha(U/'full.wav')))
 for j in tracks:
  a=span(j['start']);sample=wav(str(game(j['game'])))[span(.02):span(.27)].flatten()
  new=music[a+span(.02):a+span(.27)].flatten()
  cc=np.corrcoef(sample,new)[0,1];print(j['game'],j['start'],cc);assert cc>.997
def finish():
 run(['-i','picture.mp4','-i','full.wav','-map','0:v:0','-map','1:a:0','-af',f'loudnorm=I=-17.5:TP=-1.9:LRA=10,aresample=48000,alimiter=limit=0.741:level=false:attack=5:release=77:latency=1,apad,atrim=end_sample={count*B},asetpts=N/SR/TB','-c:v','copy','-c:a','aac','-b:a','288k','-movflags','+faststart','draft.mp4'],U)
 crosscheck.Q=U;crosscheck.inspect('shore',movie3,count)
 qc=rd(U/'checkshore.json')
 assert not qc['black']and not qc['holds']
 assert len(rd(U/'mix.json')['fx'])==21
 assert all(r['sha']==sha(R/r['motion'])for r in rd(BR/'handoff.json')['allowedMotion'])
 frames=[fr for a,b in zip(marks,marks[1:]) for fr in [a+2,(a+b)//2,b-3]]+[pre+x for x in (2,74,116,192,306,319,405,566,730,843,915,1100,1410,1441,1484,1524,1550,1595,1637,1644)]
 grid(movie3,[(k,'%05.2f'%(k/24))for k in frames],'shorefull',5,238)
 print(sha(movie3),count,slots,flush=True)
if __name__=='__main__':
 print(marks,t,shift,slots,flush=True)
 if 'video'in sys.argv:render()
 sound()
 if (U/'picture.mp4').exists():finish()

