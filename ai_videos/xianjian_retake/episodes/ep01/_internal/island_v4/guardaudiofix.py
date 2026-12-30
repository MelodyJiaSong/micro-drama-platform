from guardmix import *
build()
valid=rd(ed/'proof5.json')
assert valid['frames']==count and not valid['failed']and sha(ed/'final5.mp4')==valid['video']
assert [x[3] for x in valid['detail']]==[x[2] for x in rd(ed/'guard.json')]
ff(['-i','final5.mp4','-i','mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-af',f'loudnorm=I=-17.9:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.738:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample={count*2000},asetpts=N/SR/TB','-c:a','aac','-b:a','256k','-movflags','+faststart','dubfix.mp4'])
(ed/'final5.mp4').replace(ed/'rough5.mp4');(ed/'dubfix.mp4').replace(ed/'final5.mp4')
titlecheck.C=ed;titlecheck.check(5,count,rd(ed/'guard.json'))
