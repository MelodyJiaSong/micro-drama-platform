from __future__ import annotations
import copy
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT))
from tools.edu_native_video import NativeVideoProduction
from tools.edu_native_assemble import NativeAssembly
from tools.media_client import MediaClient
from tools.service_request import RequestLog

TOPIC = ROOT / 'ai_videos/edu_videos/tansuo/t21_h_pylori'
WORK = TOPIC / '_internal/finish267'
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
write = NativeVideoProduction.save
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    task = read(WORK / 'V04_second_task.json')
    assert task['status'] == 'completed'
    audio = WORK / 'retake_asr/native.wav'
    audio.parent.mkdir(parents=True, exist_ok=True)
    if not audio.exists():
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(TOPIC/task['video']), '-vn', '-ar', '16000', '-ac', '1', str(audio)], check=True)
    transcript = audio.parent / 'transcript.json'
    if not transcript.exists():
        argv = ['transcribe', '--audio', str(audio), '--out', str(transcript), '--authorization', '用户follow-up268要求修复V04音色，远程转写第二轮真实原生片源，不提供预期台词提示。']
        RequestLog(TOPIC).invoke('media_generation_service', 'creation transcribe', {'argv': argv}, lambda: MediaClient().provider_cli('creation', argv))
    actual = read(transcript)
    assert actual['http_status'] == 200
    timeline = copy.deepcopy(read(TOPIC/'_internal/revision259/production_timeline.json'))
    old_sha = timeline['final_sha256']
    folder = TOPIC/'renders/finish267/assembled/zh'
    folder.mkdir(parents=True, exist_ok=True)
    assembly = NativeAssembly(NativeVideoProduction(TOPIC))
    normalized, ledger, cursor = [], [], 0.0
    for shot in timeline['shots']:
        previous = float(shot['offset'])
        duration = float(task['media']['format']['duration']) if shot['id']=='V04' else float(shot['duration'])
        segment = shot['segments'][0]
        if shot['id']=='V04':
            segment.update(video=task['video'], sha256=task['video_sha256'])
        source = TOPIC/segment['video']
        assert sha(source) == segment['sha256']
        shot.update(offset=round(cursor,3), duration=duration)
        segment.update(offset=round(cursor,3), duration=duration)
        for cue in timeline['subtitles']:
            if cue['shot'] != shot['id']: continue
            delta = cursor-previous
            for key in ('start','end'): cue[key]=round(cue[key]+delta,3)
            for char in cue.get('character_timings',[]):
                for key in ('start','end'): char[key]=round(char[key]+delta,3)
        destination = folder/'segments'/f"{shot['id']}.mp4"
        if shot['id']=='V04':
            assembly.normalized({'video':segment['video'],'video_sha256':segment['sha256'],'media':{'format':{'duration':str(duration)}},'shot':shot['id'],'segment':1}, shot['visual_route'], destination)
        else:
            destination=TOPIC/'renders/revision259/assembled/zh/segments'/f"{shot['id']}.mp4"
            assert destination.is_file()
        normalized.append(destination)
        ledger.append({'shot':shot['id'],'path':segment['video'],'in':0,'out':duration,'note':'268第二轮原生修复，邻镜林原音参考' if shot['id']=='V04' else '复用259实际选片；V01用户实际听审通过'})
        cursor+=duration
    s=next(s for s in timeline['shots'] if s['id']=='V04')
    cues=[c for c in timeline['subtitles'] if c['shot']=='V04']
    norm=lambda x:re.sub(r'[^\w]','',x)
    expected=''.join(norm(c['text']) for c in cues)
    chars=[]
    for word in actual['actual_transcription']['words']:
        letters=norm(word['text'])
        for i,char in enumerate(letters):
            span=(word['end']-word['start'])/len(letters)
            chars.append({'actual':char,'start':round(s['offset']+word['start']+i*span,3),'end':round(s['offset']+word['start']+(i+1)*span,3)})
    decoded=''.join(c['actual'] for c in chars)
    print(json.dumps({'expected':expected,'actual':decoded},ensure_ascii=False),flush=True)
    if len(chars)!=len(expected): raise RuntimeError('新音轨台词长度不同，需人工核对后对齐')
    position=0
    for cue in cues:
        n=len(norm(cue['text'])); selected=chars[position:position+n];position+=n
        cue.update(start=selected[0]['start'],end=selected[-1]['end'],character_timings=selected,timing_basis='remote_asr_from_actual_second_retake_audio')
    for scene in timeline['scenes']: scene['t']=next(s['offset'] for s in timeline['shots'] if s['scene']==scene['id'])
    timeline.update(duration=round(cursor,3),version='finish267',previous_video_sha256=old_sha,locked=False)
    for key in ('final','final_duration','final_sha256','media','native_media_review','finish_source','finish_source_sha256'): timeline.pop(key,None)
    listing=folder/'concat.txt'
    listing.write_text(''.join(f"file '{p.as_posix()}'\n" for p in normalized),encoding='utf-8')
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(listing),'-c','copy',str(folder/'joined.mp4')],check=True)
    write(WORK/'production_timeline.json',timeline)
    write(WORK/'ledger_zh.json',ledger)
    write(WORK/'retake_asr/summary.json',{'expected':expected,'actual_asr':actual['actual_transcription']['text'],'text_equal':expected==decoded,'voice_review':'requires_actual_listening'})

if __name__=='__main__': main()
