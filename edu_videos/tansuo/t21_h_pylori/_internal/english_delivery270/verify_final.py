import hashlib
import json
import re
import subprocess
import sys
from array import array
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

TOPIC=Path(__file__).resolve().parents[2]
WORK=TOPIC/'_internal/english_delivery270'
sys.path.insert(0,str(TOPIC/'storyboard'))
from build_native_finish import caption_events
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
candidate=read(WORK/'candidate.json')
assert candidate['attempt']=='v3'
timeline=read(TOPIC/candidate['timeline'])
video=TOPIC/candidate['video']
assert hashlib.sha256(video.read_bytes()).hexdigest()==candidate['sha256']
folder=WORK/'verification_v3';folder.mkdir(exist_ok=True)
rows=[]
for index,cue in enumerate(timeline['subtitles']):
    events=list(caption_events(cue,'en'))
    part,start,end=max(events,key=lambda x:len(x[0]))
    assert all(a<b for _,a,b in events)
    point=(start+end)/2
    output=folder/f"{index+1:02d}_{cue['shot']}.jpg"
    subprocess.run(['ffmpeg','-y','-v','error','-ss',str(point),'-i',str(video),'-frames:v','1',str(output)],check=True)
    rows.append({'cue':index+1,'shot':cue['shot'],'part':part,'t':point,'file':output.relative_to(TOPIC).as_posix(),'sha256':hashlib.sha256(output.read_bytes()).hexdigest()})
contacts=[]
for page in range(0,len(rows),9):
    sheet=Image.new('RGB',(1280,792),'#151515');draw=ImageDraw.Draw(sheet)
    for i,row in enumerate(rows[page:page+9]):
        image=Image.open(TOPIC/row['file']);image.thumbnail((426,240));x,y=(i%3)*426,(i//3)*264
        sheet.paste(image,(x,y+24));draw.text((x+4,y+4),f"cue{row['cue']} {row['shot']} {row['t']:.3f}s",fill='white')
    path=folder/f'contact_{page//9+1}.jpg';sheet.save(path,quality=95);contacts.append(path.relative_to(TOPIC).as_posix())
packets=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','json',str(video)],capture_output=True,text=True,check=True).stdout)
times=sorted(float(r['pts_time']) for r in packets['packets']);gap=max(b-a for a,b in zip(times,times[1:]));assert gap<.067
tail=subprocess.run(['ffmpeg','-v','error','-ss',str(timeline['notice_start']),'-i',str(video),'-vn','-ac','1','-ar','48000','-f','s16le','-'],capture_output=True,check=True).stdout
assert tail and not any(array('h',tail))
analysis=subprocess.run(['ffmpeg','-hide_banner','-i',str(video),'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
loudness=json.loads(re.findall(r'\{\s*"input_i".*?\}',analysis.stderr,re.S)[-1])
assert -18<=float(loudness['input_i'])<=-14 and float(loudness['input_tp'])<=-1
font=ImageFont.truetype(str(TOPIC.parents[2]/'.cache/fonts/misans/MiSans-Regular.ttf'),60)
width=max(font.getlength(text) for cue in timeline['subtitles'] for text,_,_ in caption_events(cue,'en'));assert width<=1120
result={'video':candidate['video'],'video_sha256':candidate['sha256'],'cue_count':len(rows),'samples':rows,'contacts':contacts,'frame_count':len(times),'maximum_frame_gap':gap,'notice_8s_pcm_zero':True,'loudness':loudness,'subtitle_size':60,'max_subtitle_width':width,'audio_generation':'none; native source performances reassembled','actual_listening':'not_reviewed','continuous_visual':'not_reviewed'}
(folder/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ['samples','contacts']},ensure_ascii=False))
