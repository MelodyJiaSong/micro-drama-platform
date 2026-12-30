"""编码试放一段有切点的逐帧原动画，包含两种绘制来源，检查源帧数和显示时钟。"""
from reelsN import *
import time
for k in ('cinema','ink'):
 shots=tl[9:12];ft=sum(q['frames']for q in shots)
 pics=[p for q in shots for p in sequence(q,k)]
 assert len(pics)==ft
 out=V/'qc'/('encoding-'+k+'.mp4');t0=time.time()
 vf=transform+',fps=24,ass=dialogue.ass,fade=t=in:s=0:n=12,fade=t=out:s='+str(ft-24)+':n=24'
 cmd=['ffmpeg','-y','-loglevel','error','-xerror','-nostdin','-filter_threads','5','-threads','4','-framerate','24','-f','image2pipe','-vcodec','mjpeg','-i','pipe:0','-i',str(V/'soundtrack_E.m4a'),'-map','0:v:0','-map','1:a:0','-vf',vf,'-t',str(ft/24),*base_opts,'-threads','12','-preset','fast','-crf','15','-g','48','-c:a','copy',str(out)]
 with sp.Popen(cmd,cwd=V,stdin=sp.PIPE) as p:
  for pp in pics:p.stdin.write(streamcheck(pp))
  p.stdin.close();assert p.wait()==0
 print(k,round(time.time()-t0,1),'seconds',check(out,ft,True,full=True))
 pts=json.loads(sp.check_output(['ffprobe','-loglevel','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp','-of','json',str(out)]))['frames']
 assert [f['best_effort_timestamp']for f in pts]==[n*1000 for n in range(ft)]
 print('序列计时通过',k,ft)
