"""本地 24p 合成。逐镜白模来自相同主场地；核验逐帧来源、顺序、分辨率与帧总数。"""
from edition import *
import shutil,functools
from PIL import Image
tl=get(V/'timeline.json');total=sum(q['frames']for q in tl);duration=total/24.
assert total==18025 and len(tl)==215 and all(abs(q['start']*24-q['frame'])<.001 for q in tl)
assert all(q['frame']==sum(k['frames']for k in tl[:i])for i,q in enumerate(tl))
labels={'board':'高清故事板','film':'Blender 彩色','python':'Python 水墨'}
def title(k):return P/(k+'_v3')
def fp(k):return title(k)/(k+'.mp4')
def pair(k):return title(k)/'pair.mp4'
def gray(k='board'):return title(k)/'white.mp4'
def qclip(n):return V/'clips'/('%03d.mp4'%n)
def ff(*cmd,stdout=None):
 return sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-nostdin','-xerror',*cmd],stdout=stdout,check=True)
def check(p,frames,sound=True,width=1920,full=False):
 data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
 ss=data['streams'];a=[x for x in ss if x['codec_type']=='audio']
 assert len(a)==int(sound),(p,len(a))
 if sound:assert abs(float(a[0]['duration'])-frames/24)<.056 and a[0]['codec_name']=='aac',(p,a[0]['duration'])
 c=next(s for s in ss if s['codec_type']=='video')
 assert c['codec_name']=='h264'and c['pix_fmt']=='yuv420p'and c['width']==width and c['height']==1080
 assert int(c['nb_frames'])==frames and abs(float(c['duration'])-frames/24)<.001 and c['avg_frame_rate']=='24/1',(p,frames,c['nb_frames'],c['duration'],c['avg_frame_rate'])
 if full:ff('-threads','4','-i',p,'-map','0','-f','null','-')
 return dict(file=rel(p),sha256=sha(p),bytes=p.stat().st_size,frames=frames,picture=[width,1080],fps=24,audio=bool(a),duration=float(c['duration']))
@functools.lru_cache(None)
def scene(pl):
 root=V/'sets'/pl;m=get(root/'scene.json')
 assert sha(root/(pl+'.blend'))==m['model']
 assert m['sequence']==hashlib.sha256(json.dumps([q for q in tl if q['place']==pl],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
 for s in m['cuts']:
  q=tl[s['n']-1]
  assert s['sid']==q['sid']and q['key']==s['key']and s['end']-s['start']+1==q['frames']
 return m
@functools.lru_cache(None)
def proof(pl,mode):
 m=scene(pl);root=V/'sets'/pl;f=root/mode;sig=get(f/'batch.json')
 assert sig['model']==m['model']and sig['sequence']==m['sequence']and sig['resolution']==[1920,1080]
 if mode=='ink':
  assert sha(root/'raster/motion.npz')==sig['geometry'] and sig['renderer']==sha(V/'ink.py')
  assert sig['ss']==1.5 and all(sha(V/'skin'/k/'face.png')==h for k,h in sig['faces'].items())
 else:
  assert sig['mode']==mode and all(sha(V/code)==h for code,h in sig['hashes'].items())
 assert sig['frames']==m['cuts'][-1]['end']
 return f,sig
def sequence(q,mode):
 folder,sig=proof(q['place'],mode)
 span=next(k for k in scene(q['place'])['cuts']if k['n']==q['n'])
 yield from (folder/('%04d.jpg'%sel)for sel in range(span['start'],span['end']+1))
def streamcheck(pp):
 import io
 b=pp.read_bytes()
 if not b.startswith(b'\xff\xd8') or not b.endswith(b'\xff\xd9'):raise IOError(str(pp))
 with Image.open(io.BytesIO(b))as im:assert im.size==(1920,1080),pp
 return b
def integrity(pics):
 ids=[]
 for pp in pics:ids.append(hashlib.sha256(streamcheck(pp)).hexdigest())
 assert len(set(ids))>1,(pics[0],'镜内逐帧完全相同，请人工复查')
 return ids
base_opts=['-pix_fmt','yuv420p','-c:v','libx264','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','24000','-movflags','+faststart']
transform='scale=iw:ih:in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,setsar=1,format=yuv420p'
def clip(q):
 n=q['n'];path=qclip(n);mark=path.with_suffix('.json')
 pics=list(sequence(q,'white'));digests=integrity(pics)
 path.parent.mkdir(parents=True,exist_ok=True)
 binding=dict(original=scene(q['place'])['model'],key=q['key'],frames=digests,source=rel(pics[0]),last=rel(pics[-1]),codec='h264-crf15-b0',start=q['frame'])
 if path.exists()and mark.exists():
  a=get(mark)
  if a['binding']==binding and a['file']['sha256']==sha(path):return a['file']
 draft=path.with_suffix('.rendering.mp4')
 ff('-threads','2','-framerate','24','-start_number',str(int(pics[0].stem)),'-i',str(pics[0].parent/'%04d.jpg'),'-vf',transform,'-an','-frames:v',str(q['frames']),*base_opts,'-threads','5','-preset','veryfast','-crf','15','-sc_threshold','0','-g','144','-bf','0',draft)
 record=check(draft,q['frames'],False);draft.replace(path);record['file']=rel(path)
 dump(mark,dict(binding=binding,file=record))
 print('白模',n,q['sid'],record['frames'],record['sha256'][:10],flush=True)
 return record
def clips(sel):
 docs=[]
 for pl in (sel or get(V/'places.json')):
  m=scene(pl);picfolder,sig=proof(pl,'white')
  assert len(list(picfolder.glob('*.jpg')))==sig['frames']
  for c in m['cuts']:docs.append(clip(tl[c['n']-1]))
 print('逐镜白模复核',len(docs),sum(a['frames']for a in docs),flush=True)
def stitch():
 parts=[clip(q)for q in tl]
 assert len({x['sha256']for x in parts})==len(tl)
 dump(V/'clips/receipt.json',parts)
 lines=['ffconcat version 1.0']
 for q in tl:lines.extend(["file '%03d.mp4'"%q['n'],'duration %.9f'%(q['frames']/24)])
 script=V/'clips/reel.ffconcat';write(script,'\n'.join(lines)+'\n')
 source=gray();source.parent.mkdir(exist_ok=True,parents=True)
 draft=source.with_suffix('.making.mp4')
 ff('-f','concat','-safe','0','-i',script,'-map','0:v','-c:v','copy','-movflags','+faststart','-video_track_timescale','24000',draft)
 rec=check(draft,total,False,full=True);draft.replace(source);rec['file']=rel(source);dump(V/'clips/reel.json',rec)
 print('白模全片',rec,flush=True)
def clone(p,q):
 if p==q:return
 q.parent.mkdir(exist_ok=True,parents=True)
 if q.exists()and sha(q)==sha(p):return
 tmp=q.with_suffix('.writing'+q.suffix)
 shutil.copyfile(p,tmp);assert sha(tmp)==sha(p);tmp.replace(q)

if __name__=='__main__':clips(sys.argv[1:])
