from pathlib import Path
import subprocess as sp, time, json, os,sys
I=Path(__file__).resolve().parent;os.chdir(I);root=I.parent/'previews/film_v1'
def ready(p):
 for _ in range(150):
  if p.exists() and p.stat().st_size>1024:
   x=sp.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)],capture_output=True,text=True)
   if x.returncode==0 and abs(float(x.stdout)-318)<.01:return
  time.sleep(2)
 raise ValueError(str(p))
if 'pair'in sys.argv:
 w=root/'white.mp4';orig=root/'film.mp4';new=root/'film_v2.mp4'
 ready(w);ready(orig)
 if new.is_file():
  ready(new);os.replace(orig,I/'superseded-first-grade.mp4');os.replace(new,orig)
 print('Pair encode',flush=True)
 sp.run(['ffmpeg','-y','-nostdin','-v','error','-i',str(orig),'-i',str(w),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-map','0:a','-c:v','libx264','-threads','12','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(root/'pair.mp4')],check=True);ready(root/'pair.mp4')
 sp.run([sys.executable,'publish.py','film'],check=True)
else:
 for _ in range(150):
  if Path('clips/056.mp4').is_file():break
  time.sleep(2)
 time.sleep(1)
 sp.run([sys.executable,'publish.py','groups','board','python'],check=True)