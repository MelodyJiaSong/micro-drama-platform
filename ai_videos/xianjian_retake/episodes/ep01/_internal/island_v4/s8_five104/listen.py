from pathlib import Path
import sys,json,base64,hashlib,subprocess as sp,copy
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];a=d/'_internal/input_completion';q=d/'previews/local_ep03_s8_five104';old=d/'previews/local_ep03_s8'
sys.path.insert(0,str(Path.cwd()))
def read(f):return json.loads(f.read_bytes())
def save(f,data):f.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
q.mkdir(exist_ok=True)
z=read(old/'audio_preview.json')
assert sha(old/'audio_preview.json')=='b691ee82e95d77754c9e0dae6e00af6ff83ab65f5670078cdb04623fae35fc26'
p=d/'previews';folder=p/'ep03_listen104';folder.mkdir(exist_ok=True)
chapters=[];items=[];chunks=[];timing=[];rate=48000;clock=0
import wave
with wave.open(str(folder/'listen.wav'),'wb') as af:
 af.setnchannels(1);af.setsampwidth(2);af.setframerate(rate)
 for j in range(1,14):
  sid=f's{j}';water=4<=j<=7
  if water:
   doc=read(p/'ep03_lotus_take140/preview.json');source=doc['video']
   spans=[x for x in doc['items'] if x['chapter']=='s'+str(j+30)]
   title=doc['chapters'][j-3]['title'].split(' · ')[-1]
  else:
   doc=read(p/('local_ep03_s'+str(j)+('' if j!=8 else '_five104c'))/'audio_preview.json')
   source=doc['audio'];spans=doc['items'];title=doc['chapters'][0]['title']
  start=spans[0]['t'];end=spans[-1]['end']
  assert sha(source)==doc['sha256']
  audio=sp.check_output(['ffmpeg','-v','error','-nostdin','-ss',str(start),'-i',source,'-t',str(end-start),'-vn','-ac','1','-ar',str(rate),'-f','s16le','-'])
  n=round(rate*(end-start));assert abs(len(audio)//2-n)<4800,(j,n,len(audio))
  af.writeframes(audio[:2*n].ljust(n*2,b'\0'))
  chapters.append(dict(id=sid,title=f'S{j} · '+title,t=clock/rate))
  for k,x in enumerate(spans,1):
   st='st'+str(k);t=(clock+round(rate*(x['t']-start)))/rate;tail=(clock+round(rate*(x['end']-start)))/rate
   assert Path(x['image']).is_file()
   items.append(dict(chapter=sid,shot=st,key=sid+'_'+st,title=x['title'].split(' · ')[-1],detail=x.get('detail',''),subtitle=x.get('subtitle',''),image=x['image'],t=t,end=tail))
   timing.append(dict(scene=sid,shot=st,source=source,sourceShot=x['key'],sourceStart=x['t'],start=t,end=tail))
  clock+=n
audio=folder/'listen.wav';h=sha(audio)
save(folder/'audio_preview.json',dict(kind='storyboard',part='ep03',lang='zh',title='第 3 集 · 仙灵岛 · 连续听审',tagline='沿用已有录音与试剪，S4–S7 取删去观音桥段的水阵 140，S8 五镜各四秒。空白处为待拍动作留时。',audio=audio.as_posix(),sha256=h,items=items,duration=clock/rate,chapters=chapters))
save(w/'listen-source.json',timing)
print(h[:12],len(items),clock/rate,chapters[7])

