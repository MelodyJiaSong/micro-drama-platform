"""Evidence comes from the actual joined cut, never from storyboard source images."""
import hashlib,json,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[6];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278'
read=lambda p:json.loads(p.read_text(encoding='utf8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
edit=read(R/'edit_decisions.json');video=ROOT/edit['video'];assert hashlib.sha256(video.read_bytes()).hexdigest()==edit['video_sha256'];events=edit['events'];duration=edit['duration']
out=R/('final_review_packets_v2'if edit['version']=='native278_v2'else'final_review_packets');out.mkdir(exist_ok=True);font=ImageFont.truetype(str(ROOT/'.cache/fonts/misans/MiSans-Regular.ttf'),23);small=ImageFont.truetype(str(ROOT/'.cache/fonts/misans/MiSans-Regular.ttf'),18)
def cue(t):
    for e in events:
        for line in e['lines']:
            if e['offset']+line['start']<=t<e['offset']+line['end']:return line['speaker']+'：'+line['text']
    return '（此刻无对白）'
story=[];post=[];junction=[]
for e in events:
    start=e['offset'];end=start+e['duration'];base=[start+.06,(start+end)/2,end-.06]
    if e['id']=='endcard':base=[start+.15,end-.15]
    story.extend(base);post.extend(base)
    story.extend(start+(l['start']+l['end'])/2 for l in e['lines'])
    if e.get('annotation_key')in{'v7_09','cache_vs_ram'}:
        first=e['lines'][0];b=e.get('annotation_boundary',first['start']+(first['end']-first['start'])*(.55 if e['annotation_key']=='v7_09'else e.get('annotation_switch_ratio',.6)))
        for t in [start+b-.12,start+b+.12]:story.append(t);post.append(t)
for a,b in zip(events,events[1:]):
    t=b['offset'];values=[t-.6,t-.06,t+.06,t+.6]
    if a['scene']!=b['scene']:values.extend([t-3,t-1.5,t+1.5,t+3])
    junction.extend(values);story.extend([t-.06,t+.06])
for e in events:
    for cut in e.get('internal_visual_cuts',[]):
        t=e['offset']+cut;values=[t-.6,t-.06,t+.06,t+.6];junction.extend(values);story.extend([t-.06,t+.06])
story.extend([0.03,3,6,9,12,15])
sets={name:sorted({round(max(.02,min(duration-.03,t)),3)for t in values})for name,values in [('story',story),('post',post),('junction',junction)]}
all_times=sorted(set(t for values in sets.values()for t in values));raw=out/'raw';raw.mkdir(exist_ok=True)
def extract(t):
    path=raw/f'{t:.3f}.jpg'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(video),'-frames:v','1','-vf','scale=960:540',str(path)],check=True)
    return t,path
with ThreadPoolExecutor(max_workers=4)as pool:paths=dict(pool.map(extract,all_times))
def card(t):
    im=Image.new('RGB',(960,780),(10,16,25));im.paste(Image.open(paths[t]),(0,0));d=ImageDraw.Draw(im);d.text((14,550),f'{t:.3f} 秒',font=small,fill='gray');text=cue(t);lines=[];line=''
    for ch in text:
        if d.textlength(line+ch,font=font)>925:lines.append(line);line=''
        line+=ch
    lines.append(line)
    for j,line in enumerate(lines):d.text((14,584+j*32),line,font=font,fill='white')
    assert 584+len(lines)*32<780
    return im
for name,times in sets.items():
    folder=out/name;folder.mkdir(exist_ok=True);pages=[];groups=[]
    if name=='story':
        for scene in dict.fromkeys(e['scene']for e in events):
            members=[e for e in events if e['scene']==scene];lo=members[0]['offset'];hi=members[-1]['offset']+members[-1]['duration'];selected=[t for t in times if lo<=t<hi]
            # No page straddles the first-15-seconds observation boundary.
            partitions=[[t for t in selected if t<=15],[t for t in selected if t>15]]if lo<=15<hi else[selected]
            for partition in partitions:
                for i in range(0,len(partition),2):groups.append((partition[i:i+2],scene,i+2>=len(partition)and partition[-1]==selected[-1]))
    else:groups=[(times[i:i+2],None,False)for i in range(0,len(times),2)]
    for i,(values,scene,scene_end)in enumerate(groups):
        im=Image.new('RGB',(960,780*len(values)),(10,16,25))
        for j,t in enumerate(values):im.paste(card(t),(0,j*780))
        path=folder/f'{i+1:03}.jpg';im.save(path,quality=94);pages.append({'page':path.relative_to(ROOT).as_posix(),'times':values,'scene':scene,'scene_end':scene_end,'first15_checkpoint':max(values)<=15 and not any(t>max(values)and t<=15 for t in times),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    write(out/(name+'.json'),{'source_video':edit['video'],'source_video_sha256':edit['video_sha256'],'duration':duration,'mode':name,'method':'Actual final cut decoded frames at all listed times plus same-time current dialogue captions. Not continuous playback or auditory review. Raw take reviews separately cover every take at2fps.','pages':pages,'frame_count':len(times)})
print(json.dumps({name:{'frames':len(times),'pages':len(read(out/(name+'.json'))['pages'])}for name,times in sets.items()}))
