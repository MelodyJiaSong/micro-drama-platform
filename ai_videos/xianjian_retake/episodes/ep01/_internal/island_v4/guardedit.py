from guardmedia import *
from posttitles import render_srt,fexec
from guestcut import gain,fade,loadf,tick
from inkbank import stock
import soundfile as sf, titlecheck
from scipy.signal import resample_poly
def ff(args,folder=ed):fexec(args,folder)
db=rd(L/'db.json')
pre=[
 ('breakers','b3252f88',0,182,-21.6,'礁外起浪'),
 ('look','b3252f88',182,313,-18.3,'船家提醒'),
 ('bow','14c1cffc',8,120,-24.2,'贴着礁岸'),
 ('dock','869ec2eb',0,52,-20.1,'船靠栈桥'),
 ('rise','869ec2eb',52,109,-20.7,'急着下船'),
 ('step','869ec2eb',109,145,-20.8,'踏上栈桥'),
 ('part','869ec2eb',145,260,-17.4,'临别叮嘱'),
 ('leave','869ec2eb',260,312,-22,'进林'),
 ('moss','52d5af25',152,241,-28.4,'雨落蕨叶'),
 ('paws','52d5af25',241,353,-28.8,'草丛微动'),
 ('halt','ecf60897',0,65,-27.7,'忽然止步'),
 ('cave','ecf60897',65,117,-28.7,'树根下有动静'),
 ('suspicion','ecf60897',117,170,-31,'回头细看'),
 ('eyes','ecf60897',170,216,-29,'叶底的眼睛','crop=976:548:230:88,eq=gamma=1.15,huesaturation=colors=r:saturation=0.28:intensity=0.82:strength=1.35'),
 ('rustle','ecf60897',216,263,-26.1,'躲回叶后'),
 ('advance','3344aa14',0,55,-26,'小心试探'),
 ('wind','3344aa14',55,155,-26.8,'落叶逆风'),
 ('wrong','3344aa14',180,262,-31.6,'追着叶子看'),
 ('bud','97fb4d72',14,127,-27.9,'一堆叶子动了','crop=822:462:456:258'),
 ('grip','3344aa14',262,356,-28.8,'手按刀柄')]
post=[
 ('air','8e1f9045',359,421,-26.6,'缓过一口气'),
 ('light','3f059ca1',453,551,-26,'循声离开'),
 ('path','33abd96d',1,117,-27.4,'沿着湿滑山道'),
 ('boots','8e11a377',1,81,-28.4,'踏过泥泞'),
 ('through','c7403d65',0,69,-25.5,'林尽见光'),
 ('bank','c7403d65',69,165,-23,'踏上干堤'),
 ('pause','c7403d65',165,262,-23.2,'前面的路断了','crop=1032:580:173:13'),
 ('water','c7403d65',262,336,-27.9,'堤下有水'),
 ('edge','093cece9',4,147,-24.4,'看清一片荷叶'),
 ('pearl','093cece9',147,219,-26.4,'露珠滚落'),
 ('pond','093cece9',219,384,-26,'迷雾深处')]
def timing(parts):
 m={};cursor=0
 for piece in parts:
  label,src,l,r,level,name=piece[:6];filters=piece[6]if len(piece)>6 else 'null'
  assert label not in m and 0<=l<r<=db[src]['n'] and abs(db[src]['fps']-24)<.16,piece
  m[label]=dict(id=label,src=src,start=cursor,stop=cursor+r-l,t=cursor/24,end=(cursor+r-l)/24,cut=[l,r],level=level,title=name,vf=filters)
  cursor+=r-l
 return m,cursor
def picture(label,parts):
 m,count=timing(parts);args=[];vf=''
 for i,(k,x)in enumerate(m.items()):
  f=R/db[x['src']]['file'];a,b=x['cut'];x['file']=rel(f);x['sha']=sha(f)
  args+=['-threads',2,'-i',f]
  vf+=f'[{i}:v]trim=start_frame={a}:end_frame={b},settb=1/24,setpts=N,{x["vf"]},scale=1280:720:flags=lanczos,setsar=1,format=yuv420p,settb=1/24,setpts=N[v{i}];'
 vf+=''.join(f'[v{i}]'for i in range(len(m)))+f'concat=n={len(m)}:v=1:a=0,settb=1/24,setpts=N,format=yuv420p[out]'
 old=ed/(label+'.json')
 if old.exists()and rd(old)==m and (ed/(label+'.mp4')).exists():return
 ff([*args,'-filter_complex',vf,'-map','[out]','-an','-c:v','libx264','-threads',7,'-preset','veryfast','-crf',13,'-pix_fmt','yuv420p','-g',24,'-r',24,'-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',label+'.mp4'])
 cap=cv2.VideoCapture(str(ed/(label+'.mp4')));assert int(cap.get(7))==count;cap.release()
 wr(old,m);print(label,count/24,flush=True)
def audio(id):
 p=ed/(id+'.wav')
 if not p.exists():
  ff(['-i',R/db[id]['file'],'-vn','-ar',48000,'-ac',2,'-c:a','pcm_f32le',p])
 return loadf(p)
def guide(parts):
 for key in sorted({p[1]for p in parts}):
  x=audio(key)
  assert np.isfinite(x).all()
def native(label,parts):
 m,n=timing(parts);q=np.zeros((n*2000,2),'f')
 for k,x in m.items():
  f=audio(x['src']);l,h=x['cut'];pad=2700;u=max(0,l*2000-pad);z=min(h*2000+pad,len(f))
  shift=x['start']*2000-l*2000
  u=max(u,-shift);z=min(z,len(q)-shift)
  t=f[u:z].copy()
  if not len(t):continue
  lev=gain(t,x['level']);q[u+shift:z+shift]+=lev*fade(t,.054,.064)
 sf.write(ed/(label+'stem.wav'),q,48000,subtype='FLOAT')
if __name__=='__main__':
 guide(pre+post)
 for k,parts in [('pre',pre),('post',post)]:
  native(k,parts);picture(k,parts)

