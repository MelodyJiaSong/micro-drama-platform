from pathlib import Path
import hashlib,json,subprocess
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[6];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278';packet=R/'cold_sequence'
read=lambda p:json.loads(p.read_text(encoding='utf8'))
report=read(R/'visual_state_coverage.json');coverage=read(packet/'coverage.json');tl=read(R/'input_timeline.json');video=ROOT/coverage['source']
missing=[s for s in report['states'] if not s['sampled_frames']];assert len(missing)==1
t=missing[0]['first_frame']/24
frame=packet/'supplement_205.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(video),'-frames:v','1','-vf','scale=960:540',str(frame)],check=True)
im=Image.new('RGB',(960,800),(10,16,25));im.paste(Image.open(frame),(0,0));d=ImageDraw.Draw(im);font=ImageFont.truetype(str(ROOT/'.cache/fonts/misans/MiSans-Regular.ttf'),24)
active=[q for q in tl['subtitles']if q['start']<=t<q['end']];text=' / '.join(q['speaker']+'：'+q['text'] for q in active)or'（此刻无对白）'
d.text((14,550),f'{t:.3f} 秒',font=font,fill='gray');lines=[];line=''
for char in text:
    if d.textlength(line+char,font=font)>920:lines.append(line);line=''
    line+=char
lines.append(line)
for j,line in enumerate(lines):d.text((14,591+j*34),line,font=font,fill='white')
page=packet/'supplement_state.jpg';im.save(page,quality=95)
report['supplement']={'page':page.relative_to(ROOT).as_posix(),'page_sha256':hashlib.sha256(page.read_bytes()).hexdigest(),'time':t,'frame':missing[0]['first_frame'],'covered_state_frames':missing[0]['frames'],'review_status':'pending_independent_view'}
report['all_states_available_in_ordered_pages_plus_supplement']=True
(R/'visual_state_coverage.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(f'49 visual states: 48 in ordered pages; remaining five-frame state at {t:.3f}s provided for independent supplemental inspection')
