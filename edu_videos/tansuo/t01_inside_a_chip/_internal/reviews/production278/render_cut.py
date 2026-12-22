"""Render only selected actual native takes; preserve native audio, add code labels."""
import hashlib,importlib.util,json,math,subprocess,sys,unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[6];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.relative_to(ROOT).as_posix()
def run(args):subprocess.run(args,check=True)
spec=importlib.util.spec_from_file_location('ann278',R/'band_annotations.py');ann=importlib.util.module_from_spec(spec);spec.loader.exec_module(ann)
ann.OUT=P/'renders/production278/band_annotations_v2'
manifest=read(R/'manifest.json');timeline=read(R/'input_timeline.json');selection=read(R/'take_selection.json')
SEGMENTS_ONLY='--segments-only' in sys.argv
assert SEGMENTS_ONLY or(selection['status']=='candidate_takes_selected' and len(selection['takes'])==26)
by_id={s['id']:s for s in timeline['shots']};events=[];offset=0
work=P/'renders/production278/edit_v2';work.mkdir(parents=True,exist_ok=True)
for task in manifest['tasks']:
    if SEGMENTS_ONLY and task['shot']not in selection['takes']:continue
    sid=task['shot'];picked=selection['takes'][sid];source=ROOT/picked.get('source',str((P/'renders/production278/native'/sid/'video.mp4').relative_to(ROOT)));folder=source.parent;analysis=read(folder/'analysis/analysis.json')
    assert picked['video_sha256']==analysis['video_sha256']==sha(source) and picked['status']=='use_candidate',sid
    video_stream=next(s for s in analysis['probe']['streams'] if s['codec_type']=='video')
    full_duration=math.ceil(float(video_stream.get('duration',analysis['duration']))*24-1e-3)/24
    trim_in=round(picked.get('in',0)*24)/24;trim_out=round(picked.get('out',full_duration)*24)/24
    duration=trim_out-trim_in;assert duration>0 and trim_out<=full_duration+.05
    actual_lines=[dict(l,start=l['start']-trim_in,end=l['end']-trim_in)for l in analysis['lines']];assert all(l['start'] is not None and l['end'] is not None for l in actual_lines),sid
    assert min((l['start']for l in actual_lines),default=0)>=0 and max((l['end'] for l in actual_lines),default=0)<=duration+.05,sid
    shot=dict(by_id[sid]);shot['lines']=actual_lines
    if picked.get('annotation_key'):shot['annotation_key']=picked['annotation_key']
    event={'id':sid,'scene':task['scene'],'title':shot['title'],'offset':offset,'duration':duration,'source':rel(source),'source_sha256':sha(source),'in':trim_in,'out':trim_out,'reason':picked.get('reason','当前原生对白及表演全段入剪，按实际输出长度，不强切旧参考秒数。'),'lines':actual_lines,'annotation_key':shot.get('annotation_key',sid),'annotation_switch_ratio':shot.get('annotation_switch_ratio',.6),'rendered':rel(work/(sid+'.mp4'))}
    event['internal_visual_cuts']=picked.get('internal_visual_cuts',[])
    if'annotation_boundary'in picked:event['annotation_boundary']=picked['annotation_boundary']
    if event['annotation_key']=='cache_vs_ram':
        normalize=lambda s:''.join(c for c in s if unicodedata.category(c)[0]in{'L','N'})
        for path in(folder/'analysis').glob('transcript*.json'):
            tr=read(path)
            if tr.get('source_sha256')!=analysis['source_audio_sha256']:continue
            chars=[(c,w['start'])for w in tr['actual_transcription']['words']for c in normalize(w.get('text',''))]
            index=''.join(c for c,t in chars).find('算画面的部分')
            if index>=0:
                event['annotation_boundary']=chars[index][1]-trim_in
                event['annotation_boundary_evidence']={'transcript':rel(path),'sha256':sha(path),'actual_phrase':'算画面的部分'}
                break
    events.append(event)
    offset+=duration

def render(event):
    target=ROOT/event['rendered'];duration=event['duration'];layers=ann.overlays(event);boundaries=[duration*i/len(layers) for i in range(len(layers)+1)]
    signature_event={k:event[k]for k in ['id','scene','source_sha256','in','out','duration','lines','annotation_key','annotation_switch_ratio']}
    if'annotation_boundary'in event:signature_event['annotation_boundary']=event['annotation_boundary']
    signature=hashlib.sha256(json.dumps({'event':signature_event,'annotation_source':sha(R/'band_annotations.py'),'renderer_version':2},sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    cache=target.with_suffix('.source.json')
    if target.exists()and cache.exists()and read(cache).get('signature')==signature:return target
    if len(layers)>1 and event['lines']:
        first=event['lines'][0];ratio=.55 if event['annotation_key']=='v7_09' else event.get('annotation_switch_ratio',.6)
        boundaries=[0,first['start']+(first['end']-first['start'])*ratio,duration]
    if len(layers)>1 and'annotation_boundary'in event:boundaries=[0,event['annotation_boundary'],duration]
    argv=['ffmpeg','-v','error','-y','-ss',str(event['in']),'-i',str(ROOT/event['source'])]
    for layer in layers:argv+=['-loop','1','-i',str(layer)]
    filters=['[0:v]scale=1184:666,setsar=1,pad=1280:720:48:0:color=0x0B131F,tpad=stop_mode=clone:stop_duration=0.2,fps=24,format=yuv420p[b0]']
    for i in range(len(layers)):
        enable=f"gte(t,{boundaries[i]:.4f})*lt(t,{boundaries[i+1]:.4f})"
        filters.append(f"[b{i}][{i+1}:v]overlay=0:0:enable='{enable}'[b{i+1}]")
    argv+=['-filter_complex',';'.join(filters),'-map',f'[b{len(layers)}]','-map','0:a:0','-t',str(duration),'-c:v','libx264','-preset','fast','-crf','19','-threads','2','-c:a','aac','-ar','48000','-ac','2','-b:a','192k','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','24000','-movflags','+faststart',str(target)]
    run(argv)
    check=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(target)]))
    vs=next(s for s in check['streams']if s['codec_type']=='video');assert int(vs['nb_frames'])==round(duration*24),(event['id'],vs['nb_frames'],duration)
    write(cache,{'signature':signature,'source_sha256':event['source_sha256'],'rendered_sha256':sha(target),'duration':duration,'frames':int(vs['nb_frames'])})
    return target
with ThreadPoolExecutor(max_workers=3) as pool:segments=list(pool.map(render,events))
if SEGMENTS_ONLY:
    write(R/'render_segments_progress.json',{'status':'selected_segments_only_not_episode','count':len(events),'segments':[{'id':e['id'],'duration':e['duration'],'rendered':e['rendered'],'source_sha256':e['source_sha256']}for e in events]})
    print(f'{len(events)} selected native segments rendered and frame-count checked; no episode preview exported')
    raise SystemExit(0)
endcard=work/'endcard.png';im=Image.new('RGB',(1280,720),(11,19,31));d=ImageDraw.Draw(im)
font=lambda n:ImageFont.truetype(str(ROOT/'.cache/fonts/misans/MiSans-Regular.ttf'),n)
for y,text,size,color in [(160,'探索 · 芯片',53,'white'),(270,'一颗芯片里，小开关和连线怎样配合',33,'#ffd078'),(370,'人物与放大画面含 AI 生成，结构为示意',28,'white'),(420,'分工位置不代表实际版图或固定存取路线',28,'white'),(500,'资料来源见预览页 · 中文剪辑候选，尚未锁片',24,'#aebbcf')]:d.text((90,y),text,font=font(size),fill=color)
im.save(endcard);endvideo=work/'endcard.mp4'
run(['ffmpeg','-v','error','-y','-loop','1','-i',str(endcard),'-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t','8','-vf','fps=24,format=yuv420p,setsar=1','-c:v','libx264','-preset','fast','-crf','19','-c:a','aac','-b:a','160k','-video_track_timescale','24000',str(endvideo)])
segments.append(endvideo);listing=work/'concat.txt';listing.write_text('\n'.join("file '"+p.as_posix()+"'" for p in segments)+'\n',encoding='utf8')
output=P/'renders/exports/production278/t01_inside_a_chip.zh.native278_v2.mp4';output.parent.mkdir(parents=True,exist_ok=True)
run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(listing),'-c:v','copy','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',str(output)])
run(['ffmpeg','-v','error','-i',str(output),'-f','null','-'])
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(output)]));actual=float(probe['format']['duration'])
assert abs(actual-offset-8)<.15,(actual,offset+8)
events.append({'id':'endcard','scene':'c08','title':'来源与示意说明','offset':offset,'duration':8,'rendered':rel(endvideo),'lines':[]})
write(R/'edit_decisions.json',{'version':'native278_v2','status':'rough_cut_for_independent_review_not_locked','video':rel(output),'video_sha256':sha(output),'duration':actual,'events':events,'native_audio_only':True,'preview_TTS_seconds':0,'music_added':False,'label_source':rel(R/'band_annotations.py'),'label_source_sha256':sha(R/'band_annotations.py'),'label_adaptation':'固定框与箭头全部删除；完整源图像等比缩至1184×666，说明条仅在画面外底部54像素区域，保留原科学说明与示意边界','probe':probe})
chapters=[]
for c in timeline['chapters']:
    first=next(e for e in events if e['scene']==c['id']);chapters.append({'id':'s'+str(int(c['id'][1:])),'title':c['title'],'t':first['offset']})
preview={'title':'探索 · 芯片：手机芯片里到底有什么','tagline':'Seedance原生音画 · 8场26镜 · 中文剪辑候选','lang':'zh','version':'native278_v2','status':'native_rough_cut_pending_independent_review_not_locked','video':rel(output),'video_sha256':sha(output),'duration':actual,'chapters':chapters,'items':[{'t':e['offset'],'end':e['offset']+e['duration'],'title':e['id']+' · '+e['title'],'chapter':'s'+str(int(e['scene'][1:])),'subtitle':' / '.join(l['speaker']+'：'+l['text'] for l in e['lines']),'badge':'原生音画' if e['id']!='endcard' else '片尾','flag':'pending'} for e in events],'cues':[{'t':e['offset']+l['start'],'end':e['offset']+l['end'],'who':l['speaker'],'text':l['text']} for e in events for l in e['lines']],'links':[{'label':'剪辑与素材记录','path':rel(R/'edit_decisions.json')},{'label':'事实与资产复核','path':rel(R/'facts_assets.json')},{'label':'当前讲稿与出处','path':rel(P/'script.md')}],'notes':[{'title':'候选状态','items':['全片使用当前台词的Seedance原生音画，没有拼入分镜预览TTS。','科学标签由代码叠加；纳米结构与功能分工为示意。','独立审片及实际听感的覆盖范围以本次审查记录为准；未锁片。']}],'languages':[]}
write(P/'previews/native278_zh/preview.json',preview)
print(json.dumps({'video':rel(output),'duration':actual,'sha256':sha(output)},ensure_ascii=False))
