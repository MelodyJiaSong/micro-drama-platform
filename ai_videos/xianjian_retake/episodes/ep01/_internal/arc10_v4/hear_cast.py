from listen import *
import wave
def actual(i):
 if i in (35,37)and not(actor(i)/(actor(i).name+'_turntable.mp4')).exists():return None
 return vid(i)
def compile_audio(indices,tag):
 spans=[]
 dest=folder/(tag+'.wav');raw=bytearray()
 for i in indices:
  f=actual(i);raw.extend(bytes(16000))
  val=subprocess.check_output(['ffmpeg','-loglevel','error','-i',f,'-vn','-ac','1','-ar','16000','-f','s16le','pipe:1'])
  spans.append([i,len(raw)/32000,(len(raw)+len(val))/32000,sha(f)])
  raw.extend(val)
 with wave.open(str(dest),'wb')as h:
  h.setnchannels(1);h.setframerate(16000);h.setsampwidth(2);h.writeframes(raw)
 save(folder/(tag+'.spans.json'),spans)
 text=transcribe(dest,tag)
 if not text:return
 for i,a,b,h in spans:
  words=[dict(v,start=v['start']-a,end=v['end']-a)for v in text['words']if a<=(v['start']+v['end'])/2<b]
  save(folder/f'actor{i}.json',dict(id=i,sha=h,text=''.join(v['text']for v in words),words=words))
 print(tag,len(indices),flush=True)
if __name__=='__main__':
 missing=[i for i in sorted(map(int,read(w/'people.json'))) if not (folder/f'actor{i}.json').exists()and actual(i)]
 for j in range(0,len(missing),24):
  g=missing[j:j+24]
  compile_audio(g,'voice_'+'_'.join(map(str,g)))
