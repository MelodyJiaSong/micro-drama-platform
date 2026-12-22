"""Prove state coverage of this static encoded animatic; not a playback claim."""
import hashlib,json,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[6];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278';packet=R/'cold_sequence'
read=lambda p:json.loads(p.read_text(encoding='utf8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
tl=read(R/'input_timeline.json');coverage=read(packet/'coverage.json');video=ROOT/coverage['source'];sampled={round(t*24) for page in coverage['pages'] for t in page['times']}
proc=subprocess.Popen(['ffmpeg','-v','error','-i',str(video),'-vf','scale=160:90:flags=area,format=gray','-f','rawvideo','-'],stdout=subprocess.PIPE)
states=[];frame=0;max_error=0;nearest_by_frame={}
while True:
    raw=proc.stdout.read(14400)
    if not raw:break
    assert len(raw)==14400
    data=np.frombuffer(raw,dtype=np.uint8).astype(np.int16)
    errors=[float(np.abs(data-s['reference']).mean()) for s in states]
    if not errors or min(errors)>.15:
        state={'reference':data.copy(),'first_frame':frame,'last_frame':frame,'frames':0,'sampled_frames':[]};states.append(state);index=len(states)-1;error=0
    else:index=int(np.argmin(errors));state=states[index];error=errors[index]
    max_error=max(max_error,error);state['last_frame']=frame;state['frames']+=1
    if frame in sampled:state['sampled_frames'].append(frame)
    frame+=1
assert proc.wait()==0
report={'source':coverage['source'],'source_sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'method':'Every decoded video frame at 24fps compared against visual states at 160x90 area grayscale, mean absolute difference threshold 0.15/255. This checks hidden visual-state coverage of an otherwise static animatic, not real-time playback, audio or motion QC.','decoded_frames':frame,'unique_states':len(states),'max_within_state_mean_error':max_error,'states':[{k:v for k,v in s.items() if k!='reference'} for s in states]}
report['all_states_represented_in_ordered_viewer_pages']=all(s['sampled_frames'] for s in states)
write(R/'visual_state_coverage.json',report)

page=next(p for p in coverage['pages'] if p['page'].endswith('c05_page04.jpg'))
font=ImageFont.truetype(str(ROOT/'.cache/fonts/misans/MiSans-Regular.ttf'),24);small=ImageFont.truetype(str(ROOT/'.cache/fonts/misans/MiSans-Regular.ttf'),18)
out=Image.new('RGB',(960,800*len(page['times'])),(10,16,25));d=ImageDraw.Draw(out)
for i,t in enumerate(page['times']):
    snap=packet/f'fixed_{t:.3f}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(video),'-frames:v','1','-vf','scale=960:540',str(snap)],check=True)
    out.paste(Image.open(snap),(0,i*800));d.text((14,i*800+550),f'{t:.3f} 秒',font=small,fill='gray')
    active=[q for q in tl['subtitles'] if q['start']<=t<q['end']];text=' / '.join(q['speaker']+'：'+q['text'] for q in active)or'（此刻无对白）'
    lines=[];line=''
    for char in text:
        if d.textlength(line+char,font=font)>925:lines.append(line);line=''
        line+=char
    lines.append(line)
    for j,line in enumerate(lines):d.text((14,i*800+582+j*33),line,font=font,fill='white')
    assert 582+len(lines)*33<800
out.save(packet/'c05_page04_fixed.jpg',quality=94)
print(json.dumps({k:report[k]for k in ['decoded_frames','unique_states','all_states_represented_in_ordered_viewer_pages']},ensure_ascii=False))
