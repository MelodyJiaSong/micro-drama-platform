from pronunciation import *
from scipy.signal import correlate
src=root/read(p/'ep03_arc_v3/audio_preview.json')['audio']
dest=board(3)/'_internal/review.m4a'
orig=pcm(next(base.rglob('s38_02.wav')))
raw=pcm(src,True).copy()
ref=raw[336*S:341*S].mean(axis=1)
idx=correlate(ref,orig,mode='valid').argmax()
off=336*S+idx
v=raw[off:off+len(orig)]
ratio=orig@v/(orig@orig)
assert np.all(abs(ratio-1.2)<.12)
v-=orig[:,None]*ratio
b=pcm(out/'g038_s1.wav')[int(.49*S):int(1.83*S)].copy()
fade=min(int(.03*S),len(b)//4)
b[:fade]*=np.linspace(0,1,fade);b[-fade:]*=np.linspace(1,0,fade)
gain=.99*np.quantile(level(orig),.9)*np.mean(ratio)/np.quantile(level(b),.9)
start=round(337.45*S);end=start+len(b)
raw[start:end]+=b[:,None]*gain
temp=out/'patched.m4a'
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-af','alimiter=limit=0.9:level=false:latency=1','-c:a','aac','-b:a','224k','-movflags','+faststart',temp],input=raw.tobytes(),check=True)
cut=out/'detail.wav';ff('-ss',335,'-i',temp,'-t',8,'-ac',1,'-ar',16000,cut)
tr=transcribe(cut,'patch38_'+sha(cut)[:10])
print(tr['text'],gain)
if '仙灵洞天'in hz(tr['text']):
 meta=read(w/'mix3.json')
 meta.update(output=sha(temp),diction=dict(key='038_1',source=sha(out/'g038_s1.wav'),start=start/S,end=end/S))
 shutil.copyfile(temp,dest)
 save(w/'mix3.json',meta)
 audit=read(w/'compare3.json')
 audit['sha']=sha(dest);audit['patch']=tr['text'];audit['range']=[335,343]
 for row in audit['lines']:
  if row[0]=='038_1':row[3:]=[tr['text'],1]
 save(w/'compare3.json',audit)
