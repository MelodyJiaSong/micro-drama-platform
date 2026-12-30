from ovalstory import *
import numpy as np
from inkbank import stock
from guestcut import fade,gain,tick
from scipy.signal import resample_poly
import guardwatch as g
F=U/'blender'
music=next(r for r in rd(I/'rim/score.json')['score'] if r['n']==37)
p=R/music['file'];assert sha(p)==music['sha']
x,h=sf.read(p,always_2d=True,dtype='float32')
x=resample_poly(x,48000,h,axis=0)[:24*48000]
assert x.shape==(24*48000,2)
y=fade(x*gain(x,-23.5),.015,1.66)
cues=[
 (.1,256,-38,.66,.1),(.71,135,-29,.45,.38),(1.64,94,-29,.26,-.26),(2.24,135,-28,.38,.11),(2.9,219,-33,.15,.17),(3.26,1,-22,.36,-.18),(3.415,15,-20,.69,-.21),
 (3.99,94,-29,.18,-.27),(4.4,94,-30,.22,-.36),(4.85,92,-25,.6,-.23),(5.01,219,-33,.15,.29),(5.383,91,-21,.4,.13),(5.49,256,-30,.63,.25),
 (6.47,135,-29,.33,.21),(6.75,1,-24,.27,-.18),(6.904,15,-21,.57,-.13),(7.13,1,-19,.41,-.13),(7.301,91,-19,.5,.04),(7.38,256,-31,.56,.08),
 (8.43,219,-33,.15,.13),(8.81,92,-23,.41,-.16),(9.138,1,-19,.33,-.09),(9.29,91,-18,.44,.06),(9.46,256,-31,.56,.24),
 (10.8,256,-28,.72,.41),(11.15,258,-29,.86,.43),(12.76,261,-23,.4,.25),(13.13,15,-20,.69,-.21),(13.58,94,-29,.3,-.21),
 (14.18,103,-26,1.34,.32),(14.67,101,-21,1.9,.17),(15.31,103,-25,1.85,-.27),(15.595,91,-19,.3,-.28),(15.64,37,-24,.5,-.31),(16.09,186,-26,.6,-.36),(16.5,256,-30,.7,-.29),
 (17.47,94,-29,.29,-.21),(18.11,258,-27,.41,.29),(18.26,219,-33,.15,.21),(18.77,1,-24,.28,-.07),(18.90,15,-20,.59,-.11),
 (19.86,261,-23,.5,.23),(20.28,15,-20,.56,-.08),(20.83,94,-28,.27,-.15),(21.26,1,-18,.41,-.13),(21.46,91,-19,.61,.06),(21.66,186,-24,.62,.16),(21.81,256,-30,1.09,.13),(22.74,256,-34,.94,.23)]
for a,n,db,sz,pan in cues:
 q=stock(n)[:tick(sz)].copy()
 stereo=np.stack([q*(1-pan),q*(1+pan)],axis=1)
 z=min(len(stereo)/48000*.19,.08)
 y[tick(a):tick(a)+len(stereo)]+=fade(stereo*gain(stereo,db),min(.006,z),z)
sf.write(F/'sound.wav',y,48000,subtype='FLOAT')
wr(F/'cues.json',dict(music=music,effects=cues))
assert len(list((F/'frames').glob('act_*.jpg')))==576
subprocess.run('ffmpeg -loglevel error -nostdin -y -framerate 24 -start_number 1 -i frames/act_%04d.jpg -i sound.wav -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p -r 24 -c:v libx264 -crf 15 -preset veryfast -g 24 -threads:v 10 -af loudnorm=I=-18:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.74:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample=1152000,asetpts=N/SR/TB -c:a aac -b:a 224k -movflags +faststart motion.mp4'.split(),cwd=F,check=True)
info=json.loads(subprocess.check_output('ffprobe -loglevel error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames,sample_rate -of json motion.mp4'.split(),cwd=F))
print(info,flush=True)
assert info['streams'][0]['nb_frames']=='576'and all(abs(float(s['duration'])-24)<.002 for s in info['streams'])
subprocess.run('ffmpeg -xerror -loglevel error -nostdin -i motion.mp4 -f null -'.split(),cwd=F,check=True)
wr(F/'decoded.json',dict(streams=info['streams'],sha=sha(F/'motion.mp4')))
g.W=U
g.gridclip(F/'motion.mp4','motionverify',[10,54,76,82,111,129,165,175,207,222,241,278,308,315,352,374,396,414,444,454,480,487,515,559],4,329)

