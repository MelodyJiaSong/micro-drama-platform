from scout import *
import soundfile as sf,numpy as np,copy
W=I/'island_release'
def trim():
 for tag,pre,skip in [('spring','first_meeting_zl75',0),('master','ep03_island_full',12692)]:
  f=E/'previews'/pre/'preview.json';v=rd(f);bak=W/'before'/pre/'preview.json'
  if not bak.exists():
   bak.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,bak)
  q=rd(bak)
  assert sha(R/q['video'])==q['sha256']
  a,s=sf.read(I/'reeds'/(tag+'.wav'),dtype='float32');assert s==48000
  t=skip*2000
  def ix(n):return t+round(n*s)
  l,r=ix(126.632),ix(127.027)
  # Match the same sustained music by phase before the old voiced attack.
  y=a[l:r].copy();period=min(range(21700,25000,4),key=lambda i:np.mean((a[l-i:l-i+1950]-a[l:l+1950])**2))
  b=a[l-period:r-period].copy();fade=2016
  b[:fade]=y[:fade]*(np.linspace(1,0,fade)[:,None])+b[:fade]*(np.linspace(0,1,fade)[:,None])
  b[-650:]=b[-650:]*(np.linspace(1,0,650)[:,None])+y[-650:]*(np.linspace(0,1,650)[:,None])
  a[l:r]=b
  wav=W/(tag+'_door.wav');sf.write(wav,a,s,subtype='PCM_24')
  tmp=W/(tag+'_door.mp4')
  subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-y','-i',q['video'],'-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart',tmp],check=True)
  info=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams',tmp]))
  assert all(abs(float(z['duration'])-q['duration'])<.036 for z in info['streams'])
  assert len(info['streams'])==2
  digest=sha(tmp);dest=f.parent/('Creek_'+digest[:10]+'.mp4')
  if not dest.exists():tmp.replace(dest)
  assert sha(dest)==digest
  q.update(sha256=digest,video=rel(dest),springCut=3)
  for x in q['items']:
   for k,a in x.items():
    if isinstance(a,str):x[k]=a.replace('是我姥姥。她最讨厌外人了','我姥姥，她最讨厌外人了')
  wr(W/(tag+'_door.json'),q)
  print(tag,period,len(q['items']),digest[:10],flush=True)
def publish():
 for tag,pre in [('spring','first_meeting_zl75'),('master','ep03_island_full')]:
  q=rd(W/(tag+'_door.json'));f=E/'previews'/pre/'preview.json'
  assert sha(f)==sha(W/'before'/pre/'preview.json') or rd(f)==q
  assert sha(q['video'])==q['sha256'] and any('我姥姥，她最讨厌外人了'in x.get('subtitle','')for x in q['items'])
  tmp=f.with_suffix('.new');wr(tmp,q);tmp.replace(f)
if __name__=='__main__':
 if 'publish'in sys.argv:publish()
 else:trim()
