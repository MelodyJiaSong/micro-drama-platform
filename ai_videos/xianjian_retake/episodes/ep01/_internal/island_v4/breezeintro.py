from breezerefs import *
import proof,cv2
cv2.setNumThreads(2)
dest=T/'head';dest.mkdir(exist_ok=True)
edits=rd(P/'ep03_rescue_v2/_internal/edits.json')
def generate():
 segments=[];prev=None;idx=0
 rows=rd(T/'timing.json')['edit'][:38]
 for a,b in [(0,29),(30,35),(36,37)]:
  tags=rows[a:b];length=tags[-1]['stop']-tags[0]['first']
  dst=dest/('live_%d.mp4'%a);previous=None
  if not dst.exists():
   stage=dst.with_suffix('.partial.mp4')
   p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-framerate','24','-i','pipe:0','-an','-pix_fmt','yuv420p','-c:v','libx264','-g','36','-threads','6','-crf','13','-preset','veryfast',stage],stdin=subprocess.PIPE)
   try:
    for row in tags:
     z=row['keep'];assert '/renders/'in z['path'] and sha(z['path'])==row['sha']
     for j,f in enumerate(proof.Film.footage(None,z)):
      if previous is not None and j<z['blend']:
       v=(j+1)/(z['blend']+1);f=cv2.addWeighted(previous,1-v,f,v,0)
      p.stdin.write(f.tobytes())
      if j==(row['stop']-row['first']-1):previous=f
   finally:p.stdin.close();p.wait()
   assert p.returncode==0 and int(info(stage)[0]['nb_frames'])==length
   stage.replace(dst)
  assert int(info(dst)[0]['nb_frames'])==length
  segments.append(dict(index=a,stopIndex=b,start=tags[0]['first'],stop=tags[-1]['stop'],path=rel(dst),sha=sha(dst)))
  print('prepared original camera range',a,b-1,length,flush=True)
 wr(dest/'stems.json',dict(chunks=segments,holdouts=[x for x in rows if 'replace'in x]))
def sound():
 dry=np.zeros((3905*B,2),'f');scoremix=dry.copy()
 def place(y,x,source,offset,duration,db,f1,f2):
  at=round(x*sr);l=round(source*sr);r=round((source+duration)*sr)
  v=wav(offset)[l:r].copy()
  assert len(v)>2000
  v=edge(v,f1,f2)*gain(v,db);yy=y[at:at+len(v)];yy+=v[:len(yy)]
 cues=[]
 for p,a,d,t,l,e in edits['sound']:
  if t>=158.24 or abs(t-3047/24)<.05:continue
  assert '/renders/'in p and sha(p)==edits['sources'][p]
  place(dry,t,a,p,d,l,e,e);cues.append([p,a,d,t,l,e])
 for n,k,a,b,l,f in edits['music']:
  if a>=162.71:continue
  m=score(n,k);x=wav(str(m));remaining=round((b-a)*sr)
  if len(x)<remaining:
   x=np.tile(x,(math.ceil(remaining/len(x)),1))
  if x.ndim==1:x=x[:,None]
  x=x[:remaining];at=round(a*sr);y=scoremix[at:at+remaining];y+=edge(x,f,f)[:len(y)]*gain(x,l)
 for label,y in [('direct',dry),('music',scoremix)]:sf.write(dest/(label+'.wav'),y,sr,subtype='FLOAT')
 wr(dest/'voice.json',dict(direct=cues,subs=[u for u in edits['subs']if u[0]<158.24],source=sha(P/'ep03_rescue_v2/_internal/edits.json')))
 print('direct',len(cues),'dialogue/music split',flush=True)
if __name__=='__main__':
 generate()
 sound()
