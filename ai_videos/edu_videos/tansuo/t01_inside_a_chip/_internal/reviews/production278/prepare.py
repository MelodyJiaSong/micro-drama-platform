"""Versioned current-input preparation; does not submit generation or sign QC."""
import hashlib, importlib.util, json, math, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[6]
P=ROOT/'edu_videos/tansuo/t01_inside_a_chip'
R=P/'_internal/reviews/production278'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p): return p.relative_to(ROOT).as_posix()
def run(args): subprocess.run(args,check=True)

plan_path=P/'storyboard/plan_v7.json'
plan=read(plan_path)
for c in plan['scenes']:
    for s in c['shots']:
        if s['id']=='v7_10':
            s.setdefault('previous_image',s['image'])
            s['image']='frames/v7_10_cutaway278.png'
            s['image_status']='production278_anatomy_repair_independent_review_pending'
write(plan_path,plan)
timeline=read(P/'production_timeline.review276.json')
timeline['version']='production278_input'
for s in timeline['shots']:
    if s['id']=='v7_10': s['image']='frames/v7_10_cutaway278.png'
write(R/'input_timeline.json',timeline)

spec=importlib.util.spec_from_file_location('a278',P/'_internal/reviews/revision276/annotations.py')
ann=importlib.util.module_from_spec(spec); spec.loader.exec_module(ann)
ann.OUT=P/'renders/production278/input_annotations'
work=P/'renders/production278'; work.mkdir(parents=True,exist_ok=True)
shot=next(s for s in timeline['shots'] if s['id']=='v7_10')
fixed=work/'input_v7_10.mp4'
run(ann.command(shot,P/'storyboard'/shot['image'],fixed,shot['duration']))
previous=P/'renders/review276/storyboard_cut/segments'
listing=work/'input_concat.txt'
listing.write_text('\n'.join("file '"+(fixed if s['id']=='v7_10' else previous/(s['id']+'.mp4')).as_posix()+"'" for s in timeline['shots'])+'\n',encoding='utf-8')
video=P/'renders/exports/production278/input_review.mp4'; video.parent.mkdir(parents=True,exist_ok=True)
run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(listing),'-i',str(P/'audio/reference276/preview.m4a'),'-map','0:v','-map','1:a','-c','copy','-t',str(timeline['duration']),'-movflags','+faststart',str(video)])
run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'])
preview=read(P/'previews/review276_zh/preview.json')
preview.update(version='v10.2-reference-repair278',video=rel(video),video_sha256=sha(video),source_timeline=rel(R/'input_timeline.json'),status='authorized_input_animatic_not_seedance')
for item in preview['items']:
    if item['title'].startswith('v7_10'): item['image']=rel(P/'storyboard/frames/v7_10_cutaway278.png')
write(P/'previews/production278_input/preview.json',preview)

# Chronological excerpts from the fully decoded actual input video. Captions are
# the exact player cues; no author explanation or future-story material is added.
# All dialogue cues and every annotation state are represented. Not a hearing QC.
packet=R/'cold_sequence'; packet.mkdir(exist_ok=True)
fnt=ImageFont.truetype(str(ROOT/'.cache/fonts/misans/MiSans-Regular.ttf'),23)
small=ImageFont.truetype(str(ROOT/'.cache/fonts/misans/MiSans-Regular.ttf'),17)
entries=[]
for scene in timeline['chapters']:
    scene_shots=[s for s in timeline['shots'] if s['scene']==scene['id']]
    times=[]
    for s in scene_shots:
        offset=s['offset']; duration=s['duration']
        times.extend([offset+.04,offset+duration-.05])
        times.extend(offset+(l['start']+l['end'])/2 for l in s['lines'])
        if s.get('annotation_key') in {'v7_09','selected','cache_vs_ram'}:
            times.extend([offset+duration*.25,offset+duration*.8])
    if scene['id']=='c02': times.append(15.)
    cards=[]
    for i,t in enumerate(sorted(set(round(t,3) for t in times))):
        frame=packet/f"{scene['id']}_{i:03}.jpg"
        run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(video),'-frames:v','1','-vf','scale=960:540',str(frame)])
        active=[q for q in timeline['subtitles'] if q['start']<=t<q['end']]
        text=' / '.join(q['speaker']+'：'+q['text'] for q in active) or '（此刻无对白）'
        card=Image.new('RGB',(960,650),(10,16,25));card.paste(Image.open(frame),(0,0));d=ImageDraw.Draw(card)
        d.text((14,547),f'{t:.3f} 秒',font=small,fill='gray')
        lines=[];line=''
        for char in text:
            if d.textlength(line+char,font=fnt)>925: lines.append(line);line=''
            line+=char
        lines.append(line)
        for j,line in enumerate(lines):d.text((14,575+j*30),line,font=fnt,fill='white')
        cards.append((t,card))
    for j in range(0,len(cards),3):
        page=Image.new('RGB',(960,650*len(cards[j:j+3])),(0,0,0))
        for k,(t,card) in enumerate(cards[j:j+3]):page.paste(card,(0,k*650))
        out=packet/f"{scene['id']}_page{j//3+1:02}.jpg";page.save(out,quality=94)
        entries.append({'page':rel(out),'start':cards[j][0],'end':cards[min(j+2,len(cards)-1)][0],'scene_end':j+3>=len(cards),'times':[t for t,_ in cards[j:j+3]]})
write(packet/'coverage.json',{'source':rel(video),'source_sha256':sha(video),'duration':timeline['duration'],'method':'chronological actual decoded output frames plus exact active player caption; every dialogue cue, shot boundary and annotation state; silent visual/comprehension scope only; not continuous playback or auditory review','pages':entries,'cue_count':len(timeline['subtitles'])})

cast=ROOT/'edu_videos/tansuo/_shared/cast'
manifest={'version':'production278','authorization':'好了开始你的seedance出正片吧，剪辑好了发给我看','scope':'Chinese 26 shots; current 49 lines; 16:9 720p Seedance2.5 native audio; no music; original character voice references; code labels composed in post; final candidate for user review, not locked','inputs':{rel(p):sha(p) for p in [P/'script.md',P/'script.en.md',plan_path,R/'input_timeline.json',P/'audio/reference276/preview.m4a']},'tasks':[]}
prompts=R/'prompts';prompts.mkdir(exist_ok=True)
for c in plan['scenes']:
    for s in c['shots']:
        timing=next(x for x in timeline['shots'] if x['id']==s['id'])
        duration=max(4,math.ceil(timing['duration']))
        refs=[P/'storyboard'/s['image'],cast/'lin/turnaround.png',cast/'kai/turnaround.png']
        voices=[cast/'lin/voice_zh.wav',cast/'kai/voice_zh.wav']
        spoken='\n'.join(f"{l['speaker']}：{l['text']}" for l in timing['lines']) or '无对白。'
        prompt=f'''电影写实探索科普片，16:9，{duration}秒，单一连续镜头。参考图1是本镜场景、结构、人物位置与构图；参考图2固定林的脸和服装细节；参考图3固定凯的脸和服装。两位都是虚构成年人。林：亚洲女性、低发髻、灰夹克、琥珀袖条、左腕圆表；凯：棕卷发高瘦男性、蓝帽衫和斜挎包。每人恰好两条手臂和两只手。
声音参考：音频1只对应林，音频2只对应凯。只克隆声线，不复述声样内容。自然普通话，像身处现场的两个人聊天，按下方顺序原生生成嘴型和声音；绝不换人说话，不加旁白、第三人、音乐或新台词。保留句间停顿，语速自然，不逐字拖长。镜头内所有对白完整说完，开头和结尾留自然呼吸。
情境动作：{s['action']}。
镜头意图：{s['camera']}。为保证后期科学标注，场景结构和参考构图稳定，人物小幅自然转头、看向指示对象和手势；不随意重新设计结构，不凭空变形，不生成不存在的新芯片或假电路。单颗芯片内部的功能区域是示意，没有固定先后流水线，缓存不是每次必经的步骤。
金属、电路、硅和透明绝缘材料保持参考的层次与位置。纳米画面是放大示意。所有文字、标签、数字和比例尺留给后期，本镜不生成任何字幕、符号、UI、标志或文字。保留脸部与手部完整结构，不让人物穿透模型。
本镜唯一对白（按此顺序，不读人名）：
{spoken}
'''
        promptfile=prompts/(s['id']+'.txt');promptfile.write_text(prompt,encoding='utf-8')
        manifest['tasks'].append({'shot':s['id'],'scene':c['id'],'duration':duration,'target_duration':timing['duration'],'lines':timing['lines'],'prompt':rel(promptfile),'prompt_sha256':sha(promptfile),'images':[{ 'path':rel(p),'sha256':sha(p)} for p in refs],'voices':[{'path':rel(p),'sha256':sha(p)} for p in voices],'model_version':'seedance2.5','video_resolution':'720p','ratio':'16:9','status':'prepared_not_submitted'})
manifest['requested_seconds']=sum(t['duration'] for t in manifest['tasks'])
write(R/'manifest.json',manifest)
write(R/'authorization.json',{'user_quote':manifest['authorization'],'interpretation':'当前用户已对最新精简版说好了并明确要求Seedance正片及剪辑交付，记录为reference276当前整集音频认可与本次26镜中文生成授权；不代表未来动态素材、真实口型或最终锁片验收','approved_audio':rel(P/'audio/reference276/preview.m4a'),'approved_audio_sha256':sha(P/'audio/reference276/preview.m4a'),'requested_parameters':manifest['scope'],'input_video':rel(video),'input_video_sha256':sha(video),'method_boundary':'No UI following user Escape. Independent visual review must disclose chronological decoded-output method and cannot claim hearing or continuous playback.'})
print(json.dumps({'video':rel(video),'pages':len(entries),'shots':len(manifest['tasks']),'requested_seconds':manifest['requested_seconds']},ensure_ascii=False))
