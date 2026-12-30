"""Remove projected face contamination while retaining all native dialogue."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278'
source=P/'renders/production278/native/v7_35/video.mp4';broll=P/'renders/production278/native/v7_14/video.mp4';out=source.parent/'face_projection_repair_v3';out.mkdir(exist_ok=True);video=out/'video.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(source)]));duration=float(next(s for s in probe['streams']if s['codec_type']=='video')['duration']);tail=duration-5.0
filters=f'[0:v]trim=start=0:duration=5,setpts=PTS-STARTPTS,fps=24,setsar=1[h];[1:v]trim=start=0:duration={tail},setpts=PTS-STARTPTS,scale=1280:720,fps=24,setsar=1[b];[h][b]concat=n=2:v=1:a=0,format=yuv420p[v]'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-i',str(broll),'-filter_complex',filters,'-map','[v]','-map','0:a:0','-c:v','libx264','-preset','fast','-crf','18','-c:a','copy','-movflags','+faststart',str(video)],check=True)
subprocess.run(['ffmpeg','-v','error','-xerror','-err_detect','explode','-i',str(video),'-f','null','-'],check=True)
def ah(p):return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a','-f','md5','-']).decode().strip()
original=ah(source);derived=ah(video);assert original==derived
report={'operation':'G6B-SA-01 projected face contamination removal, no generation','source':source.relative_to(ROOT).as_posix(),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'broll':broll.relative_to(ROOT).as_posix(),'broll_sha256':hashlib.sha256(broll.read_bytes()).hexdigest(),'output':video.relative_to(ROOT).as_posix(),'output_sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'segments':[{'start':0,'end':5.0,'video':'original current v7_35 before visible face contamination'},{'start':5.0,'end':duration,'video':'reviewed v7_14 pure structure close-up of two connection layers; no characters in the source'}],'audio':'complete original native dialogue bitstream, no TTS','source_audio_pcm_md5':original,'output_audio_pcm_md5':derived,'audio_pcm_identical':True,'qc':'pending independent actual-output review'}
(R/'v7_35_projection_repair_v3.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({'output':report['output'],'audio_pcm_identical':True,'duration':duration}))
