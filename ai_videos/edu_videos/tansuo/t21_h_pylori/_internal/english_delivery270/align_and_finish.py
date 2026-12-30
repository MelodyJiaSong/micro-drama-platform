from __future__ import annotations
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path

ROOT=Path(__file__).resolve().parents[6]
TOPIC=ROOT/'ai_videos/edu_videos/tansuo/t21_h_pylori'
WORK=TOPIC/'_internal/english_delivery270'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(TOPIC/'storyboard'))
import build_native_finish as finish
from tools.edu_native_video import NativeVideoProduction
from tools.edu_native_assemble import NativeAssembly
from tools.edu_native_review import NativeMediaReview
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
write=NativeVideoProduction.save
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
norm=lambda s:re.sub(r'[^\w]','',s).casefold()
def audio_sha(p):return subprocess.run(['ffmpeg','-v','error','-i',str(p),'-vn','-f','hash','-hash','sha256','-'],capture_output=True,text=True,check=True).stdout.strip()

def main():
    production=NativeVideoProduction(TOPIC)
    timeline=copy.deepcopy(read(WORK/'production_timeline.en.v2.json'))
    old_review_path=timeline['native_media_review']['package']
    old_package=read(NativeMediaReview(TOPIC).path(old_review_path)/'package.json')
    assert old_package['checks']['remote_asr']=='completed'
    transcript=read(TOPIC/old_package['transcript']['path'])['actual_transcription']
    actual_words=[w for w in transcript['words'] if w.get('type')=='word' and norm(w['text'])]
    expected_words=[norm(w) for cue in timeline['subtitles'] for w in re.findall(r"[\w’']+",cue['text']) if norm(w)]
    decoded_words=[norm(w['text']) for w in actual_words]
    matcher=SequenceMatcher(None,expected_words,decoded_words,autojunk=False)
    assert matcher.ratio()>.94,'台词差异较大，不可自动对齐'
    mapped=[];differences=[]
    def map_letters(letters,start,end):
        for i,char in enumerate(letters):mapped.append({'actual':char,'start':start+(end-start)*i/len(letters),'end':start+(end-start)*(i+1)/len(letters)})
    for tag,a,b,c,d in matcher.get_opcodes():
        if tag=='equal':
            for expected_word,actual_word in zip(expected_words[a:b],actual_words[c:d],strict=True):
                map_letters(expected_word,actual_word['start'],actual_word['end'])
        elif tag=='replace':
            assert b-a<=5,'连续替换跨度较大，需先检查原音'
            map_letters(''.join(expected_words[a:b]),actual_words[c]['start'],actual_words[d-1]['end'])
            differences.append({'kind':tag,'expected':expected_words[a:b],'actual_asr':decoded_words[c:d]})
        elif tag=='insert':differences.append({'kind':tag,'expected':[],'actual_asr':decoded_words[c:d]})
        else:raise RuntimeError(f'预期词在转写中缺失，不能伪造时间：{expected_words[a:b]}')
    position=0;alignment=[]
    for cue in timeline['subtitles']:
        count=len(norm(cue['text']));selected=mapped[position:position+count];position+=count
        shot=next(s for s in timeline['shots'] if s['id']==cue['shot'])
        lower,upper=shot['offset'],shot['offset']+shot['duration']
        for char in selected:
            char['start']=round(max(lower,min(upper,char['start'])),3)
            char['end']=round(max(char['start'],min(upper,char['end'])),3)
        assert selected[-1]['end']>selected[0]['start']
        alignment.append({'shot':cue['shot'],'speaker':cue['speaker'],'old_start':cue['start'],'new_start':selected[0]['start'],'old_end':cue['end'],'new_end':selected[-1]['end']})
        cue.update(start=selected[0]['start'],end=selected[-1]['end'],character_timings=selected,timing_basis='remote_asr_actual_reclocked_final_audio_character_alignment')
    write(WORK/'subtitle_alignment.json',{'text_similarity':matcher.ratio(),'cue_count':len(alignment),'differences':differences,'cues':alignment,'limits':'对齐字幕时间，不把ASR替换词当作读音正确；规范屏幕词保留原稿。'})
    base=TOPIC/timeline['finish_source']
    assert sha(base)==timeline['finish_source_sha256']
    audio_video=TOPIC/timeline['final']
    assert sha(audio_video)==timeline['final_sha256']
    patch=TOPIC/'renders/english270/localized/V05.v2.mp4'
    captions=WORK/'full_aligned_overlay.v3.ass'
    finish.overlay(captions,production,timeline,'en',timeline['notice_start'])
    fonts=Path(os.path.relpath(ROOT/'.cache/fonts/misans',WORK)).as_posix()
    output=TOPIC/'renders/exports/english270/t21_h_pylori.en.english270.v3.mp4'
    filters=(f'[0:v]fps=30,setpts=PTS-STARTPTS[base];[1:v]fps=30,setpts=PTS-STARTPTS+54.24/TB[patch];'
        f"[base][patch]overlay=x=0:y=0:enable='gte(t,54.24)*lt(t,69.312)':eof_action=pass:repeatlast=0,ass={captions.name}:fontsdir={fonts}[v]")
    subprocess.run(['ffmpeg','-y','-v','warning','-i',str(base),'-i',str(patch),'-i',str(audio_video),'-filter_complex',filters,
        '-map','[v]','-map','2:a:0','-t',str(timeline['final_duration']),'-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(output)],cwd=WORK,check=True)
    assert audio_sha(output)==audio_sha(audio_video),'最终音轨变化，禁止复用转写'
    check=subprocess.run(['ffmpeg','-v','error','-i',str(output),'-f','null','-'],capture_output=True,text=True)
    assert check.returncode==0 and not check.stderr.strip(),check.stderr[:300]
    timeline.update(final=output.relative_to(TOPIC).as_posix(),final_sha256=sha(output),subtitle_alignment='_internal/english_delivery270/subtitle_alignment.json')
    package=f'reviews/native_media/en-{timeline["final_sha256"][:12]}'
    timeline['native_media_review']={'package':package,'status':'awaiting_actual_listening_and_dynamic_review'}
    timeline_path=WORK/'production_timeline.en.v3.json';write(timeline_path,timeline)
    srt=output.with_suffix('.srt');finish.write_captions(timeline,srt)
    preview_path=TOPIC/'previews/english270_v3_en/preview.en.json'
    NativeAssembly(production).preview('en',timeline,timeline_path,srt,preview_path)
    preview=read(preview_path)
    preview.update(title='Explore · Stomach t21 · English YouTube candidate270 v3',status='english270_v3_pending_actual_listening_not_locked',tagline='English native audio · aligned 60px subtitles · YouTube 16:9')
    preview['languages']=[{'lang':'zh','label':'中文','preview':'ai_videos/edu_videos/tansuo/t21_h_pylori/previews/finish267_zh/preview.json'},{'lang':'en','label':'English','preview':'ai_videos/edu_videos/tansuo/t21_h_pylori/previews/english270_v3_en/preview.en.json'}]
    write(preview_path,preview)
    review=NativeMediaReview(TOPIC)
    review.prepare(timeline['final'],timeline_path.relative_to(TOPIC).as_posix(),'en',package,[],ledger='_internal/english_delivery270/source_ledger.v2.json')
    data=read(review.path(package)/'package.json')
    assert data['audio_sha256']==old_package['audio_sha256']
    data.update(checks={'remote_asr':'completed','listening':'not_reviewed','visual':'not_reviewed'},transcript=old_package['transcript'],remote_asr_reuse={'source_package':old_review_path,'audio_sha256':data['audio_sha256'],'basis':'v2实际编码音轨原码复制，最终FLAC指纹完全一致；本轮只改变字幕时点和V05图形。'})
    words=transcript['words'];data['term_flags']=[];data['dialogue_comparison']=[]
    for term in review.lexicon()['terms']:
        if term['lang']!='en':continue
        for shot in timeline['shots']:
            if shot['id'] not in term['shots']:continue
            planned=''.join(c['text'] for c in timeline['subtitles'] if c['shot']==shot['id'])
            if norm(term['display']) not in norm(planned):continue
            actual_text=''.join(w['text'] for w in words if w['end']>shot['offset'] and w['start']<shot['offset']+shot['duration'])
            if not any(norm(f) in norm(actual_text) for f in term['asr_forms']):data['term_flags'].append(shot['id']+':'+term['id'])
    for shot in timeline['shots']:
        expected_text=''.join(c['text'] for c in timeline['subtitles'] if c['shot']==shot['id'])
        actual_text=''.join(w['text'] for w in words if w['end']>shot['offset'] and w['start']<shot['offset']+shot['duration'])
        similarity=SequenceMatcher(None,norm(expected_text),norm(actual_text)).ratio()
        data['dialogue_comparison'].append({'shot':shot['id'],'expected':expected_text,'actual_asr':actual_text,'similarity':similarity,'status':'flag' if similarity<.9 else 'matched_text_only'})
        if similarity<.9:data['term_flags'].append(shot['id']+':dialogue')
    write(review.path(package)/'package.json',data)
    candidate={'video':timeline['final'],'timeline':timeline_path.relative_to(TOPIC).as_posix(),'sha256':timeline['final_sha256'],'native_performances_retained':True,'audio_identical_to_v2':True,'review':package,'preview':'previews/english270_v3_en/preview.en.json','attempt':'v3'}
    write(WORK/'candidate.v3.json',candidate);write(WORK/'candidate.json',candidate)
    print(json.dumps(candidate,ensure_ascii=False))

if __name__=='__main__':main()
