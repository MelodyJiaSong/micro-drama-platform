from assemble7 import *
from screen7 import workprint
def ah(f):
 return subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(f),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-']).decode().strip()
def tweak():
 movie=cut/'market.mp4';old=cut/'third';old.mkdir(exist_ok=True)
 d=read(cut/'decode.json');sig=sha(movie);assert sig==d['sha']
 for f in ['decode.json','edl.json','sound.json','notes.json','market.mp4']:
  if not(old/f).exists():shutil.copy2(cut/f,old/f)
 ops=options();r=ops['ep1_s16_g2'];r['filter']=r['filter'].replace('lt(n,108)','lt(n,109)').replace('between(n,324,363)','between(n,325,364)').replace('(n-331)','(n-332)')
 save(cut/'notes.json',ops)
 o=cutlist();video(o);prev=read(old/'edl.json')
 assert all(o[k]==prev[k]for k in ['frames','items','cues','curve','chapters'])
 f=cut/'steady.mp4'
 ffcmd('-y','-i',cut/'picture.mp4','-i',old/'market.mp4','-map','0:v','-map','1:a','-map','1:s','-c','copy','-movflags','+faststart',f)
 s=probe(f)['streams'];assert int(s[0]['nb_frames'])==o['frames'] and abs(float(s[1]['duration'])-o['frames']/24)<.04 and s[2]['codec_name']=='mov_text'
 check=read(dat(2)/'final.json');prevfilm=cut/'second/market.mp4'
 assert sha(prevfilm)==check['audio'];assert ah(f)==ah(prevfilm)==ah(old/'market.mp4')
 print('verified audio',ah(f),flush=True)
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(f),'-f','null','-'],check=True)
 save(cut/'audio_match.json',dict(asr=sha(dat(2)/'final.json'),input=sha(prevfilm),stream=ah(f),film=sha(f)))
 for i in range(96):
  if read(cut/'screen.json')['movie']==sig:break
  time.sleep(3)
 assert read(cut/'screen.json')['movie']==sig
 shutil.copy2(cut/'screen.json',old/'screen.json')
 f.replace(movie);save(cut/'decode.json',dict(d,sha=sha(movie),timing=sha(cut/'edl.json')))
 print('final',sha(movie)[:14],flush=True);workprint()
if __name__=='__main__':tweak()
