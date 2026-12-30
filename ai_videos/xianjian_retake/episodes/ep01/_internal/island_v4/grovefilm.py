from ovalstory import *
import numpy as np
F=U/'flow48';O=U/'open42';cuts=rd(F/'parts.json');n=sys.argv[1]
def ff(args):subprocess.run(['ffmpeg','-y','-nostdin','-loglevel','error',*args],cwd=F,check=True)
def check(v,N,audio=True):
 s=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_frames,sample_rate','-of','json',str(v)]))['streams']
 assert len(s)==1+audio and s[0]['r_frame_rate']=='48/1'and int(s[0]['nb_frames'])==N and abs(float(s[0]['duration'])-N/48)<.0001
 if audio:assert abs(float(s[1]['duration'])-42)<.002
 ff(['-xerror','-i',str(v),'-f','null','-'])
 return dict(streams=s,sha=sha(v))
v=F/(n+'.mp4')
codec='-c:v libx264 -crf 15 -preset veryfast -g 48 -threads:v 8 -pix_fmt yuv420p -movflags +faststart'.split()
if n in ['scene','side']:
 assert all((F/n/f'act_{j:04d}.jpg').is_file() for j in range(1,2017))
 tm=','.join(str((r['start']-1)/48)for r in cuts)
 ff(['-framerate','48','-start_number','1','-i',n+'/act_%04d.jpg','-i',str(O/'sound.wav'),'-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-force_key_frames',tm,*codec,'-af','loudnorm=I=-18:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.74:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample=2016000,asetpts=N/SR/TB','-c:a','aac','-b:a','224k',str(v)])
elif n=='compare':
 def layer(i,label):
  return f"[{i}:v]fps=48,crop=824:720:224:0,pad=824:796:0:76:color=0x121a24,drawtext=fontfile='C\\:/Windows/Fonts/msyh.ttc':text='{label}':fontsize=29:fontcolor=0xE6EDF4:x=39:y=19[m{i}]"
 fx=layer(0,'上版   /   24 fps')+';'+layer(1,'新版   /   48 fps')+';[m0][m1]hstack=inputs=2,drawbox=x=822:y=16:w=2:h=760:c=0x697784@0.72:t=fill[out]'
 ff(['-i',str(O/'solo.mp4'),'-i','side.mp4','-filter_complex',fx,'-map','[out]','-map','1:a:0','-c:a','copy',*codec,str(v)])
else:raise ValueError(n)
info=check(v,2016)
print(info,flush=True)
if n=='scene':
 p=F/'segments';p.mkdir(exist_ok=True)
 # Use the rendered frames so each inspection clip starts at its exact first pose.
 segs=[]
 for r in cuts:
  dest=p/('SH%02d.mp4'%r['no'])
  ff(['-framerate','48','-start_number',str(r['start']),'-i',n+'/act_%04d.jpg','-frames:v',str(r['length']),'-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',*codec,'-an',str(dest)])
  segs.append(check(dest,r['length'],False))
 info['shots']=segs
wr(F/(n+'_done.json'),info)
