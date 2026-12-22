from timeline9 import *
from concurrent.futures import ThreadPoolExecutor
cache=rd/'picture';cache.mkdir(exist_ok=True)
def ff(*cmd):
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y',*map(str,cmd)],check=True)
def probe(f):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))['streams']
def part(z):
 f=z['path']
 if not f:return None
 assert sha(f)==z['sha']
 a,b=z['frames']
 key=z['key'];extra=z['fx']
 # Work at 24p and in the gamma and colour matrix used by the reviewed cut.
 common="scale=1280:720:flags=lanczos:out_color_matrix=bt709,setsar=1,format=yuv420p"
 tone=''
 if key.startswith('ep1_s13_') and a!=0:tone='eq=gamma=1.018:saturation=0.966'
 if key.startswith('ep1_s14_'):tone='colorbalance=rm=0.020:gm=0.004:bm=-0.013:pl=1'
 if key.startswith('ep1_s12_'):tone='eq=gamma=1.02:saturation=0.96'
 vf=','.join(s for s in ['fps=24',f'trim=start_frame={a}:end_frame={b}','setpts=PTS-STARTPTS',extra,tone,common] if s)
 file=cache/(key+'_'+hashlib.sha256((z['sha']+vf).encode()).hexdigest()[:12]+'.mp4')
 if not file.exists():
  tmp=file.with_suffix('.temp.mp4')
  ff('-threads',2,'-i',f,'-an','-filter_threads',2,'-vf',vf,'-c:v','libx264','-crf',14,'-preset','veryfast','-threads',3,'-g',24,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale',24000,tmp)
  assert int(probe(tmp)[0]['nb_frames'])==z['count'],(z,tmp)
  tmp.replace(file)
 return file
def render(q):
 with ThreadPoolExecutor(4)as t:parts=list(t.map(part,q['clips']))
 print('parts',len([p for p in parts if p]),len(parts),flush=True)
 if None in parts:return
 for z,p in zip(q['clips'],parts):z['grade']=rel(p)
 txt=rd/'v.txt';txt.write_text(''.join("file '"+p.as_posix()+"'\nduration %.9f\n"%(z['count']/24)for p,z in zip(parts,q['clips'])),'utf8')
 ff('-f','concat','-safe',0,'-i',txt,'-map','0:v:0','-c','copy','-an','-video_track_timescale',24000,rd/'video.mp4')
 st=probe(rd/'video.mp4')[0];assert int(st['nb_frames'])==q['frames'] and abs(float(st['duration'])-q['frames']/24)<.001,st['duration']
 save(rd/'picture.json',dict(sha=sha(rd/'video.mp4'),frames=q['frames'],parts=[rel(p)for p in parts],edl=sha(rd/'edit.json')))
if __name__=='__main__':render(read(rd/('plan.json' if 'plan'in sys.argv else 'edit.json')))
