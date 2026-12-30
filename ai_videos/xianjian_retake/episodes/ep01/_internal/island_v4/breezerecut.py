from breezepublish import *
import os
f=cut/'master.mp4'
tmp=cut/'waterway';tmp.mkdir(exist_ok=True)
start=11113;stop=12777;base='825d01103cf505481a94627ed93a27ad75c0a5b42167368d953fbe8dc18f511a'
def stage():
 if not(tmp/'before.mp4').exists():
  assert sha(f)==base
  os.link(f,tmp/'before.mp4')
 assert sha(tmp/'before.mp4')==base
 for name in ['analysis.json','points.json']:
  if not (tmp/name).is_file():shutil.copy2(cut/name,tmp/name)
 src=tmp/'before.mp4'
 a=tmp/'a.mp4';b=tmp/'b.mp4';c=tmp/'c.mp4'
 for dest,ss,num in [(a,0,start),(c,stop,17594-stop)]:
  run(['-ss',format(ss/24,'.8f'),'-i',src,'-map','0:v','-c:v','copy','-frames:v',num,dest])
  print(dest.name,info(dest),flush=True)
  assert int(info(dest)[0]['nb_frames'])==num
 ks=[f'ep1_s37_g{i}'for i in (2,3,4)]
 for k in ks:
  assert (clips/(k+'.mp4')).exists()
 (cut/'subsection.txt').write_text('\n'.join("file '"+(clips/(k+'.mp4')).as_posix()+"'"for k in ks),'utf8')
 run(['-f','concat','-safe',0,'-threads',4,'-i','subsection.txt','-an','-vf','settb=1/24,setpts=N+11113,setsar=1,subtitles=zh.ass,setpts=PTS-STARTPTS,format=yuv420p','-c:v','libx264','-threads','8','-preset','veryfast','-crf','15','-g','42','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',b],cut)
 assert int(info(b)[0]['nb_frames'])==stop-start
 (tmp/'three.txt').write_text("file 'a.mp4'\nduration 463.041667\nfile 'b.mp4'\nduration 69.333333\nfile 'c.mp4'\n",'utf8')
 final=tmp/'next.mp4'
 run(['-f','concat','-safe',0,'-i','three.txt','-i',cut/'live.m4a','-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',final],tmp)
 print('ready',dur(final,17594),flush=True)
 rows=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',final],text=True).splitlines()
 assert sorted(round(float(x)*24) for x in rows)==list(range(17594))
 # Check the frames straddling every splice against the original and the new inserts.
 def joinframes(path,at,limit):
  buf=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(at/24),'-threads','4','-i',path,'-an','-frames:v',str(limit),'-vf','scale=220:124','-f','rawvideo','-pix_fmt','gray','-'])
  return np.frombuffer(buf,np.uint8).reshape(limit,124,220)
 for p,offset in [(start,0),(stop,stop-start-6)]:
  frames=joinframes(final,p-6,12);old=joinframes(src,p-6,12);new=joinframes(b,offset,6)
  if p==start:old[6:] if False else None
  assert np.array_equal(frames,np.concatenate((old[:6],new)if p==start else(new,old[6:]))),p
 data=joinframes(b,0,stop-start)
 assert data.std(axis=(1,2)).min()>2 and data.mean(axis=(1,2)).max()<218
 o=rd(tmp/'points.json');o['sha']=sha(final);o['shots']=realign(o['shots'])
 qc=rd(tmp/'analysis.json');ds=np.abs(np.diff(data.astype('f'),axis=0)).mean(axis=(1,2))
 qc['cuts']=sorted([x for x in qc['cuts']if not start<x<stop]+[i+start+1 for i,v in enumerate(ds) if v>18 and v>=max(ds[max(0,i-2):i+3])])
 qc['holds']=[x for x in qc['holds']if x[1]<start or x[0]>=stop]
 flags=np.where(ds<.52)[0]
 for p in np.split(flags,np.where(np.diff(flags)!=1)[0]+1):
  if len(p)>=17:qc['holds'].append([start+int(p[0]),start+int(p[-1])])
 qc['base']=base;qc['replacement']=[start,stop];qc['sha']=o['sha']
 oldDir=room/base[:12];folder=room/o['sha'][:12];folder.mkdir(exist_ok=True,parents=True)
 picks=[];dscr=[]
 for j,x in enumerate(o['shots']):
  name='frame_%03d.jpg'%j
  if start<=x['frame']<stop:
   picks.append((x['frame']+x['stop'])//2-start);dscr.append((name,x['title']))
  elif not(folder/name).exists():shutil.copy2(oldDir/name,folder/name)
 select='select='+ '+'.join('eq(n\\,'+str(x)+')'for x in picks)+',scale=480:270'
 run(['-threads',6,'-i',b,'-an','-vf',select,'-fps_mode','passthrough','-start_number',0,'-q:v',2,tmp/'new_%02d.jpg'])
 for j,(name,_)in enumerate(dscr):shutil.copy2(tmp/('new_%02d.jpg'%j),folder/name)
 grid('production45/assembly/clean',[(t,folder/name)for name,t in dscr],4,270,152)
 assert len(dscr)==18
 final.replace(f);save(cut/'points.json',o);save(cut/'analysis.json',qc)
 print('checked',o['sha'],len(picks),flush=True)
if __name__=='__main__':stage()
