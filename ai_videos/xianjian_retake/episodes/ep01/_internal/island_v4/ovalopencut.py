from ovalstory import *
import numpy as np
from inkbank import stock
from guestcut import fade,gain,tick
from scipy.signal import resample_poly
import guardwatch as g
F=U/'open42';kind=sys.argv[1];assert kind in ['frames','side','rim'];name={'frames':'motion','rim':'rim_motion','side':'solo'}[kind]
assert (F/'sound.wav').exists()
assert len(list((F/kind).glob('act_*.jpg')))==1008
subprocess.run(f'ffmpeg -loglevel error -nostdin -y -framerate 24 -start_number 1 -i {kind}/act_%04d.jpg -i sound.wav -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p -r 24 -c:v libx264 -crf 16 -preset veryfast -g 24 -threads:v 10 -af loudnorm=I=-18:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.74:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample=2016000,asetpts=N/SR/TB -c:a aac -b:a 224k -movflags +faststart {name}.mp4'.split(),cwd=F,check=True)
info=json.loads(subprocess.check_output(f'ffprobe -loglevel error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames,sample_rate -of json {name}.mp4'.split(),cwd=F))
print(info,flush=True)
assert info['streams'][0]['nb_frames']=='1008'and all(abs(float(s['duration'])-42)<.002 for s in info['streams'])
subprocess.run(f'ffmpeg -xerror -loglevel error -nostdin -i {name}.mp4 -f null -'.split(),cwd=F,check=True)
wr(F/f'{name}_decoded.json',dict(streams=info['streams'],sha=sha(F/f'{name}.mp4')))
g.W=F
g.gridclip(F/f'{name}.mp4',name+'verify',[round(t*24) for t in [1.1,2.65,4.77,5.21,6.36,7.46,8.6,9.47,11.42,12.86,14.27,15.95,16.96,18.3,21.59,22.69,24.54,26.74,28.36,29.17,30.55,32.66,33.19,34.16,35.5,36.718,37.64,37.91,39.22,41.83]],5,278)
