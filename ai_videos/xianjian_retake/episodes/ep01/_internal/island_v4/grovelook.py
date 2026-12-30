from posttitles import *
import sys
H=I/'rim/film';VS=H/'cut';VS.mkdir(exist_ok=True)
ids=list(rd(H/'scope.json')['packs']);ids=sorted(ids)
def info(k):return rd(H/f'ledger/{k}.json')
def video(k):return R/info(k)['path']
def key(n):
 if isinstance(n,int):return ids[n]
 return 'ep1_s'+str(n)
def snap(k,step=24,start=8):
 kp=k[5:];dest=VS/(kp+'.jpg')
 if dest.exists():return
 v=video(k);assert sha(v)==info(k)['sha']
 cap=cv2.VideoCapture(str(v),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,3]);n=int(cap.get(7));fr=sorted({2,n-4,*range(start,n-7,step)})
 w=258;h=164;cols=4
 grid=np.zeros((((len(fr)+cols-1)//cols)*h,cols*w,3),np.uint8);last=None;dif=[];dis=[]
 for j in range(n):
  ok,pix=cap.read();assert ok
  v2=cv2.resize(pix,(128,72),interpolation=cv2.INTER_AREA).astype('float32')
  if last is not None:dif.append(round(float(np.mean(np.abs(last-v2))),3))
  last=v2
  if j in fr:
   no=fr.index(j);yy=no//cols*h;xx=no%cols*w
   grid[yy:yy+144,xx:xx+256]=cv2.resize(pix,(256,144),interpolation=cv2.INTER_AREA)
   cv2.putText(grid,f'{kp}    {j}   {j/24:.2f}',(xx+3,yy+158),cv2.FONT_HERSHEY_SIMPLEX,.425,(230,230,230),1,cv2.LINE_AA)
 cap.release()
 cuts=sorted([j for j,d in enumerate(dif,1)if d>22 and d>2.5*np.median(dif[max(0,j-7):j+5])])
 fexec(['-i',v,'-vn','-ar',48000,'-ac',2,'-c:a','pcm_f32le',VS/(kp+'.wav')])
 wr(VS/(kp+'.json'),dict(key=k,sha=sha(v),n=n,cuts=cuts,dif=dif))
 cv2.imwrite(str(dest),grid,[cv2.IMWRITE_JPEG_QUALITY,91])
 print(k,n,cuts,flush=True)
def asr(k):
 from islandadr import invoke,mc,RequestLog,save
 kp=k[5:];f=VS/(kp+'_track.mp3');v=VS/(kp+'_words.json');log=VS/(kp+'_asr.json')
 if not v.exists()and not log.exists():
  fexec(['-i',video(k),'-vn','-ar',24000,'-ac',1,'-b:a','128k',f])
  args=['transcribe','--audio',str(f),'--out',str(v),'--authorization','用户要求第三集林战和第二集码头求船台词修正，核对表演、说话内容和时点']
  save(log,dict(argv=args,source=RequestLog.file(f),target=rel(v)))
  invoke('creation transcribe',rd(log),lambda:mc.provider_cli('creation',args))
 if v.exists():print(k,str(rd(v)['actual_transcription'].get('text'))[:190],flush=True)
if __name__=='__main__':
 import time
 seen=set()
 for idx0 in range(100):
  for k in ids:
   if k in seen or not (H/f'ledger/{k}.json').exists():continue
   state=info(k)['status']
   if state in ['failed','check']:seen.add(k)
   if state!='stored':continue
   snap(k,17 if k in ids[6:12]else 24);seen.add(k)
   if k in ids[:3]:
    try:asr(k)
    except Exception as e:print(k,'ASR waiting',str(e)[:130],flush=True)
  if len(seen)==len(ids) or 'loop'not in sys.argv:break
  time.sleep(15)
