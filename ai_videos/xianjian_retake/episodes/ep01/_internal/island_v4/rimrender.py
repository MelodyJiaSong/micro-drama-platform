from rimmix import *
import cv2
cv2.setNumThreads(1)
def split(key):
 base=out if key>='p' else I/'first_light/sheets'
 f=base/(key+'.png')
 if not f.exists():return False
 v=rd(base/(key+'.json'));assert v['prompt']==plans[key][1]
 assert all(sha(R/x)==dig for x,dig in v['refs'].items())
 im=cv2.imread(str(f));h,w=im.shape[:2]
 assert 1.70<w/h<1.90
 def mid(m):
  h,w,c=m.shape;j=h//2
  delta=np.abs(np.diff(m[j-42:j+43].astype('f'),axis=0)).mean(axis=(1,2))
  return int(delta.argmax()+j-41)
 x,y=mid(im.transpose(1,0,2)),mid(im)
 print(key,w,h,x,y,flush=True)
 assert abs(x-w//2)<35 and abs(y-h//2)<25
 saved=[]
 for i in range(4):
  src=frames/(key+str(i+1)+'.png')
  l,r=(0,x)if i%2==0 else (x,w)
  top,bottom=(0,y)if i<2 else (y,h)
  unit=min((r-l-8)//16,(bottom-top-8)//9)
  width=unit*16;height=unit*9
  a=(l+r-width)//2;b=(top+bottom-height)//2
  if not src.exists():
   run(['-i',f,'-filter:v',f'format=rgb24,crop=w={width}:h={height}:x={a}:y={b}:exact=1','-frames:v',1,'-threads',1,src])
  assert np.array_equal(cv2.imread(str(src)),im[b:b+height,a:a+width]),src
  saved.append(dict(file=rel(src),sha=sha(src),rect=[a,b,width,height]))
 wr(frames/(key+'.json'),dict(key=key,source=rel(f),sha=sha(f),rects=saved,usage='review-only'))
 return True
def generate():
 sources={};rows=[];args=[];subs=''
 for k in sorted({x['id'][0]for x in items}|{'x','z'}):
  assert split(k),k
  sources[k]=rd(frames/(k+'.json'))
 n=len(items);outlist=[]
 for i,it in enumerate(items):
  p=R/it['image'];d=round((it['end']-it['t'])*24)
  assert sha(p)==sources[it['id'][0]]['rects'][int(it['id'][1])-1]['sha']and p.suffix=='.png'
  args+=['-threads',1,'-framerate',24,'-i',p]
  subs+=f'[{i}:v:0]scale=1280:720:flags=lanczos,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop={d-1},trim=end_frame={d},settb=1/24,setpts=N[v{i}];'
  outlist.append(f'[v{i}]')
 subs+=''.join(outlist)+f'concat=n={n}:v=1:a=0,settb=1/24,setpts=N,subtitles=speech.ass,fade=out:{N-19}:18,format=yuv420p[v]'
 wr(U/'sources.json',dict(sheets=sources,pictures=[k['image']for k in items],sound=rd(U/'score.json'),frames=N,approval='review-only',modelInputs=[]))
 run([*args,'-filter_complex',subs,'-map','[v]','-an','-r',24,'-threads:v',7,'-c:v','libx264','-crf',14,'-tune','stillimage','-preset','veryfast','-g',24,'-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','artwork.mp4'])
 wr(U/'timing.json',dict(shots=sha(U/'shots.json'),captions=sha(U/'speech.ass'),picture=sha(U/'artwork.mp4')))
def combine():
 v=rd(U/'timing.json');assert v['picture']==sha(U/'artwork.mp4')and v['shots']==sha(U/'shots.json')and v['captions']==sha(U/'speech.ass')
 run(['-i','mix.wav','-vn','-af',f'loudnorm=I=-18:TP=-2:LRA=11,aresample=48000,alimiter=limit=.72:level=false:attack=6:release=78:latency=1,apad,atrim=end_sample={N*B},asetpts=N/SR/TB','-ar',48000,'-c:a','aac','-b:a','288k','-movflags','+faststart','listen.m4a'])
 run(['-i','artwork.mp4','-i','listen.m4a','-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart','review.mp4'])
def test():
 f=U/'review.mp4';v=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,nb_frames,avg_frame_rate,duration','-of','json',f]))['streams']
 assert all(abs(float(u['duration'])-N/24)<.002 for u in v)and int(v[0]['nb_frames'])==N and v[0]['avg_frame_rate']=='24/1'
 raw=np.frombuffer(subprocess.check_output(['ffmpeg','-xerror','-v','error','-threads','4','-i',f,'-vf','scale=128:72:flags=area','-an','-pix_fmt','gray','-f','rawvideo','-']),np.uint8).reshape(-1,72,128)
 assert len(raw)==N and min(x.max()for x in raw[:-18])>35
 assert len(set(sha(R/x['image'])for x in items))==len(items)
 match=[];photos={}
 for item in items:
  p=R/item['image'];src=cv2.resize(cv2.imread(str(p),0),(128,72),interpolation=cv2.INTER_AREA)[:56,:].flatten()
  l,r=(round(item[k]*24)for k in ('t','end'));d=[l+1,(l+r)//2,min(N-20,r-2)]
  score=min(float(np.corrcoef(raw[i,:56].flatten(),src)[0,1]) for i in d)
  assert score>.95,(item['id'],score)
  match.append(round(score,5));photos[item['id']]=p
 assert len(rd(U/'sources.json')['pictures'])==len(items)
 assert len(rd(U/'score.json')['fx'])>=38
 assert all(Path(p).suffix=='.png'and 'rim/frames/'in p and 'render'not in p for p in rd(U/'sources.json')['pictures'])
 sheet(photos,'rimall',5,210,133)
 a=read(U/'listen.m4a');assert abs(len(a)-N*B)<1025 and abs(a).max()<1
 checks=dict(video=sha(f),frames=len(raw),duration=N/24,audio=sha(U/'listen.m4a'),source=sha(U/'sources.json'),story=sha(U/'shots.json'),count=len(items),corr=match,peak=float(20*np.log10(abs(a).max())),streams=v)
 wr(U/'quality.json',checks);print(N,len(items),min(match),checks['peak'],sha(f),flush=True)
if __name__=='__main__':
 if 'partial'in sys.argv:
  for k in plans:split(k)
 elif 'check'in sys.argv:test()
 else:
  board();cutmix()
  if not 'mux'in sys.argv:generate()
  combine();test()

