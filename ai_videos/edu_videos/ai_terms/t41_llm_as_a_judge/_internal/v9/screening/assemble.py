from finish import timed,here,sf,subprocess,np,lines,json,hashlib,prepare
from audio_stage import trimmed,SR
from pathlib import Path
import sys
prepare()
read=lambda p:json.loads(p.read_text('utf8'))
old=here.parents[1]/'v8/screening'
legacy=read(old/'timing.json')
fresh=read(here/'newtext.json')
mix=here/'mix/1'
transcript=mix/'transcript.json'
tracks={}
words=[]
if transcript.exists():
 doc=read(transcript)
 assert doc['source_sha256']==hashlib.sha256((mix/'preview.m4a').read_bytes()).hexdigest()
 words=doc['actual_transcription']['words']
 tracks={s['id']:s for s in read(mix/'timeline.json')}
data=[];report=[];pos=0
preview='preview' in sys.argv
(here/'mix').mkdir(exist_ok=True)
master=here/'mix/screening.wav'
with sf.SoundFile(str(here/'mix/draft.wav' if preview else master),'w',samplerate=SR,channels=1,subtype='PCM_16') as output:
 for i,j,title,text in lines():
  src=8*(i-1)+j
  num=len(data)+1
  if i==1 and j==8:j=2
  start=pos/SR
  if str(src) in fresh:
   lid=f'l{src:02}'
   path=here/'audio'/lid/f'{lid}_s1.wav'
   if preview and not path.exists():audio=np.zeros(round(len(text)*SR/5))
   else:
    rec=read(path.parent/'_internal/records.json')['records'][lid+'_s1.json']
    assert rec['text']==text and rec['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
    audio=trimmed(path)
   duration=len(audio)/SR
   base=tracks[lid]['start'] if words else 0
   cues,ratio,heard=timed(text,words,base,base+duration)
   report.append(dict(id=lid,ratio=ratio,text=text,heard=heard))
   rate=max(.8,min(1,(5.55 if i==1 else 4.95)*duration/len(text)))
   if rate<.99:
    audio=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0','-af',f'atempo={rate}','-f','f32le','pipe:1'],input=np.asarray(audio,dtype='float32').tobytes(),capture_output=True,check=True).stdout,dtype='float32')
   pad=.16 if i==1 else .34
   cues=[[round(start+pad+max(t-base,0)*len(audio)/SR/duration,3),v] for t,v in cues]
   output.write(np.zeros(round(pad*SR)));output.write(audio)
   speech=output.tell()/SR
   output.write(np.zeros(round(SR*(.28 if i==1 else 1.6 if j==8 else .64))))
  else:
   item=legacy[src-1]
   assert ''.join(v for t,v in item['cues'])==text
   y,sr=sf.read(str(old/'mix/screening.wav'),start=round(item['start']*SR),stop=round(item['end']*SR))
   assert sr==SR
   if src==9:
    delta=round(.84*SR)
    y=y[delta:]
   else:delta=0
   output.write(y)
   shift=start-item['start']-delta/SR
   cues=[[round(t+shift,3),v] for t,v in item['cues']]
   speech=item['speech_end']+shift
  pos=output.tell()
  data.append(dict(k=num,src=src,i=i,j=j,start=round(start,3),end=round(pos/SR,3),speech_end=round(speech,3),title=title,cues=cues))
assert len(data)==34
print(data[0],data[1],data[2]['start'],data[-1]['end'],flush=True)
(here/'timing.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
(here/'check_audio.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
html=(here/'player.html').read_text('utf8').replace('/*LESSON*/',json.dumps(data,ensure_ascii=False)).replace('/*ART*/',(here/'art.js').read_text('utf8'))
(here/'atlas.html').write_text(html,'utf8')
if not preview:
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(master),'-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','160k','-movflags','+faststart',str(here/'lecture.m4a')],check=True)
