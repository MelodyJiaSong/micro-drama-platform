from ovalstory import *
import numpy as np
from inkbank import stock
from guestcut import fade,gain,tick
from scipy.signal import resample_poly
import guardwatch as g
F=U/'clay'
shutil.copyfile(U/'blender/sound.wav',F/'sound.wav')
assert len(list((F/'frames').glob('act_*.jpg')))==576
subprocess.run('ffmpeg -loglevel error -nostdin -y -framerate 24 -start_number 1 -i frames/act_%04d.jpg -i sound.wav -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p -r 24 -c:v libx264 -crf 16 -preset veryfast -g 24 -threads:v 10 -af loudnorm=I=-18:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.74:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample=1152000,asetpts=N/SR/TB -c:a aac -b:a 224k -movflags +faststart motion.mp4'.split(),cwd=F,check=True)
info=json.loads(subprocess.check_output('ffprobe -loglevel error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames,sample_rate -of json motion.mp4'.split(),cwd=F))
print(info,flush=True)
assert info['streams'][0]['nb_frames']=='576'and all(abs(float(s['duration'])-24)<.002 for s in info['streams'])
subprocess.run('ffmpeg -xerror -loglevel error -nostdin -i motion.mp4 -f null -'.split(),cwd=F,check=True)
wr(F/'decoded.json',dict(streams=info['streams'],sha=sha(F/'motion.mp4')))
g.W=F
g.gridclip(F/'motion.mp4','motionverify',[10,54,76,82,111,129,165,175,207,222,241,278,308,315,352,374,396,414,444,454,480,487,515,559],4,329)

