from filmcut import *
import filmcut as ed
import concurrent.futures as cf
ed.P=V/'subtitle-fix'
def job(k):
 ed.encode(k)
 if k=='blocking':
  w=ed.fp('cine').with_name('white.mp4');w.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(P/'cine_v2/white.mp4',w)
  ff('-i',ed.fp(k),'-i',w,'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-map','0:a','-c:v','libx264','-threads',10,'-preset','veryfast','-crf','17','-c:a','copy','-pix_fmt','yuv420p','-movflags','+faststart',ed.fp(k).with_name('pair.mp4'))
with cf.ThreadPoolExecutor(3)as pool:list(pool.map(job,['board','cine','blocking']))
for k in ['board','cine','blocking']:
 for p in ed.fp(k).parent.glob('*.mp4'):
  if p.name=='white.mp4':continue
  assert abs(length(p)-T)<.04
  dest=P/p.parent.name/p.name;bak=V/('first_'+p.name)
  if dest.exists() and not bak.exists():shutil.copyfile(dest,bak)
  os.replace(p,dest)
sp.run([sys.executable,'release2.py','board','cine','blocking'],check=True)