from movies7 import *
from trans6 import trans,SequenceMatcher
import editing as mix
import soundfile as sf
from PIL import ImageDraw
cut=w7/'cut';cut.mkdir(exist_ok=True);dat(2).mkdir(exist_ok=True)
keys=read(w7/'keys.json');spans=read(w7/'timeline.json')
book=read(out('s7-s16')/'audio_preview.json')
def keyn(k):return k.split('_')[1]
def cash(k):return w7/'ledger'/(k+'.json')
def file(k):return root/read(cash(k))['path']
def cuein(k):return [c for c in book['cues']if c['chapter']==keyn(k)and c['shot']in spans[k]['shots']]
def scan(k):
 path=file(k);doc=cut/(k+'.json')
 if doc.exists() and read(doc)['sha']==sha(path):return
 assert sha(path)==read(cash(k))['sha']
 cap=cv2.VideoCapture(str(path));rate=cap.get(5);n=cap.get(7);o=0;prev=None;ds=[];tiles=[];each=round(rate*.8)
 while True:
  ok,im=cap.read()
  if not ok:break
  img=cv2.resize(im,(192,108),interpolation=cv2.INTER_AREA)
  if o%each==int(.21*rate)or o==n-3:tiles.append((o/rate,img))
  if prev is not None:ds.append((round(o/rate,4),round(float(cv2.absdiff(img,prev).mean()),2)))
  prev=img;o+=1
 cap.release()
 z=Image.new('RGB',(192*5,124*((len(tiles)+4)//5)),'#181818');draw=ImageDraw.Draw(z)
 for ix,(t,im) in enumerate(tiles):
  xx=(ix%5)*192;yy=(ix//5)*124
  z.paste(Image.fromarray(im[:,:,::-1]),(xx,yy));draw.text((xx+8,yy+108),k[4:]+' %.2f'%t)
 z.save(cut/(k+'.jpg'),quality=89)
 assert abs(o/rate-spans[k]['seconds'])<.38 and o==n
 ffcmd('-y','-i',path,'-ar','48000','-ac','2','-vn','-c:a','pcm_f32le',cut/(k+'.wav'))
 save(doc,dict(fps=rate,n=o,seconds=o/rate,sha=sha(path),edits=[x for x in ds if x[1]>19 and x[1]>max([q[1]*1.75 for q in ds if 0<abs(q[0]-x[0])<.081]or[0])]))
 print('scan',k,o,rate,flush=True)
def sound(k):
 x,s=sf.read(cut/(k+'.wav'),dtype='float32',always_2d=True)
 assert s==48000
 return x
def hear(batch,label):
 for k in batch:scan(k)
 total=0;buf=[];book2=dict(chapters=[],cues=[]);times={}
 for k in batch:
  times[k]=total;book2['chapters'].append(dict(id=k,t=total));book2['cues'].extend([dict(v,chapter=k)for v in cuein(k)])
  y=sound(k);y*=mix.amp(max(-8,min(9,-20-mix.level(y))))
  buf.append(y);buf.append(np.zeros((22080,2),np.float32));total+=len(y)/48000+.46
 f=cut/(label+'.wav');sf.write(f,np.concatenate(buf),48000,subtype='PCM_16')
 book2['duration']=total
 trans(2,book2,f,label)
 r=read(dat(2)/(label+'.json'));rec=read(root/r['transcript'])['actual_transcription']['words']
 for k in batch:
  first=times[k];last=first+len(sound(k))/48000
  words=[dict(text=v['text'],start=round(v['start']-first,3),end=round(v['end']-first,3))for v in rec if first<=(v['start']+v['end'])/2<last and v['text'].strip()]
  save(cut/(k+'_words.json'),dict(sha=sha(file(k)),words=words,report=r['scenes'][k],transcript=r['transcript']))
  print(k,r['scenes'][k]['ratio'],''.join(x['text']for x in words),flush=True)
if __name__=='__main__':
 active=[k for k in keys if cash(k).exists() and read(cash(k))['status']=='stored']
 if sys.argv[1]=='scan':
  for k in active:scan(k)
 else:
  batch=[k for k in active if not(cut/(k+'_words.json')).exists()];assert batch
  hear(batch,sys.argv[1])
