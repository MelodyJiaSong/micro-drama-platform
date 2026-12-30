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
def review_base(pl):
 root=V/'sets'/pl
 return root/'spatial' if pl in get(V/'matched.json') else root
@functools.lru_cache(None)
def scene(pl,spatial=False):
 root=review_base(pl) if spatial else V/'sets'/pl
 m=get(root/'scene.json')
 assert sha(root/(pl+'.blend'))==m['model']
 assert m['sequence']==hashlib.sha256(json.dumps([q for q in tl if q['place']==pl],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
 for s in m['cuts']:
  q=tl[s['n']-1]
  assert s['sid']==q['sid']and q['key']==s['key']and s['end']-s['start']+1==q['frames']
 return m
@functools.lru_cache(None)
def proof(pl,mode):
 m=scene(pl,mode=='white');root=review_base(pl) if mode=='white' else V/'sets'/pl
 if mode=='ink':root=root/'cinema'
 f=root/mode;sig=get(f/'batch.json')
 assert sig['model']==m['model']and sig['sequence']==m['sequence']and sig['resolution']==[1920,1080]
 if mode=='ink':
  source=get(root/'raster/source.json');b=get(root/'scene_binding.json')
  assert source['exporter']==sha(V/'extractCinema.py') and source['optimizer']==sha(V/'mergeH.py')
  assert source['sha256']==sha(root/'raster/motion.npz')==sig['geometry'] and sig['renderer']==sha(V/'inkCinema.py')
  assert sig['performances']==b['digest']==source['model']==sha(root/b['file'])
  assert source['parent']==m['model']==b['binding']['model'] and source['sequence']==m['sequence']
  sig['scene_binding']=b
  assert sig['ss']==1.5 and all(sha(V/'skin'/k/'face.png')==h for k,h in sig['faces'].items())
 else:
  assert sig['mode']==('film' if mode=='cinema' else mode) and all(sha(V/code)==h for code,h in sig['hashes'].items())
 if mode=='cinema':
  b=get(f/'scene_binding.json')
  assert b['digest']==sha(f/b['file']) and b['binding']['source_script'] in sig['hashes'].values()
  assert all(b['binding'][a]==sig[a]for a in ['spp','model','sequence'])
  assert b['binding']['fps']==24 and b['meshes']>30
  sig['scene_binding']=b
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
 binding=dict(original=scene(q['place'],True)['model'],key=q['key'],frames=digests,source=rel(pics[0]),last=rel(pics[-1]),codec='h264-crf15-b0',start=q['frame'])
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
  m=scene(pl,True);picfolder,sig=proof(pl,'white')
  assert len(list(picfolder.glob('*.jpg')))==sig['frames']
  for c in m['cuts']:docs.append(clip(tl[c['n']-1]))
 print('逐镜白模复核',len(docs),sum(a['frames']for a in docs),flush=True)
def stitch(restamp=False):
 if restamp:
  parts=get(V/'clips/receipt.json')
  for q,r in zip(tl,parts,strict=True):
   f=qclip(q['n']);stamp=get(f.with_suffix('.json'));bi=stamp['binding']
   assert bi['original']==scene(q['place'],True)['model']and bi['key']==q['key']and r['sha256']==sha(f)
   assert r['frames']==q['frames']and r==stamp['file']and len(bi['frames'])==q['frames']
 else:parts=[clip(q)for q in tl]
 assert len({x['sha256']for x in parts})==len(tl)
 dump(V/'clips/receipt.json',parts)
 lines=['ffconcat version 1.0']
 for q in tl:lines.extend(["file '%03d.mp4'"%q['n'],'duration %.9f'%(q['frames']/24)])
 script=V/'clips/reel.ffconcat';write(script,'\n'.join(lines)+'\n')
 source=gray();source.parent.mkdir(exist_ok=True,parents=True)
 draft=source.with_suffix('.making.mp4')
 ff('-f','concat','-safe','0','-i',script,'-map','0:v','-c:v','copy','-bsf:v','setts=pts=N*1000:dts=N*1000:duration=1000:time_base=1/24000','-movflags','+faststart','-video_track_timescale','24000',draft)
 times=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts,dts,duration','-of','csv=p=0',str(draft)]).splitlines()
 assert len(times)==total and all(row==f'{i*1000},{i*1000},1000'.encode()for i,row in enumerate(times)),times[-2:]
 rec=check(draft,total,False,full=True);draft.replace(source);rec['file']=rel(source);dump(V/'clips/reel.json',rec)
 print('白模全片',rec,flush=True)
def clone(p,q):
 if p==q:return
 q.parent.mkdir(exist_ok=True,parents=True)
 if q.exists()and sha(q)==sha(p):return
 tmp=q.with_suffix('.writing'+q.suffix)
 shutil.copyfile(p,tmp);assert sha(tmp)==sha(p);tmp.replace(q)
def board():
 shots=get(V/'selection.json');ids=set()
 for q,r in zip(tl,shots,strict=True):
  assert q['key']==r['key']and q['sid']==r['sid']and q['frame']==r['frame']and q['frames']==r['length']
  file=R/r['source'];h=sha(file);assert h==r['sha256']and h not in ids;ids.add(h)
  with Image.open(file)as original:
   assert list(original.size)==r['size']and original.width>=1600 and original.height>=900
   original.verify()
 movie=V/'screening.mp4';record=check(movie,total,True,full=True)
 clone(movie,fp('board'));record['file']=rel(fp('board'))
 dump(V/'qc/board-reel.json',record|dict(originals=len(ids),selection=sha(V/'selection.json')))
 print('故事板',record)
def streamdigest(p,k):
 data=sp.check_output(['ffmpeg','-loglevel','error','-nostdin','-xerror','-i',str(p),'-map',f'0:{k}:0','-c','copy','-f','hash','-hash','sha256','-'])
 return data.decode('ascii').strip().split('=')[-1]
def deliver_audio():
 src=V/'soundtrack_E.m4a';binding=get(E/'cue/_internal/v3/mixE/binding.json')
 assert sha(src)==binding['files'][rel(src)]
 for file,sig in binding['files'].items():assert sha(R/file)==sig
 assert binding['sampleCount']==total*2000 and binding['voices']==0
 return src
def mixboard():
 stage=V/'screening.mp4'
 assert sha(stage)=='6e067e2b45d9d4efa4d7cb074c5ff39c8036a77add2f6cdf66a9344d2a26df04'
 base=check(stage,total)
 mov=fp('board');dr=mov.with_suffix('.remix.mp4')
 score=deliver_audio()
 ff('-i',stage,'-i',score,'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',dr)
 result=check(dr,total,full=True)
 elementary=streamdigest(dr,'v');es=streamdigest(dr,'a')
 assert elementary==streamdigest(stage,'v')and es==streamdigest(score,'a')
 assert sha(mov) in (base['sha256'],result['sha256']),'存在未识别的剪辑，先核查'
 dr.replace(mov);result['file']=rel(mov)
 assert len(get(V/'selection.json'))==215
 dump(V/'qc/board-E-reel.json',dict(reviewed=base,digest_v=elementary,digest_a=es,audio=sha(score),originals=215,selected=sha(V/'selection.json'),record=result))
 print('同图换声',result,elementary)
def pairfilm(k):
 # Shared time source, no separate player skew. The app displays the selected half at full frame.
 p=fp(k);white=gray(k);clone(gray(),white)
 a=check(p,total);b=check(white,total,False)
 assert b['sha256']==get(V/'clips/reel.json')['sha256']
 target=pair(k);temp=target.with_suffix('.making.mp4')
 ff('-threads','4','-i',p,'-threads','4','-i',white,'-filter_complex_threads','3','-filter_complex','[0:v][1:v]hstack=inputs=2:shortest=1[v]','-map','[v]','-map','0:a:0','-c:a','copy',*base_opts,'-preset','veryfast','-crf','15','-threads','10','-g','48',temp)
 rec=check(temp,total,width=3840,full=True);assert streamdigest(temp,'a')==streamdigest(p,'a');temp.replace(target);rec['file']=rel(target)
 dump(V/'qc'/(k+'-pair.json'),dict(sources=[a,b],result=rec))
 print(k,rec)
def animation(k):
 assert k in ('film','python')
 mode='cinema' if k=='film' else 'ink'
 for pl in get(V/'places.json'):
  folder,sig=proof(pl,mode);assert len(list(folder.glob('*.jpg')))==sig['frames'],(pl,'render unfinished')
 target=fp(k);target.parent.mkdir(exist_ok=True,parents=True)
 out=target.with_suffix('.rendering.mp4')
 score=deliver_audio()
 vf=transform+',fps=24,ass=dialogue.ass,fade=t=in:s=0:n=12,fade=t=out:s='+str(total-24)+':n=24'
 cmd=['ffmpeg','-y','-loglevel','error','-xerror','-nostdin','-filter_threads','5','-threads','4','-framerate','24','-f','image2pipe','-vcodec','mjpeg','-i','pipe:0','-i',str(score),'-map','0:v:0','-map','1:a:0','-vf',vf,'-t',str(duration),*base_opts,'-threads','12','-preset','fast','-crf','15','-g','48','-c:a','copy',str(out)]
 report=[]
 with sp.Popen(cmd,cwd=V,stdin=sp.PIPE)as proc:
  try:
   for q in tl:
    ids=[];pics=list(sequence(q,mode))
    for f in pics:
     b=streamcheck(f);ids.append(hashlib.sha256(b).hexdigest());proc.stdin.write(b)
    assert len(ids)==q['frames'] and len(set(ids))>=2,(q['n'],'全镜静止')
    report.append(dict(item=q['n'],sid=q['sid'],key=q['key'],source=rel(pics[0]),last=rel(pics[-1]),start=q['frame'],model=scene(q['place'])['model'],hashes=ids,unique=len(set(ids))))
    print(k,q['n'],q['sid'],len(set(ids)),len(ids),flush=True)
  finally:proc.stdin.close()
  if proc.wait():raise ValueError('ffmpeg failed')
 rec=check(out,total,True,full=True);assert streamdigest(out,'a')==streamdigest(score,'a');out.replace(target);rec['file']=rel(target)
 dump(V/'qc'/(k+'-reel.json'),dict(record=rec,renderer={pl:proof(pl,mode)[1]for pl in get(V/'places.json')},score=sha(score),ass=sha(V/'dialogue.ass'),shots=report))
 print(k,rec)
if __name__=='__main__':
 task=sys.argv[1]
 if task=='clip':clips(sys.argv[2:])
 elif task in ('stitch','restamp'):stitch(task=='restamp')
 elif task=='board':board()
 elif task=='remix':mixboard()
 elif task=='pair':pairfilm(sys.argv[2])
 elif task=='animation':animation(sys.argv[2])
 else:raise ValueError(task)
