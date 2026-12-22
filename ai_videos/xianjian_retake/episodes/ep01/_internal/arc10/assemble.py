"""前十集审看候选。只剪已有声画，不提交生成，不改原分镜或已确认版。"""
import hashlib
import json
from pathlib import Path
import subprocess
from copy import deepcopy
from functools import cache

work = Path(__file__).resolve().parent
root = work.parents[5]
previews = (work.parents[1] / 'previews').relative_to(root)
names = ['', '三更之约', '我也会去', '神似', '她也只有我', '断锤', '我有名字', '既不回头', '我忘了什么', '一杯酒的约定', '哪一个岛']
focus = [
    '',
    '婶婶担心他一去不回。等醉道士约他三更学剑，他还记不记得家里有人等他？',
    '小虎替父求药，逍遥说换了自己也会去。留意这一句说得有多轻松。',
    '刚听说李三思夫妇留下一个孩子，逍遥就得赶回去看养大自己的人。香兰报急移到本集末尾。',
    '从洪大夫揭开病情，到逍遥吞药、张四答应开船。逍遥说她只有自己，肯帮忙的却有一街人。',
    '从靠岸到断锤。留意短刀、锤头的裂纹和最后露出的石路。',
    '求来的丹药已经到手，两人却又多说了一会儿。约好看庙会，才有下一集舍不得走的理由。',
    '从姥姥拦路到宫门送别。记住夜谈里那句“不忘”。',
    '婶婶醒来，他偏偏忘了最想说的事。头领试探一句“灵药”，观众才知道谁早有准备。',
    '他忘了灵儿，却还记得一壶酒换来的约定。山路缩去重复遭遇，保留蜂巢、采药和完整传剑段落。',
    '小虎说漏了密道，随后这条路真的救了人。听见“哪一个岛”时，留意灵儿怎样回答。下集从密道撤离接起。',
]
cuts = {
    1: [('ep01_threshold_cut', 0, None)],
    2: [('ep02_market_cut', 0, None)],
    3: [('ep03_story_v5', 0, None), ('ep04_story_v5', 0, 15.25)],
    4: [('ep04_story_v5', 15.25, None), ('ep05_story_v5', 0, 54.375)],
    5: [('ep05_story_v5', 54.375, None)],
    6: [('ep06_story_v5', 0, None)],
    7: [('ep07_story_v5', 0, None)],
    8: [('game_arc_06', 272.88, 282.4), ('game_arc_06', 293.8, 299.2),
        ('game_arc_06', 306.6, None), ('game_arc_07', 0, 185.76)],
    9: [('game_arc_07', 185.76, 209.5), ('game_arc_07', 250.26, 275.96),
        ('game_arc_08', 48.3, 55.4), ('game_arc_08', 130.5, 142.48),
        ('game_arc_08', 169.84, None)],
    10: [('game_arc_09', 0, 32.4), ('game_arc_09', 52.08, 78.7), ('game_arc_09', 132.38, None)],
}
mixes = dict(ep03_story_v5='ep03_passage_s17_s21', ep04_story_v5='ep04_passage_s22_s27', ep05_story_v5='ep05_passage_s28_s37')
def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

@cache
def sha(path):
    with open(path,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def folder(n):
    return previews / f'ep{n:02}_arc_v1'

def url(n):
    return '/episode-preview?path='+folder(n).as_posix()

def recut(target, spans, fps):
    sr=44100 if fps==50 else 48000
    command=['ffmpeg','-nostdin','-loglevel','error','-y']
    filters=[]
    streams=[]
    idx=0
    for pos,span in enumerate(spans):
        start=span['in']
        length=span['out']-start
        frames=round(length*fps)
        samples=round(length*sr)
        vi=idx
        for media in dict.fromkeys([span['video'],span['audio']]):
            command+=['-ss',f'{start:.9f}','-t',f'{length:.9f}','-i',media]
            idx+=1
        filters.append(f'[{vi}:v:0]trim=end_frame={frames},setpts=N/({fps}*TB)[v{pos}]')
        fade=min(.035,length/4)
        filters.append(f'[{idx-1}:a:0]aresample={sr},apad=whole_len={samples},atrim=end_sample={samples},asetpts=N/SR/TB,afade=t=in:d={fade},afade=t=out:st={length-fade}:d={fade}[a{pos}]')
        streams.append(f'[v{pos}][a{pos}]')
    filters.append(''.join(streams)+f'concat=n={len(spans)}:v=1:a=1[v][a]')
    tmp=target.with_suffix('.part.mp4')
    subprocess.run(command+['-filter_complex',';'.join(filters),'-map','[v]','-map','[a]','-c:v','libx264','-threads','6','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-g',str(fps*2),'-r',str(fps),'-c:a','aac','-b:a','192k','-movflags','+faststart',str(tmp)],check=True)
    tmp.replace(target)

def build(n):
    dest=folder(n)
    dest.mkdir(exist_ok=True)
    fps=24 if n<=7 else 50
    mode='动态试剪' if n<=2 else '有声分镜试剪' if n<=7 else '实机剧情剪辑'
    chapters={}
    items=[]
    spans=[]
    frames=0
    for key,start,stop in cuts[n]:
        f=previews/key/'preview.json'
        src=read(f)
        video=src['video']
        assert sha(video)==src['sha256'],key
        audio=video
        end=src['duration'] if stop is None else stop
        assert 0<=start<end<=src['duration']+.00001
        for t in (start,end):
            assert abs(t*fps-round(t*fps))<.0001
        span={'source':key,'source_json_sha256':sha(f),'in':start,'out':end,'at':frames/fps,'video':video,'video_sha256':sha(video)}
        if key in mixes:
            af=previews/mixes[key]/'audio_preview.json'
            ref=read(af)
            assert abs(ref['duration']-src['duration'])<.001
            assert all(any(j['chapter']==i['chapter'] and abs(j['t']-i['t'])<.001 for j in src['items']) for i in ref['items'])
            audio=ref['audio']
            span.update(mix=mixes[key],mix_json_sha256=sha(af))
        span.update(audio=audio,audio_sha256=sha(audio))
        spans.append(span)
        for old in src['items']:
            if old['end']<=start+.00001 or old['t']>=end-.00001:
                continue
            i=deepcopy(old)
            ch=i['chapter']
            at=frames/fps+max(0,i['t']-start)
            i.update(t=at,end=frames/fps+min(end,i['end'])-start)
            if ch not in chapters:
                c=next(c for c in src['chapters'] if c['id']==ch)
                chapters[ch]=dict(id=ch,title=c['title'],t=at)
            if n>=8:
                g=chapters[ch]['title'].split(' · ')[0]
                if old['t']<start-.00001:
                    label={293.8:'踏上石路',306.6:'林间遭遇',250.26:'山路蜂群',48.3:'摘龙涎草',130.5:'摘止血草',132.38:'井边问安'}[start]
                    i.update(title=label,detail=label,note='实录节选',source='/game-capture?drama=ai_videos/xianjian_retake&scene='+g)
                    i.pop('image',None)
                if not i['title'].startswith(g):
                    i['title']=g+' · '+i['title']
                i.pop('badge',None)
            items.append(i)
        frames+=round((end-start)*fps)
    assert abs(items[-1]['end']-frames/fps)<.00001
    for i,j in zip(items,items[1:]):
        assert abs(i['end']-j['t'])<.0001,(i,j)
        i['end']=j['t']
    log=work/f'ep{n:02}.json'
    target=dest/(dest.name+'.mp4')
    if n in [1,2,6,7]:
        target=Path(spans[0]['video'])
    elif not (target.exists() and log.exists() and read(log)['spans']==spans and read(log)['sha256']==sha(target)):
        sha.cache_clear()
        recut(target,spans,fps)
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,duration,nb_frames','-of','json',str(target)]))['streams']
    assert int(info[0]['nb_frames'])==frames and abs(float(info[1]['duration'])-frames/fps)<.04,info
    notes=[focus[n],'本版待导演审看，未独立审片、未锁片。']
    if n==3:notes.append('S19 第 2–4 镜和 S20 第 5 镜暂用字幕与配乐，缺四句人声。')
    if n in [6,7]:notes.append('沿用 v5 试排造型与临时声轨。')
    if n>=8:notes.append('实录原声和游戏对白框。G 为实机编号，进度条定位剧情与动作，尚无剧版分镜。')
    if n==9:notes.append('此处仅看原作传剑情节。剧版 S58 的 30 秒长镜头待导演指导。')
    links=[{'label':('上一集' if k<n else '下一集')+f' · EP{k:02} '+names[k],'href':url(k)} for k in [n-1,n+1] if 1<=k<=10]
    if n<=2:links+=[x for x in src.get('links',[]) if x['href'].startswith('/episode-preview?')]
    out=dict(title=f'第 {n} 集 · '+names[n],tagline=f'仙剑奇侠传 · EP{n:02} · {mode} v1 · 待审',lang='zh',video=target.as_posix(),duration=frames/fps,items=items,chapters=list(chapters.values()),version=dest.name,sha256=sha(target),notes=[dict(title='分集审看',items=notes)]+(src['notes'] if n<=2 else []),links=links)
    out.update(part=f'ep{n:02}',navigation=out.pop('links'))
    save(dest/'preview.json',out)
    save(log,dict(spans=spans,sha256=out['sha256'],fps=fps,frames=frames,preview_sha256=sha(dest/'preview.json')))
    print(n,frames/fps,len(items),list(chapters),flush=True)
if __name__=='__main__':
    import os
    os.chdir(root)
    for n in cuts:build(n)
