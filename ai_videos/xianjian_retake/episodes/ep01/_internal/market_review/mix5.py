from plan5 import *
import editing as mix
import scipy.signal
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from screen import ffcmd
from tools import service_request
def start():
 q=read(dest/'s7-s16.json');length=frames(q['duration'])*2000
 talk=np.zeros((length,2),'float32');song=np.zeros_like(talk)
 stems=[]
 def audio(f):
  x,s=sf.read(f,dtype='float32',always_2d=True)
  y=np.repeat(x,2,axis=1)if x.shape[1]==1 else x
  if s!=48000:
   g=math.gcd(s,48000);y=scipy.signal.resample_poly(y,48000//g,s//g,axis=0)
  return y
 def put(buf,x,at):
  st=round(48000*at)
  assert st>=0
  qty=min(len(x),length-st)
  buf[st:st+qty]+=x[:qty]
 for v in read(b/'voices.json'):
  f=root/v['path'];assert finger(f)==v['sha']
  raw=audio(f)
  left=max(0,v['begin']-.147);right=min(len(raw)/48000,v['end']+.177)
  if v['id']=='s8_02':
   cut=round(48000*4.29)
   raw=np.concatenate((raw[:cut],mix.rate(raw[cut:],.92)))
   right=len(raw)/48000
  if v.get('trimmed'):left=v['begin'];right=v['end']
  a=raw[round(left*48000):round(right*48000)].copy()
  if v.get('echo'):
   a=scipy.signal.sosfilt(scipy.signal.butter(2,[240,5200],btype='bandpass',fs=48000,output='sos'),a,axis=0).astype(np.float32)
   z=np.pad(a,((0,12000),(0,0)))
   for delay,gain in [(3470,.135),(6780,.09),(10180,.05)]:z[delay:delay+len(a)]+=a*gain
   a=z
  mix.fades(a,.024,.007 if right>=len(raw)/48000-.02 else .049)
  ms=max(-36,mix.level(a));amp=-20.2-ms
  if v['id'] in ['s7_04','s9_03','s16_08']:amp-=1.6
  if v['id']=='s16_09':amp+=.6
  if v.get('echo'):amp-=2.4
  put(talk,a*mix.amp(amp),v['at']+left)
  stems.append(dict(**v,trim=[left,right],gain_db=amp))
 print('voices',len(stems),mix.loud(talk),flush=True)
 tracks=[];curve={c['id']:c['t'] for c in q['chapters']}
 def pos(n,k=1):return next(r['t']for r in q['items']if r['chapter']=='s'+str(n)and r['shot']=='st'+str(k))
 def tune(f,begin,end,offset,db,fade,note):
  x=audio(f);n=round((end-begin)*48000)
  y=np.take(x,np.arange(round(offset*48000),round(offset*48000)+n),axis=0,mode='wrap')
  gain=db-mix.level(y);mix.fades(y,*fade);put(song,y*mix.amp(gain),begin)
  tracks.append(dict(file=rel(f),sha=finger(f),begin=begin,end=end,source=offset,gain=gain,note=note))
 def music(n,ver):return drama/'_internal/music/arrangements'/('%03d'%n)/ver/'music.wav'
 g31,g49=[root/x['file']for x in old[7]['score']];h=next((ep/'cue/_internal/wood').glob('*.wav'));a=next((ep/'cue/_internal/s1_bedside').glob('*.wav'))
 tune(g31,0,pos(7,9)+1.2,4.5,-33,(.27,1.37),'灶间原曲')
 tune(g49,pos(7,9)-.45,pos(8,7)+.7,1.15,-33,(1.7,2.3),'出门到井台，延续游戏街巷主题')
 tune(a,pos(8,7)-.72,pos(8,9)+.58,7.2,-33.5,(1.85,2),'仙丹传闻，留下末尾的洗衣声')
 tune(h,pos(8,9)-.83,pos(9,8)+.45,26,-34,(1.15,1.18),'街坊与小虎')
 tune(music(49,'B'),pos(9,8)-1.1,pos(10)+.5,0,-32.6,(1.28,1.23),'摇绳歌，沿用原曲的拨弦编配')
 tune(g31,pos(10)-.7,pos(11)+.6,1.6,-33,(1.63,1.37),'丁伯提起婶婶')
 tune(h,pos(11)-.59,pos(12)-.32,4.85,-34.5,(1.42,1.42),'借晒椒打趣')
 tune(a,pos(12)-.59,pos(12,4)+1.4,7.2,-34,(1.43,1.77),'复现井边旋律，引入药铺')
 tune(music(31,'B'),pos(12,4)+.21,pos(13)+.35,0,-35,(1.05,1.5),'话没问出口')
 tune(h,pos(13)-.96,pos(14)+.95,60.2,-34,(1.1,1.77),'香兰邀约')
 tune(g49,pos(14)-.9,pos(15)+.93,2.1,-32.5,(1.55,1.56),'河岸与鱼棚')
 tune(music(49,'B'),pos(15)-.69,pos(16,6)+.32,0,-33.7,(1.34,1.56),'肉案到买果，和孩子们的歌互相呼应')
 tune(a,pos(16,6)-.61,q['duration'],2.8,-32.7,(1.44,2.41),'退去喧闹，落到婶婶身上')
 y=talk+song
 il,tp=mix.loud(y);y*=mix.amp(-16.5-il)
 mx=np.max(abs(y),axis=1);trim=1/np.maximum(1,maximum_filter1d(mx,size=3001)/.744)
 trim=uniform_filter1d(trim,size=2049);y*=trim[:,None];mix.fades(y,.038,.24)
 il,tp=mix.loud(y);print('mix',il,tp,flush=True);assert -18.5<il<-14.3 and tp<-.95
 sf.write(b/'preview.wav',y,48000,subtype='PCM_24')
 save(b/'mix.json',dict(time=stamp(),tracks=tracks,voices=stems,base=rel(b/'preview.wav'),sha=sha(b/'preview.wav'),loudness=il,peak=tp,review='临时对白。来福婶首句使用已审旧录音，后半句略放缓。远程补录状态未知，未重发。'))
 for sid in pages:
  s=read(dest/(sid+'.json'));f=root/s['audio'];a0=0 if sid=='s7-s16'else curve[sid]
  ffcmd('-y','-ss',a0,'-i',b/'preview.wav','-t',s['duration'],'-vn','-c:a','aac','-b:a','224k','-movflags','+faststart',f)
  assert abs(float(probe(f)['streams'][0]['duration'])-s['duration'])<.04
  print(sid,'audio',round(s['duration'],2),flush=True)
if __name__=='__main__':start()

