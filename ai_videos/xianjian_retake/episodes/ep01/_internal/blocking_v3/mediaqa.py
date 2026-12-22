from shared import *
import numpy as np, cv2
movie=dest/'ep01_blocking_v3.mp4'
def output(*args):return subprocess.check_output(list(map(str,args)))
meta=json.loads(output('ffprobe','-v','error','-show_streams','-of','json',movie))
video,audio=meta['streams']
assert int(video['nb_frames'])==10061 and video['width']==1280 and video['height']==720 and video['avg_frame_rate']=='30/1'
assert audio['codec_name']=='aac' and abs(float(audio['duration'])-10061/30)<.03
def sound(p):
    return np.frombuffer(output('ffmpeg','-v','error','-i',p,'-map','0:a','-ac','1','-ar','8000','-f','f32le','-'),np.float32)
a,b=sound(movie),sound(BASE/'_internal/mix.wav')
end=min(len(a),len(b))
corr=[float(np.corrcoef(a[t:min(t+80000,end)],b[t:min(t+80000,end)])[0,1]) for t in range(0,end-1000,80000)]
print('audio min',min(corr),'duration',end/8000,flush=True)
frames=read(work/'cuts.json')
samples=[t for f in frames for t in [f['start'],(f['end']+f['start'])//2,f['end']-1]]
select='scale=160:90:flags=area'
out=output('ffmpeg','-nostdin','-v','error','-threads','4','-i',movie,'-vf',select,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-')
arr=np.frombuffer(out,np.uint8).reshape(10061,90,160,3)[samples].reshape(len(frames),3,90,160,3)
mismatch={}
for i,f in enumerate(frames):
    img=root/f['image']
    assert sha(img)==f['sha256']
    master=cv2.resize(cv2.imdecode(np.fromfile(img,np.uint8),1),(160,90),interpolation=cv2.INTER_AREA)
    err=abs(arr[i,:,:70].astype(float)-master[None,:70,:,:]).mean(axis=(1,2,3))
    mismatch[img.name]=[round(float(v),3) for v in err]
worst=sorted(mismatch.items(),key=lambda x:-max(x[1]))
print('frame abs diff',worst[:5])
save(work/'media.json',dict(sha=sha(movie),metadata=meta,audio=corr,frames=mismatch))
assert max(worst[0][1])<3.5 and min(corr)>.98

