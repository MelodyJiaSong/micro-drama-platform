from shorepublish import *
def video_sha(p):
 return subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(p),'-map','0:v:0','-c','copy','-f','hash','-']).decode().strip()
def promote_audio():
 previous=rd(screen/'preview.json')
 p=R/previous['video'];movie=F/'film.mp4'
 src=previous['sha256']
 assert sha(p)==src==rd(F/'verify.json')['sha']
 target=sha(movie)
 assert previous['duration']==N/24
 dur(movie,N)
 v=video_sha(p)
 assert video_sha(movie)==v==video_sha(F/'picture.mp4')
 assert 'Peak:' in (F/'safe.log').read_text('utf-16',errors='replace') or 'Peak:' in (F/'safe.log').read_text('utf-8',errors='replace')
 print('video bitstream identical',v,src,target,flush=True)
 old=screen/'_internal'/src[:12];new=screen/'_internal'/target[:12]
 new.mkdir(exist_ok=True)
 for img in old.glob('frame_*.jpg'):
  if not(new/img.name).exists():shutil.copy2(img,new/img.name)
  assert sha(new/img.name)==sha(img)
 assert len(list(new.glob('frame_*.jpg')))==238
 vv=rd(F/'verify.json');vv.update(sameVideoAs=src,videoDigest=v,sha=target)
 save(F/'verify.json',vv)
 give()
 after=rd(screen/'preview.json')
 assert [[x['t'],x['end']] for x in previous['items']]==[[x['t'],x['end']] for x in after['items']]
 print('verified audio update',target,flush=True)
if __name__=='__main__':promote_audio()

