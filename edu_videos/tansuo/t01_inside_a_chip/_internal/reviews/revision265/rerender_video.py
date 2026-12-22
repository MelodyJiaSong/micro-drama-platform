"""Re-encode with consistent color metadata; finalized audio stays byte-identical."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
import subprocess
from annotations import command

P=Path(__file__).resolve().parents[3]
ROOT=P.parents[2]
W=P/'renders/review265/storyboard_cut'
read=lambda f:json.loads(f.read_text(encoding='utf8'))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
write=lambda f,d:f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
tl=read(P/'production_timeline.review265.json')
preview_path=P/'previews/review265_zh/preview.json'
preview=read(preview_path)
video=ROOT/preview['video']
old_sha=sha(video)
audio=ROOT/preview['source_audio']
assert sha(audio)==preview['source_audio_sha256']

def encode(shot):
    output=W/f"segments/{shot['id']}.mp4"
    if shot['kind']=='endcard':
        args=['ffmpeg','-v','error','-y','-loop','1','-i',str(W/'endcard.png'),
            '-vf','scale=1280:720:out_color_matrix=bt709:out_range=tv,setsar=1,fps=24,format=yuv420p',
            '-frames:v',str(round(shot['duration']*24)),'-c:v','libx264','-profile:v','main','-level:v','3.1',
            '-preset','veryfast','-crf','20','-threads','2','-color_range','tv','-colorspace','bt709',
            '-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','24000','-an','-movflags','+faststart',str(output)]
    else:args=command(shot,P/'storyboard'/shot['image'],output,shot['duration'])
    subprocess.run(args,check=True)
    return output
with ThreadPoolExecutor(max_workers=4) as pool:segments=list(pool.map(encode,tl['shots']))
listing=W/'segments_concat.txt'
listing.write_text('\n'.join(f"file '{f.as_posix()}'" for f in segments)+'\n',encoding='utf8')
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(listing),'-i',str(audio),
    '-map','0:v:0','-map','1:a:0','-c','copy','-t',f"{tl['duration']:.3f}",'-movflags','+faststart',str(video)],check=True)
subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(video)]))
v=next(s for s in probe['streams'] if s['codec_type']=='video')
assert v['color_range']=='tv' and v['color_space']=='bt709'
preview['video_sha256']=sha(video);preview['duration']=float(probe['format']['duration'])
write(preview_path,preview)
report=read(W/'render_report.json');report.update(sha256=sha(video),probe=probe,duration=preview['duration'])
write(W/'render_report.json',report)
write(W/'color_consistency_fix.json',{'old_video_sha256':old_sha,'video_sha256':sha(video),
    'reason':'Concat carried JPEG full-range metadata into the limited-range endcard. All segments now TV BT709.',
    'audio_sha256_unchanged':sha(audio),'video_color_range':v['color_range'],'video_color_space':v['color_space']})
print(json.dumps({'video_sha256':sha(video),'duration':preview['duration'],'color':'tv/bt709'}))
