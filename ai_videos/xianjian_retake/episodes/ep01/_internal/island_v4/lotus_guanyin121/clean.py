from core import *
def encode():
 src=H/'mix.m4a'
 (H/'clean').mkdir(exist_ok=True)
 write(H/'unvoiced.json',dict(source=src.as_posix(),sourceSha256=sha(src),segments=segments,frames=track['frames'],fps=24,sha256=sha(src)))
 common=['-map','1:a','-c:v','libx264','-threads','5','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-g','24','-c:a','copy','-movflags','+faststart']
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','6','-framerate','24','-start_number','1','-i',str(H/'both'/'f%04d.png'),'-i',str(src),'-filter_complex','[0:v]split[a][b];[a]crop=960:540:0:0[main]','-map','[main]',*common,str(H/'clean/review.mp4'),'-map','[b]',*common,str(H/'clean/paired.mp4')],check=True)

encode()
