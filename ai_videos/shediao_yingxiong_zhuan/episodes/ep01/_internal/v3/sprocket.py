"""《风雪惊变》第一集 · 本机彩色试映母带。
每镜按实渲的画面、场记、模型、同步白模、几何光学层和公用对白时钟制作。
分镜编码避免一个末镜的问题迫使重算全部前镜。无重定时，无帧插值，不调视频生成服务。
"""
from optFinish import *
import os, json, time, sys, hashlib
import subprocess as sp
from pathlib import Path
import numpy as np
import cv2
cv2.setNumThreads(1)
folder=master/'negatives'
ffcheck=['ffmpeg','-hide_banner','-loglevel','error','-y','-nostdin','-xerror']
@lru_cache(1)
def standard():
 return dict(grade=sha(V/'optFinish.py'),conform=sha(Path(__file__)),labels=sha(V/'dialogue.ass'),fps=24,rate=24000,shutter=149,grain=1.147,colors='BT.709 TV YUV420',mode='soft grade · 3D motion · real exposure · no retiming',crf=[14,15],timeline=sha(V/'timeline.json'))
def stamps(q):
 sid=q['sid'];pl=q['place'];_,cp=shot(sid)
 path=folder/(f"{q['n']:03d}_"+sid);path.mkdir(exist_ok=True,parents=True)
 original,scene_info=proof(pl,'cinema')
 root,g,view,lens=setting(pl);assert original==root
 stamp=get(gbase(pl)/(sid+'.json'))
 assert (stamp['start'],stamp['end'],stamp['sid'])==(cp['start'],cp['end'],sid)
 assert len(stamp['frames'])==q['frames']==cp['end']-cp['start']+1
 ref=qclip(q['n']);gray_stamp=get(ref.with_suffix('.json'))
 assert sha(ref)==gray_stamp['file']['sha256']and gray_stamp['binding']['original']==g['master']
 assert gray_stamp['binding']['key']==q['key']and len(gray_stamp['binding']['frames'])==q['frames']
 report=dict(item=q['n'],sid=sid,key=q['key'],place=pl,start=q['frame'],model=g['master'],geometry=g['motion'],lenses=g['program'],slate=sha(gbase(pl)/(sid+'.json')),white=sha(ref),setup=standard())
 return path,root,stamp,ref,report
def pts(p,frames):
 times=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts,dts,duration','-of','csv=p=0',str(p)]).splitlines()
 assert len(times)==frames and all(row==f'{i*1000},{i*1000},1000'.encode()for i,row in enumerate(times)),(p,len(times),times[-3:])
def process(q):
 sid=q['sid'];t0=time.perf_counter();p,root,stamp,ref,report=stamps(q)
 pl=q['place'];a=stamp['start'];b=stamp['end'];n=b-a+1;number=q['n']
 seal=p/'receipt.json';A=p/'grade.mp4';B=p/'stack.mp4'
 if seal.is_file():
  data=get(seal)
  assert data['binding']==report and sha(A)==data['grade']['sha256'] and sha(B)==data['stack']['sha256'],(sid,'revision collision')
  print('沿用',sid,flush=True)
  return data
 names=list(sequence(q,'cinema'));assert len(names)==n
 start=q['frame']
 color=f'[0:v]settb=expr=1/24,setpts=N+{start},scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,ass=dialogue.ass,setpts=PTS-STARTPTS'
 if number==1:color+=',fade=t=in:s=0:n=12'
 if number==len(tl):color+=f',fade=t=out:s={n-24}:n=24'
 color+=',split=2[del][ref];[1:v]settb=expr=1/24,setpts=N,setsar=1[w];[ref][w]hstack=inputs=2:shortest=1[pair]'
 out1=p/'grade.making.mp4';out2=p/'stack.making.mp4'
 cmd=ffcheck+['-filter_complex_threads','2','-f','rawvideo','-framerate','24','-video_size','1920x1080','-pixel_format','bgr24','-i','pipe:0','-threads','2','-i',str(ref),'-filter_complex',color]
 for label,crf,out,cores in [('del','14',out1,'4'),('pair','15',out2,'5')]:
  cmd+=['-map','['+label+']','-an',*base_opts,'-frames:v',str(n),'-threads',cores,'-preset','veryfast','-g','48','-sc_threshold','0','-bf','0','-crf',crf,'-fps_mode','passthrough',str(out)]
 hashes=[];pictures=[];stats=[]
 with sp.Popen(cmd,cwd=V,stdin=sp.PIPE)as proc:
  try:
   for i,image in enumerate(names):
    f=a+i
    raw,h=decode(image);hashes.append(h)
    aux=gbase(pl)/f'{f:04d}.png';assert sha(aux)==stamp['frames'][i],str(aux)
    data=pixels(aux);assert data.shape==(360,640,4)and data.dtype==np.uint16
    final=finish(raw,data,pl,f,sid)
    assert final.shape==(1080,1920,3) and final.dtype==np.uint8
    # Paired checksums and per-frame exposure measurements BEFORE the shared subtitles.
    pixels64=final[::12,::12]
    k=cv2.cvtColor(pixels64,cv2.COLOR_BGR2GRAY)
    diag=[round(float(k.mean()),3),round(float(k.std()),3),round(float((k>250).mean()),5),round(float((k<6).mean()),5)]
    assert diag[1]>2.9,(sid,f,diag)
    stats.append(diag);pictures.append(hashlib.sha256(pixels64.tobytes()).hexdigest())
    proc.stdin.write(final.data)
  finally:proc.stdin.close()
  if proc.wait():raise ValueError('ffmpeg '+sid)
 assert len(set(hashes))>1 and len(set(pictures))>1
 def commit(unfinished,file,width):
  report=check(unfinished,n,False,width=width)
  pts(unfinished,n);unfinished.replace(file);report['file']=rel(file);return report
 clip=commit(out1,A,1920);compare=commit(out2,B,3840)
 diag=np.array(stats)
 result=dict(binding=report,source=rel(names[0]),last=rel(names[-1]),hashes=hashes,unique=len(set(hashes)),samples=pictures,exposure=stats,grade=clip,stack=compare)
 dump(seal,result)
 elapsed=time.perf_counter()-t0
 print('显影',number,sid,n,'级差',round(diag[:,0].min(),2),round(diag[:,0].max(),2),'time',round(elapsed,2),'sec/frame',round(elapsed/n,3),clip['sha256'][:10],flush=True)
 return result
def conform(items,dest,score=None,kind='grade',whole=False):
 target=dest.with_suffix('.writing.mp4')
 width=1920 if kind=='grade'else 3840
 frames=sum(r['grade']['frames']for r in items)
 if whole:assert len(items)==215 and frames==total
 lines=['ffconcat version 1.0']
 for r in items:
  p=R/r[kind]['file'];assert sha(p)==r[kind]['sha256']
  lines.extend(["file '"+p.relative_to(folder).as_posix()+"'",'duration %.9f'%(r[kind]['frames']/24.)])
 script=folder/(('film'if whole else 'test')+'_'+kind+'.ffconcat')
 write(script,'\n'.join(lines)+'\n')
 cmd=['-f','concat','-safe','0','-i',script]
 if score:cmd+=['-i',str(score),'-map','0:v:0','-map','1:a:0','-c:a','copy']
 else:cmd+=['-map','0:v:0','-an']
 ff(*cmd,'-c:v','copy','-bsf:v','setts=pts=N*1000:dts=N*1000:duration=1000:time_base=1/24000','-movflags','+faststart','-video_track_timescale','24000',target)
 pts(target,frames);rec=check(target,frames,score is not None,width=width,full=True)
 if score:assert streamdigest(target,'a')==streamdigest(score,'a')
 if dest.exists()and whole:assert sha(dest)==rec['sha256']
 target.replace(dest);rec['file']=rel(dest)
 print('装片',rel(dest),frames,rec['sha256'],flush=True)
 return rec
def verify_sources(q,rehash=True):
 p,root,stamp,ref,report=stamps(q)
 r=get(p/'receipt.json');assert r['binding']==report
 assert r['grade']['frames']==r['stack']['frames']==len(r['hashes'])==len(r['exposure'])==q['frames']
 assert r['unique']==len(set(r['hashes']))>1
 if rehash:
  for p,h in zip(sequence(q,'cinema'),r['hashes'],strict=True):assert sha(p)==h,p
 return r
def assemble():
 records=[verify_sources(q)for q in tl]
 out=fp('film');out.parent.mkdir(exist_ok=True,parents=True)
 score=deliver_audio()
 footage={pl:proof(pl,'cinema')[1]for pl in get(V/'places.json')}
 for pl in footage:
  folder,sig=proof(pl,'cinema');assert len(list(folder.glob('*.jpg')))==sig['frames']
 reel=conform(records,out,score,whole=True)
 summaries=[dict(**r['binding'],**{k:r[k]for k in ('source','last','hashes','unique')})for r in records]
 dump(V/'qc/film-reel.json',dict(record=reel,renderer=footage,score=sha(score),ass=sha(V/'dialogue.ass'),shots=summaries,photography=standard()))
 graypath=gray('film');clone(gray(),graypath)
 w=check(graypath,total,False);assert w['sha256']==get(V/'clipsM/reel.json')['sha256']
 double=conform(records,pair('film'),score,kind='stack',whole=True)
 dump(V/'qc/film-pair-full.json',dict(sources=[reel,w],result=double,mode='single pass grade with synchronized spatial clips at source'))
if __name__=='__main__':
 cmd=sys.argv[1];args=sys.argv[2:]
 if cmd in ('test','write'):
  recs=[]
  for k in args:
   shots=[q for q in tl if q['place']==k or q['sid']==k]
   assert shots,k
   for q in shots:recs.append(process(q))
  if cmd=='test':
   for kind in ('grade','stack'):conform(recs,master/('proof_'+kind+'.mp4'),kind=kind)
 elif cmd=='assemble':assemble()
 elif cmd=='verify':
  for q in tl:print(q['sid'],verify_sources(q)['unique'])
 else:raise ValueError(cmd)
