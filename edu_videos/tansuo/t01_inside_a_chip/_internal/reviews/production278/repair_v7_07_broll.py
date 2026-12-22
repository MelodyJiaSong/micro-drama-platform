"""Keep original native dialogue; replace erroneous PCB visuals with reviewed structure."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278'
source=P/'renders/production278/native/v7_07/video.mp4';broll=P/'renders/production278/native/v7_10b/video.mp4';out=source.parent/'structure_repair';out.mkdir(exist_ok=True);video=out/'video.mp4'
filters='[1:v]trim=start=0:duration=7.5,setpts=PTS-STARTPTS,crop=640:360:640:360,scale=1280:720,fps=24,setsar=1[b];[0:v]trim=start=7.5,setpts=PTS-STARTPTS,crop=1152:648:0:0,scale=1280:720,fps=24,setsar=1[t];[b][t]concat=n=2:v=1:a=0,format=yuv420p[v]'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-i',str(broll),'-filter_complex',filters,'-map','[v]','-map','0:a:0','-c:v','libx264','-preset','fast','-crf','18','-c:a','copy','-movflags','+faststart',str(video)],check=True)
subprocess.run(['ffmpeg','-v','error','-xerror','-err_detect','explode','-i',str(video),'-f','null','-'],check=True)
def ah(p):return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a','-f','md5','-']).decode().strip()
original=ah(source);derived=ah(video);assert original==derived
report={'operation':'Remove erroneous PCB depiction G2-SA-01 using reviewed structure B-roll and a crop; no generation','source':source.relative_to(ROOT).as_posix(),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'broll':broll.relative_to(ROOT).as_posix(),'broll_sha256':hashlib.sha256(broll.read_bytes()).hexdigest(),'output':video.relative_to(ROOT).as_posix(),'output_sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'segments':[{'start':0,'end':7.5,'video':'v7_10b 0–7.5s pure right-bottom structure crop; no visible speaking face'},{'start':7.5,'end':'source end','video':'v7_07 current actual performance upper-left crop removes PCB foreground'}],'audio':'byte-copy v7_07 original native audio, complete original 2 lines','source_audio_pcm_md5':original,'output_audio_pcm_md5':derived,'audio_pcm_identical':True,'qc':'pending independent actual-output review'}
(R/'v7_07_structure_repair.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({'output':report['output'],'audio_pcm_identical':True}))
