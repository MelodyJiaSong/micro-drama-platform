from common108 import *
import cv2
from mix108 import mix
from fractions import Fraction
P=read(W/'plan.json');d=read(src)
def conform(cfg):
 out=[];cursor=0;fps=cfg['fps'];clips=W/'picture';clips.mkdir(exist_ok=True)
 for g in P['groups']:
  k=g['id'];audit=read(W/k/'video.json');p=Path(audit['file'])
  assert audit['sha']==sha(p)
  v=next(s for s in audit['probe']['streams']if s['codec_type']=='video');framesInfo=read(W/(k+'.frames.json'));rate=round(framesInfo['fps']);assert rate==fps,(k,rate,fps)
  count=framesInfo['frames']
  stage=cfg['video'].get(k,{})
  row=dict(id=k,t=cursor/fps,srcSha=audit['sha'],submit_id=audit['sid'],fps=rate,segments=[])
  for j,interval in enumerate(stage.get('cuts',[[0,count]])):
   a,b=interval;assert b<=count and b>a>=0
   frames=round((b-a)/rate*fps)
   if cursor+frames>round((row['t']+g['seconds'])*fps):frames=round((row['t']+g['seconds'])*fps)-cursor
   assert frames>0
   post=stage.get('filter','')
   blend=stage.get('dissolve')and j==0
   if blend:post='sea-cross14'
   params=[audit['sha'],fps,a,b,frames,post,17]
   ref=hashlib.sha256(str(params).encode()).hexdigest()[:12];tmp=clips/f'{k}_{j}_{ref}.mp4'
   if not tmp.exists():
    flt=f'trim=start_frame={a}:end_frame={b},settb=1/24000,setpts=N*1000,fps={fps},scale=1280:720:flags=lanczos,setsar=1,format=yuv420p,trim=end_frame={frames}'+(','+post if post else '')
    if blend:
     flt=('trim=end_frame=134,settb=1/24000,setpts=N*1000,fps=24,format=yuv444p,split=2[a][b];[a]trim=end_frame=120,setpts=PTS-STARTPTS[sea];[b]trim=start_frame=120,setpts=PTS-STARTPTS[bay];[sea][bay]xfade=transition=fade:duration=0.5833333:offset=4.4166667,format=yuv420p,setsar=1,trim=end_frame=120')
    sp.run(['ffmpeg','-y','-v','error','-nostdin','-i',str(p),'-vf',flt,'-an','-c:v','libx264','-threads','6','-preset','fast','-crf','16','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','90000',str(tmp)],check=True)
   assert abs(float(probe(tmp)['streams'][0]['duration'])-frames/fps)<.0001,tmp
   seg=dict(t=cursor/fps,src=a/rate,frm=[a,b],path=rel(tmp),end=(cursor+frames)/fps,filter=post)
   if stage.get('dissolve'):
    if j==0:seg.update(post=.08)
    else:seg.update(pre=.58)
   row['segments'].append(seg);cursor+=frames
  row['end']=cursor/fps
  out.append(row)
 return out
def export(cfg):
 edl=conform(cfg);save(W/'edit.json',edl)
 ls=W/'picture.ffconcat';ls.write_text(''.join("file '"+Path(s['path']).resolve().as_posix()+"'\n"for row in edl for s in row['segments']),encoding='utf8')
 mix(edl,cfg['sound'])
 cand=W/'master.mp4'
 sp.run(['ffmpeg','-y','-v','error','-nostdin','-f','concat','-safe','0','-i',str(ls),'-i',str(W/'mix.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-metadata','title=渡海入林 · 守林者','-map_chapters','-1',str(cand)],check=True)
 print(probe(cand));return edl
def publish(cfg,edl):
 from tools import preview_handoff
 cand=W/'master.mp4';sig=sha(cand);tok=sig[:12];folder=E/'previews/ep03_grove_native108';folder.mkdir(exist_ok=True,parents=True)
 mp=folder/('forest_'+tok+'.mp4');shutil.copyfile(cand,mp)
 fr=folder/'_internal'/tok;fr.mkdir(exist_ok=True,parents=True)
 d.update(title='第 3 集 · 渡海入林',tagline='上岸 · 林中伏击 · 迎战大叶妖　｜　Seedance 同期对白 · 游戏原曲',items=P['items'],chapters=d['chapters'][:3],video=rel(mp),duration=edl[-1]['end'],sha256=sig,editVersion=tok,seedance=dict(cutSha256=sig,model='Seedance 2.5',format='16:9 · 720p',groups=P['groups']))
 d['navigation']=[d['navigation'][0],{'label':'对照走位白模','href':'/episode-preview?path='+rel(src.parent)}]
 cap=cv2.VideoCapture(str(mp))
 for g,row in zip(P['groups'],edl):
  k=g['id'];stage=cfg['video'][k]
  shots=g['shots'];ids=[s['item']-1 for s in shots]
  edges=[row['t']]+[row['t']+t/cfg['fps'] for t in stage['bounds']]+[row['end']]
  assert len(edges)==len(ids)+1 and all(a<b for a,b in zip(edges,edges[1:])),(k,edges)
  for j,n in enumerate(ids):
   i=d['items'][n];im=fr/('frame_%02d.jpg'%(n+1))
   cap.set(cv2.CAP_PROP_POS_FRAMES,round((edges[j]+edges[j+1])*.5*cfg['fps']));ok,x=cap.read();assert ok
   cv2.imencode('.jpg',x,[int(cv2.IMWRITE_JPEG_QUALITY),90])[1].tofile(str(im))
   i.update(t=edges[j],end=edges[j+1],image=rel(im),badge=f'{k} · 同期实拍素材剪辑'.replace('同期实拍素材剪辑','Seedance 成片'))
   if str(n+1)in cfg.get('descriptions',{}):
    i['note']=i['detail']=cfg['descriptions'][str(n+1)]
   if str(n+1)in cfg.get('titles',{}):i['title']='镜头 %02d · '%(n+1)+cfg['titles'][str(n+1)]
   if str(n+1)in cfg.get('lines',{}):i['subtitle']=cfg['lines'][str(n+1)]
  print(k,round(row['t'],2),round(row['end'],2))
 cap.release()
 for c in d['chapters']:c['t']=next(i['t']for i in d['items']if i['chapter']==c['id'])
 d['notes']=[dict(title='审看片',items=cfg['notes'])]
 print(preview_handoff.check(d));save(fr/'timeline.json',edl);save(fr/'mix.json',read(W/'mix.json'));save(fr/'edit-config.json',cfg);save(fr/'copy.json',d);save(folder/'preview.json',d)
 print('http://127.0.0.1:8766/episode-preview?path='+rel(folder)+'&v='+tok)
if __name__=='__main__':
 cfg=read(W/'cut.json')
 if 'encode'in sys.argv:export(cfg)
 if 'publish'in sys.argv:publish(cfg,read(W/'edit.json'))

