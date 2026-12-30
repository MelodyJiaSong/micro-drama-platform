from common109 import *
import numpy as np,soundfile as sf
sys.path.insert(0,str(I/'film108'))
from mix108 import samples,integrated,gain,ix,fade,env
from tools.preview_handoff import check
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
H=I/'guard109';d=read(src);f=E/'previews/ep03_grove_final109';f.mkdir(exist_ok=True)
mp=W/'complete.mp4';base=2117*2000
def cut():
 assert read(W/'take.json')['conclusion'].lstrip('*').startswith('通过')
 assert sha(d['video'])==d['sha256']==read(W/'plan.json')['cut']
 for k in keys:assert sha(W/k/'original.mp4')==read(W/k/'video.json')['sha']
 x=sf.read(H/'premix.wav',dtype='float32')[0];z=sf.read(H/'music.wav',dtype='float32')[0][base:]
 a=fade(samples(W/'G10/original.mp4')[:166*2000],.04,.018)
 b=fade(samples(W/'G11/original.mp4')[4*2000:90*2000],.009,.28)
 env(a,[(0,-.6),(.7,-.6),(2.1,.2),(4.4,.4),(6.02,1.3),(6.19,2.7),(6.8,2.7),(6.98,.6)],True)
 b*=gain(2.4)
 native=np.concatenate([a,b]);save(W/'sources.json',dict(native=[read(W/k/'video.json')for k in keys],prefixVideo=sha(d['video']),prefixFrames=2117,music=sha(H/'music.wav')))
 x=x[:2369*2000];z=z[:len(native)];fade(z,0,.68);y=native+z
 y*=gain(-16.9-integrated(y)['LUFS'])
 peaks=maximum_filter1d(np.abs(y).max(1),ix(.045))
 sm=gaussian_filter1d(np.minimum(1.,.815/np.maximum(peaks,.00001))[::48],sigma=5)
 y*=np.interp(np.arange(len(y)),np.arange(len(sm))*48,sm)[:,None]
 # Let the commissioned music cross the old / new boundary without a cut.
 n=ix(.045);fade(x[:base],0,.025);fade(y,.025,.29);x[base:]=y
 sf.write(W/'final.wav',x,48000,subtype='PCM_24')
 print('levels',integrated(x),integrated(y),flush=True)
 graph='[0:v]trim=end_frame=2117,settb=1/24,setpts=N,setsar=1[a];[1:v]trim=end_frame=166,settb=1/24,setpts=N,setsar=1[b];[2:v]trim=start_frame=4:end_frame=90,settb=1/24,setpts=N,setsar=1[c];[a][b][c]concat=n=3:v=1:a=0,settb=1/24,setpts=N,format=yuv420p[v]'
 sp.run(['ffmpeg','-v','error','-nostdin','-y','-filter_complex_threads','4','-threads','4','-i',d['video'],'-i',str(W/'G10/fixed.mp4'),'-i',str(W/'G11/fixed.mp4'),'-i',str(W/'final.wav'),'-filter_complex',graph,'-map','[v]','-map','3:a','-c:v','libx264','-crf','14','-threads','8','-preset','veryfast','-pix_fmt','yuv420p','-g','36','-r','24','-c:a','aac','-b:a','256k','-movflags','+faststart',str(mp)],check=True)
 print(probe(mp));save(W/'final.json',dict(sha=sha(mp),tracks=probe(mp),level=integrated(samples(mp)),inputs=sha(W/'sources.json')))
def publish():
 import cv2
 h=sha(mp);tok=h[:12];assert read(W/'final.json')['sha']==h
 dest=f/('film_'+tok+'.mp4');shutil.copyfile(mp,dest)
 d.update(duration=2369/24,title='第 3 集 · 登岛与林战 · 迎风反击',tagline='正片审看 109 · Seedance 同期对白 · 游戏原曲 · 未锁片',sha256=h,editVersion=tok,video=rel(dest))
 d['seedance']['cutSha256']=h;d['navigation']=[dict(label='取材 · 两次实机暴击',href='/episode-preview?path='+rel(E/'previews/ep03_guard_game109')),dict(label='对照 · 上一版正片',href='/episode-preview?path='+rel(E/'previews/ep03_grove_native108')+'&scene=s33&shot=st4')]
 d['notes']=[dict(title='审看范围',items=['船上出发，到大妖倒地为止，全程使用 Seedance 画面。小妖越过肩头保留全景。','新拍 G10、G11 的声音取自这两条成片。审看时可另切到拍摄资料，白模只在参考区出现。'])]
 folder=f/'_internal'/tok;folder.mkdir(exist_ok=True,parents=True)
 for g in d['seedance']['groups'][-2:]:g['title']=g['title'].replace('待审 · ','已拍 · ')
 edges=[0,44,79,145,166,180,198,205,252]
 notes=['大妖卷起风柱，湿叶从右向左卷过来。','少年横刀顶住来风，被压得几乎跪倒。','他撑着刀，没有离开风路。泥尘渐渐散去。','少年盯着对手，喊出「拼了！」','他蹬地冲向大妖，双手提刀。','他举刀跃起，落向叶冠。','刀落到叶甲上，少年屈膝落地。','叶冠塌下，少年在原地持刀戒备。']
 for n in range(8):
  i=d['items'][43+n];i.update(t=(2117+edges[n])/24,end=(2117+edges[n+1])/24,detail=notes[n],note=notes[n],badge=('G10' if n<4 else 'G11')+' · Seedance 成片')
 d['items'][45]['title']='镜头 46 · 撑到风止'
 c=cv2.VideoCapture(str(mp));assert c.get(7)==2369
 order={round((x['t']+x['end'])*12):i for i,x in enumerate(d['items'])}
 assert len(order)==51
 for j in range(2369):
  ok,frame=c.read();assert ok,j
  if j in order:
   idx=order[j];p=folder/f'still{idx+1:02d}.jpg'
   cv2.imencode('.jpg',frame)[1].tofile(str(p));d['items'][idx]['image']=rel(p)
 c.release()
 print(check(d));save(f/'preview.json',d)
 print(tok)
if __name__=='__main__':
 if 'cut'in sys.argv:cut()
 if 'publish'in sys.argv:publish()
