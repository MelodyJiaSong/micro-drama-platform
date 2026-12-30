from posttitles import *
H=B/'harbour'
keys=['ep1_s29_g1','ep1_s29_g2','ep1_s30_g1']
def path(k):return R/rd(H/f'ledger/{k}.json')['path']
def reviewed(k):
 q=path(k);assert q.is_file()
 z=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,nb_frames,avg_frame_rate,duration,sample_rate','-of','json',str(q)]))
 v=next(t for t in z['streams']if t['codec_type']=='video')
 print(k,v,flush=True);assert abs(int(v['nb_frames'])-float(v['duration'])*24)<2
 m=int(v['nb_frames'])
 if not(U/f'{k}.jpg').exists():
  strip(q,k,[i/24 for i in [2,*range(16,m-9,17),m-3]],4,296,184)
  fexec(['-i',q,'-vn','-ar',48000,'-ac',2,'-c:a','pcm_f32le',k+'.wav'])
 wr(C/(k+'.json'),dict(path=rel(q),sha=sha(q),media=z,count=m))
def transcript(k):
 from islandadr import invoke,mc,RequestLog,save
 v=C/(k+'-words.json');f=C/(k+'-track.mp3');memo=C/(k+'-asr.json')
 if not v.exists()and not memo.exists():
  fexec(['-i',path(k),'-vn','-ar',24000,'-ac',1,'-b:a','128k',f])
  args=['transcribe','--audio',str(f),'--out',str(v),'--authorization','用户要求重拍渡口，核验同期声与字幕时点']
  save(memo,dict(argv=args,source=RequestLog.file(f),target=rel(v)))
  invoke('creation transcribe',rd(memo),lambda:mc.provider_cli('creation',args))
 if v.exists():print(str(rd(v)['actual_transcription'].get('text'))[:220])
if __name__=='__main__':
 for k in keys:
  if rd(H/f'ledger/{k}.json').get('path'):reviewed(k)
 if not (U/'attach.jpg').exists():strip(mov2,'attach',[366.3,369.05,369.7,370.32,374.4,376,377,380,381.46,382,383,385,387,390,393,397],4,294,183)
 if rd(H/f'ledger/{keys[-1]}.json').get('path'):transcript(keys[-1])
