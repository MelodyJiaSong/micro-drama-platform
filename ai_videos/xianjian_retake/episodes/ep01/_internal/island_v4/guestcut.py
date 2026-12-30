from posttitles import *
import soundfile as sf
rate=48000
def tick(x):return round(x*rate)
def loadf(p):
 x,sr=sf.read(p,dtype='float32',always_2d=True)
 assert sr==rate
 return x
def fade(x,l,r):
 x[:tick(l)]*=np.linspace(0,1,tick(l))[:,None]
 x[-tick(r):]*=np.linspace(1,0,tick(r))[:,None]
 return x
def change(q,f):
 if f==1:return q
 sf.write(C/'pre.wav',q,rate,subtype='FLOAT')
 fexec(['-i','pre.wav','-af',f'atempo={f}','-c:a','pcm_f32le','sped.wav'])
 return loadf(C/'sped.wav')
def gain(y,l):
 z=y.flatten();m=z[:len(z)//2400*2400].reshape(-1,2400)
 return float(10**np.clip((l-np.percentile(10*np.log10(np.mean(m*m,1)+1e-11),89))/20,-1.5,1.2))
def mux(n,count,v,s):
 fexec(['-i',v,'-i',s,'-map','0:v:0','-map','1:a:0','-c:v','copy','-af',f'alimiter=limit=0.733:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample={count*2000},asetpts=N/SR/TB','-c:a','aac','-b:a','288k','-movflags','+faststart',f'final{n}.mp4'])
def render():
 src=loadf(I/'angles/native/sound.wav')
 beds=loadf(I/'ferry/01beds.wav')
 assert src.shape==beds.shape==(8319*2000,2)
 ll=rd(I/'angles/native/edit.json')['subtitles']
 doc=[]
 def place(j,tag,actor,wipe=None,parts=None,db=-16):
  base=E/'audio/preview'/('j39_yuhang'if tag.startswith('s5')else'doorstep_v1')
  ref=rd(base/f'_internal/{actor}-asset.json')
  if tag==actor: fp=R/ref['source']
  else:
   fp=base/f'lines/{tag}.wav';z=rd(base/f'_internal/{tag}.json')
   assert z['code']==actor and z['options']['reference_asset_ids']==[ref['id']]and sha(fp)==z['sha256']
  assert sha(fp)==rd(base/f'qa/{tag}-words.json')['sha256']
  it=dict(line=j,text=ll[j-1][-1],source=rel(fp),actor=actor,ref=ref['sha256'],file=sha(fp),wipe=wipe,parts=parts)
  doc.append(it)
  if not parts:
   assert j in (66,68)
   return
  for t,r in wipe:
   z=slice(tick(t),tick(r))
   src[z]+=(beds[z]-src[z])*fade(np.ones_like(src[z]),.036,.043)
  v=loadf(fp);clips=[]
  for t,u,r,speed in parts:
   q=change(v[tick(u):tick(r)],speed)
   clips.append((t,fade(q,.022,.016)))
  g=gain(np.concatenate([q for t,q in clips]),db)
  for t,q in clips:
   print(j,'%.3f - %.3f'%(t,t+len(q)/rate),round(g,2))
   src[tick(t):tick(t)+len(q)]+=q*g
 place(57,'C5','C5',[(224.102,228.00)],[(224.135,2.15,3.78,.862),(226.273,4.19,5.96,.96)],-15.35)
 place(58,'C4','C4',[(230.149,232.797)],[(230.18,2.34,3.1,.84),(231.195,3.51,4.994,.946)],-15.05)
 place(62,'s4_11b','C4',[(246.86,247.933)],[(246.932,.159,.57,1.05),(247.308,.77,1.477,1.08)],-16.35)
 place(63,'s4_12','C5',[(255.318,255.875),(256.042,258.126)],[(255.326,.665,.978,.81),(256.041,1.408,2.586,1.147),(257.011,3.026,4.22,1.107)],-15.7)
 place(66,'s4_15','C4')
 place(68,'s4_17','C4')
 # 人物试音最后一字在原文件中被截短，留回本镜原同期末音。
 tail=loadf(I/'angles/native/sound.wav')[tick(278.751):tick(278.933)]-beds[tick(278.751):tick(278.933)]
 place(69,'s5_01','C5',[(275.579,279.14)],[(275.612,1.286,2.979,.939),(277.553,3.35,4.728,.957)],-15.65)
 tail=fade(tail,.015,.027)
 src[tick(278.902):tick(278.902)+len(tail)]+=1.17*tail
 doc[-1]['terminal_particle']=dict(src='angles/native/sound.wav',t=[278.751,278.933],start=278.902,word='了')
 place(70,'s5_02','C4',[(282.046,284.392)],[(282.073,.287,.675,.84),(282.865,1.63,2.832,.875)],-15.68)
 assert len({v['ref']for v in doc})==2 and all(len({v['ref']for v in doc if v['actor']==c})==1 for c in ['C4','C5'])
 wr(C/'voices.json',doc)
 sf.write(C/'restored.wav',src,rate,subtype='FLOAT')
 mux(1,8319,'picture1.mp4','restored.wav')
if __name__=='__main__':render()
