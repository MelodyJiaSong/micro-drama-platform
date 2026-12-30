from inspect_inn import *
import subprocess,soundfile as sf
R=E.parents[3]
def rd(p):return json.loads(p.read_text('utf-8-sig'))
def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),'utf8')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def samples(t):return round(t*48000)
def read(p):
 x,s=sf.read(p,dtype='float32',always_2d=True)
 assert s==48000 and x.shape[1]==2
 return x
def part(a,b):return slice(samples(a),samples(b))
def corr(a,b):
 return float(np.sum(a*b,dtype='d')/np.sqrt(np.sum(a*a,dtype='d')*np.sum(b*b,dtype='d')))
def mix():
 src=read(C/'restored.wav')
 sync=read(I/'ferry/sync.wav')
 bed=read(I/'ferry/01beds.wav')
 cue=read(I/'classic_inn/cue31.wav')
 assert sha(I/'ferry/sync.wav')==rd(I/'ferry/01.json')['sync']
 assert sha(V).startswith('b12ad8334656') and len(src)==8319*2000
 assert np.max(abs(src[part(37.5,51.7)]-cue[part(37.5,51.7)]-sync[part(37.5,51.7)]))<1e-6
 out=src.copy()
 onset=920*2000
 delta=onset-samples(37.5)
 out[:len(cue)]-=cue
 # Keep the source vocal unwarped. Move only the short question inside its surrounding room tone.
 shift=onset-samples(38.24)
 win=part(38.03,39.22)
 gain=np.interp(np.arange(win.start,win.stop),[samples(t)for t in [38.03,38.15,39.04,39.22]],[0,1,1,0])[:,None]
 out[win]+=(sync[win.start-shift:win.stop-shift]-sync[win])*gain
 out[delta:len(cue)+delta]+=cue
 assert np.max(abs(out[part(37.5,38.03)]-sync[part(37.5,38.03)]))<1e-6
 edits=rd(I/'angles/native/edit.json')['subtitles']
 voices=rd(C/'voices.json')
 assert [v['line']for v in voices]==[57,58,62,63,66,68,69,70]
 bands=[(5373,6824)]
 for l,r in bands:out[l*2000:r*2000]=sync[l*2000:r*2000]+bed[l*2000:r*2000]
 # Prove that each spoken line is still the production take, including the leader.
 log=[]
 tracks=rd(E/'previews/ep01_gaze_cut/_internal/mix.json')['tracks']
 for num in [42,45,47,57,58,62,63,66,68,69,70]:
  l,r,txt=edits[num-1]
  t=next(v for v in tracks if '/renders/' in v['file'] and v['at']<=l+.01<v['at']+v['duration'] and 's'+('2' if num<57 else '4' if num<69 else '5')+'_' in v['file'])
  f=R/t['file']
  assert t['speed']==1
  ref=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-vn','-af','highpass=f=56','-ac','2','-ar','48000','-f','f32le','-']),'f').reshape(-1,2)
  sl=part(l+.045,r-.045)
  j=samples(t['source'])+sl.start-samples(t['at'])
  a=out[sl]-bed[sl];b=ref[j:j+len(a)]
  cc=max(corr(a[4:-4],b[4+k:len(a)-4+k])for k in [-1,0,1])
  print(num,txt,f.name,cc)
  assert cc>.999
  log.append(dict(line=num,text=txt,at=l,end=r,take=t['file'],sha=sha(f),offset=j/48000-.045,correlation=cc))
 sf.write(W/'mix.wav',out,48000,subtype='FLOAT')
 save(W/'mix.json',dict(cue='婶婶反问“鬼婆？”',sample=onset,second=onset/48000,offset=shift/48000,prior=sha(V),master=sha(W/'mix.wav'),voices=log))
 for name,a,b in [('cue',32,43),('return',64,74),('guest',265,275),('last',275,285)]:
  sf.write(W/(name+'.wav'),out[part(a,b)][::2].mean(1)*.7,24000)
if __name__=='__main__':mix()

