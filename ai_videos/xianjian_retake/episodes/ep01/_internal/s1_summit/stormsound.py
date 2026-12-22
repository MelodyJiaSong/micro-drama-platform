from nightfall import *
import subprocess
mapping={'bend_review_s1':'storm_review_s1','bend_review_s1_s6':'storm_review_s1_s6','bend_photo_review':'storm_photo_review'}
def mix(old):
 p=ep/'previews'
 src=read(p/old/'audio_preview.json')
 out=p/mapping[old]/'_internal/sound.m4a'
 out.parent.mkdir(exist_ok=True,parents=True)
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(folder/'opening.wav'),'-i',str(root/src['audio']),'-filter_complex','[0:a]aresample=48000,atrim=end_sample=1200000,asetpts=PTS-STARTPTS[a];[1:a]aresample=48000,atrim=start_sample=1200000,asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1[out]','-map','[out]','-c:a','aac','-b:a','224k','-movflags','+faststart',str(out)],check=True)
 sec=float(probe(out)['streams'][0]['duration'])
 print(old,sec,src['items'][-1]['end'],flush=True)
 assert abs(sec-src['items'][-1]['end'])<.08
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:list(pool.map(mix,mapping))

