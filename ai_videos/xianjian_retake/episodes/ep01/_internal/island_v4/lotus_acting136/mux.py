from edit import *
import re
k=read(u/'sound.json');v=read(u/'render.json')
assert k['timeline']==v['timeline']==sha(u/'timeline.json')
assert sha(u/'picture.mp4')==v['sha256']and k['sha256']==sha(u/'mix.wav')
def loud(f):
 res=sp.run(['ffmpeg','-hide_banner','-nostdin','-i',str(f),'-vn','-af','ebur128=peak=true','-f','null','-'],check=True,capture_output=True).stderr.decode(errors='replace').split('Summary:')[-1]
 return dict(zip(['LUFS','LRA','peak'],[float(re.search(s+r':\s+([-\d.]+)',res)[1]) for s in ['I','LRA','Peak']]))
z=u/'review136.mp4';a=u/'listen.m4a'
g=round(-19.9-k['levels']['LUFS'],3)
if not z.exists():
 ff('-i',u/'picture.mp4','-i',u/'mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-af',f'volume={g}dB,alimiter=limit=0.79:level=0:attack=5:release=85:latency=1','-c:a','aac','-b:a','256k','-movflags','+faststart','-movie_timescale','48000',z)
if not a.exists():ff('-i',z,'-map','0:a:0','-c:a','copy','-movie_timescale','48000','-movflags','+faststart',a)
def checksum(f,s):return ff('-i',f,'-map',f'0:{s}:0','-c','copy','-f','hash','-hash','SHA256','-').decode().strip().split('=')[1]
au=checksum(a,'a');picture=checksum(z,'v')
assert checksum(z,'a')==au and checksum(u/'picture.mp4','v')==picture
pr=probe(z,'-show_entries','stream=codec_name,nb_frames,r_frame_rate,time_base,duration_ts,duration,start_time,width,height,sample_rate,channels,color_space')['streams']
assert len(pr)==2 and int(pr[0]['nb_frames'])==total and pr[0]['r_frame_rate']=='24/1'and int(pr[1]['duration_ts'])==total*2000
assert all(abs(float(s['duration'])-total/24)<.00001 and float(s['start_time'])==0 for s in pr)
assert int(probe(a,'-show_entries','stream=duration_ts')['streams'][0]['duration_ts'])==total*2000
assert not ff('-xerror','-i',z,'-map','0','-f','null','-')
levels=loud(z)
obj=dict(referenceUse='preview-only',source=z.as_posix(),sha256=sha(z),audioSha256=sha(a),streams=pr,frames=total,sampleCount=total*2000,seconds=total/24,bitstream=dict(video=picture,audio=au),allDecodedFramesCompared=v['frames'],minPSNR=v['minPSNR'],gain=g,levels=levels,asr='未重跑。对白核查为旧录音的采样区间和对齐。',timeline=k['timeline'])
assert levels['peak']<0 and abs(levels['LUFS']+20)<1.6
write(u/'verified.json',obj);print(obj)
