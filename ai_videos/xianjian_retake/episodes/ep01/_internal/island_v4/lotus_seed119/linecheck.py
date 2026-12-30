from core import *
folder=H/'caption'
folder.mkdir(exist_ok=True)
src=V/'_internal/mix.m4a'
common=['-map','1:a','-c:v','libx264','-threads','6','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-g','24','-c:a','copy','-movflags','+faststart']
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','6','-framerate','24','-start_number','1','-i',str(H/'both'/'f%04d.png'),'-i',str(src),'-filter_complex','[0:v]split[a][b];[a]crop=960:540:0:0,ass='+H.as_posix()+'/dialogue.ass,split[main][c];[b]crop=960:540:960:0[geo];[c][geo]hstack=inputs=2[pair]','-map','[main]',*common,str(folder/'review.mp4'),'-map','[pair]',*common,str(folder/'paired.mp4')],check=True)
