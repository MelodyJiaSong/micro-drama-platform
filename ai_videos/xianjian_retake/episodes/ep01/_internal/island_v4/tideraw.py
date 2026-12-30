from innsound import *
from tideblocks import O
from scipy.signal import resample_poly
import io,struct
gs=I/'lotus2/guard'
bank=(gs/'Sounds.mkf').read_bytes()
logs=[(int(t),int(k)) for line in (gs/'events.tsv').read_text('utf8').splitlines()for t,_,_,_,_,op,k,*other in [line.split('\t')] if op=='sfx' and 917000<=int(t)<=1000000]
def original_fx(k):
 assert any(i==k for t,i in logs)
 i,j=struct.unpack_from('<2I',bank,4*k)
 x,rate=sf.read(io.BytesIO(bank[i:j]),dtype='float32',always_2d=True)
 x=resample_poly(x,sr,rate,axis=0).mean(axis=1)
 return np.stack([x,x],1)
epath=P/'ep03_grove_playback'
tpath=P/'ep03_shore_and_grove'
use=[(917350,82,'s1','先守住第一扑','小妖叫声 219，刀挡 15。'),(981810,68,'s1','另一侧再扑','第二次扑来，游戏回合中逍遥仍在原地。侧身躲开是本片改编。'),(995205,46,'s2','普通挥刀','出刀声 37 和 1，小怪受击 186。'),(979646,52,'s3','大怪起手','大妖用 258 号叫声起手。'),(980686,55,'s3','旋风打中逍遥','312 号法术触发 101 号风声。实机风柱直接出现在角色处，预演增加了行进过程。'),(984144,93,'s3','大怪扑近','另一轮交锋，大妖改为近身攻击。')]
def play():
 sys.path.insert(0,str(R/'Pal98/_capture'))
 wd=Path.cwd()
 from frames import Frames
 os.chdir(wd)
 a=Frames(gs)
 n=sum(q[1]for q in use)
 buf=np.zeros((n*960,2),'f')
 items=[];remember=[];pos=0;raw=[]
 (epath/'_internal').mkdir(exist_ok=True,parents=True)
 for j,(base,l,ch,name,note) in enumerate(use):
  ids=[a.at(base+20*i) for i in range(l)];assert len(set(ids))>=3
  for z in ids:raw.append(a.frame(z).tobytes())
  img=epath/'_internal'/('game%02d.png'%j);a.still(ids[round(.55*l)]).save(img)
  snd=[(t,k)for t,k in logs if base<=t<base+l*20]
  for t,k in snd:
   start=pos*960+round((t-base)*48)
   sound=original_fx(k);dest=buf[start:start+len(sound)]
   dest+=sound[:len(dest)]
  remember.append(dict(shot=name,t0=base,frames=ids,sound=snd))
  items.append(dict(shot='st%d'%(j+1),t=pos/50,end=(pos+l)/50,image=rel(img),title=name,chapter=ch,detail=note,note=note,badge='%.2f 秒'%(l/50)))
  pos+=l
 a.close()
 buf*=.79/max(abs(buf).max(),.5)
 writewav(O/'play.wav',buf)
 print([(x['shot'],x['sound'])for x in remember])
 save(O/'raw.json',dict(events=sha(gs/'events.tsv'),sounds=sha(gs/'Sounds.mkf'),frames=rel(gs/'frames.dat'),ranges=remember))
 subtitles=[[x['t'],x['end'],x['title']] for x in items if x['chapter']!='s3' or x['title']!='旋风打中逍遥']
 captions('shoresource',subtitles)
 shutil.copy2(W/'shoresource.ass',O/'play.ass')
 cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-s','320x200','-pix_fmt','bgr0','-framerate','50','-i','pipe:0','-i','play.wav','-vf','scale=960:600:flags=neighbor,pad=1280:720:160:26:0x0b141a,subtitles=play.ass,format=yuv420p','-c:v','libx264','-threads','5','-preset','veryfast','-crf','14','-g','25','-c:a','aac','-b:a','224k','-movflags','+faststart','play.mp4']
 subprocess.run(cmd,cwd=O,input=b''.join(raw),check=True)
 save(O/'source_items.json',items)
 print(info(O/'play.mp4'))
if __name__=='__main__':play()
