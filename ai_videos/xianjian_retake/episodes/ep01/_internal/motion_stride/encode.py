from pathlib import Path
import subprocess as sp,sys,json,hashlib
w=Path(__file__).resolve().parent
dest=w.parents[1]/'previews/block_stride_v4'
old=dest.parent/'block_dream_v3'
def ff(*args):
 return sp.check_output(['ffmpeg','-nostdin','-v','error','-y','-threads','4',*map(str,args)])
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def video(f):return [l.split()[-1]for l in ff('-i',f,'-map','0:v','-an','-f','framemd5','-').splitlines()if not l.startswith(b'#')]
if __name__=='__main__':
 dest.mkdir(exist_ok=True,parents=True)
 assert len(list((w/'proxy_frames').glob('s*.jpg')))==827
 for n,start,count in [('A',0,468),('B',468,359)]:
  ff('-framerate',24,'-start_number',start,'-i',w/'proxy_frames/s%04d.jpg','-frames:v',count,'-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf',15,'-preset','veryfast','-g','24','-force_key_frames','10.16666667','-threads','6','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-an','-movflags','+faststart',dest/(n+'.mp4'))
  print(n,count,flush=True)
 (w/'join.txt').write_text(''.join("file '"+(dest/(n+'.mp4')).as_posix()+"'\n" for n in 'AB'),'utf8')
 ff('-f','concat','-safe',0,'-i',w/'join.txt','-i',old/'joined.mp4','-map','0:v','-map','1:a:0','-c','copy','-movflags','+faststart',dest/'joined.mp4')
 def audio(fp):return ff('-i',fp,'-map','0:a','-c','copy','-f','hash','-')
 assert audio(old/'joined.mp4')==audio(dest/'joined.mp4')
 ff('-i',dest/'A.mp4','-map','0:v','-c','copy','-f','segment','-segment_times','10.16','-reset_timestamps','1',w/'A%d.mp4')
 x,y,b=[video(f) for f in (w/'A0.mp4',w/'A1.mp4',dest/'B.mp4')]
 assert [len(x),len(y),len(b)]==[244,224,359]and x+y==video(dest/'A.mp4')
 print('decoded A split verified, audio unchanged',flush=True)

