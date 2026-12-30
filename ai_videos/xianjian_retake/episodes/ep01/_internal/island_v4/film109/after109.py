from common109 import *
import numpy as np,cv2,re
A=W/'after';A.mkdir(exist_ok=True)
T=I/'production45';F=T/'assembly/finish'
out=E/'previews/ep03_after_grove109'
out.mkdir(exist_ok=True)
walk=read(E/'previews/ep03_grove_guard_cut/preview.json')
bridge=read(E/'previews/ep03_grove_action108/preview.json')
orig=read(E/'previews/ep03_landfall/preview.json')
a0=2862;a1=3218;b0=3616;b1=3927;haul=round((b1-b0)*24/30)
start=4835
n1=a1-a0
lead=n1+haul
length=17607-start+lead
def run(*args):
 sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-nostdin','-filter_threads','4','-filter_complex_threads','4',*map(str,args)],cwd=A,check=True)
def picture():
 assert all(sha(v['video'])==v['sha256']for v in [walk,bridge,orig])
 ll=(F/'order.txt').read_text('utf8').splitlines()[8:]
 assert 'ep1_s34_g1' in ll[0] and len(ll)==29
 assert all(Path(i[6:-1]).is_file() for i in ll)
 (A/'order.txt').write_text('\n'.join(ll)+'\n','utf8')
 params=['-ss',a0/24,'-threads',3,'-i',R/walk['video'],'-ss',b0/30,'-threads',3,'-i',R/bridge['video'],'-threads',4,'-f','concat','-safe',0,'-i','order.txt']
 gr=f'[0:v]trim=end_frame={n1},setsar=1,settb=1/24,setpts=N,format=yuv420p[p];[1:v]fps=24,trim=end_frame={haul},scale=1280:720:flags=lanczos,setsar=1,settb=1/24,setpts=N,format=yuv420p[q];[2:v]setsar=1,settb=1/24,setpts=N[seq0];'
 edits=[row for row in read(F/'patches.json')if row[0]>=start]
 for j,(t,count,path,offset,fx,h) in enumerate(edits):
  assert sha(path)==h
  t-=start;params+=['-threads',2,'-i',R/path]
  gr+=f'[{j+3}:v]fps=24,trim=start_frame={offset}:end_frame={offset+count},setpts=PTS-STARTPTS,{fx},scale=1280:720:flags=lanczos,format=yuv420p,setsar=1,settb=1/24,setpts=N+{t}[e{j}];[seq{j}][e{j}]overlay=eof_action=pass:repeatlast=0:enable=between(n\\,{t}\\,{t+count-1}),settb=1/24,setpts=N[seq{j+1}];'
 gr+=f'[p][q][seq{len(edits)}]concat=n=3:v=1:a=0,settb=1/24,setpts=N,fade=in:0:6,fade=out:{length-20}:19,format=yuv420p[vid]'
 print('starting',n1,haul,length,flush=True)
 run(*params,'-filter_complex',gr,'-map','[vid]','-an','-r','24','-fps_mode','cfr','-c:v','libx264','-threads',9,'-preset','veryfast','-crf',15,'-g',48,'-pix_fmt','yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-progress','progress.log','picture.mp4')
 c=cv2.VideoCapture(str(A/'picture.mp4'));count=int(c.get(7));print('got',count,c.get(5),length,flush=True)
 assert count==length and c.get(5)==24
 save(A/'assembly.json',dict(fps=24,frames=count,walk=[a0,a1],bridge=[b0,b1],baseStart=start,sha=sha(A/'picture.mp4'),edits=edits))
if __name__=='__main__':picture()
