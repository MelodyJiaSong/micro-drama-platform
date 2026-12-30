from __future__ import annotations
import copy
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[6]
TOPIC=ROOT/'ai_videos/edu_videos/tansuo/t21_h_pylori'
WORK=TOPIC/'_internal/english_delivery270'
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(TOPIC/'storyboard'))
import build_native_finish as finish
from tools.edu_native_video import NativeVideoProduction
from tools.edu_native_assemble import NativeAssembly
from tools.edu_native_review import NativeMediaReview

read=lambda p:json.loads(p.read_text(encoding='utf-8'))
write=NativeVideoProduction.save
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def audio_hash(p):return subprocess.run(['ffmpeg','-v','error','-i',str(p),'-vn','-f','hash','-hash','sha256','-'],capture_output=True,text=True,check=True).stdout.strip()

def main():
    attempt=sys.argv[1] if len(sys.argv)>1 else 'v1'
    suffix='' if attempt=='v1' else '.'+attempt
    production=NativeVideoProduction(TOPIC)
    timeline=copy.deepcopy(read(TOPIC/'_internal/revision259/production_timeline.en.json'))
    baseline=TOPIC/timeline['final']
    assert sha(baseline)==timeline['final_sha256']
    replacement=read(WORK/f'V05_localized{suffix}.json')
    patch=TOPIC/replacement['video']
    assert sha(patch)==replacement['sha256']
    shot=next(s for s in timeline['shots'] if s['id']=='V05')
    start,end=shot['offset'],shot['offset']+shot['duration']
    full_ass=WORK/f'full_overlay_reference{suffix}.ass'
    finish.overlay(full_ass,production,timeline,'en',timeline['notice_start'])
    text=full_ass.read_text(encoding='utf-8-sig')
    header,events=text.split('[Events]\n',1)
    selected=[events.splitlines()[0]]
    for row in events.splitlines()[1:]:
        if not row.startswith('Dialogue:'):continue
        fields=row.split(',',9)
        def seconds(s):
            h,m,sec=s.split(':');return int(h)*3600+int(m)*60+float(sec)
        a,b=seconds(fields[1]),seconds(fields[2])
        if a>=start-.02 and b<=end+.02:selected.append(row)
    captions=WORK/f'v05_caption_overlay{suffix}.ass'
    captions.write_text(header+'[Events]\n'+'\n'.join(selected)+'\n',encoding='utf-8-sig')
    output=TOPIC/f'renders/exports/english270/t21_h_pylori.en.english270{suffix}.mp4'
    output.parent.mkdir(parents=True,exist_ok=True)
    fonts=Path(os.path.relpath(ROOT/'.cache/fonts/misans',WORK)).as_posix()
    filters=(f'[1:v]fps=30,setpts=PTS-STARTPTS+{start}/TB[patch];'
        f"[0:v][patch]overlay=x=0:y=0:enable='gte(t,{start})*lt(t,{end})':eof_action=pass:repeatlast=0,"
        f'ass={captions.name}:fontsdir={fonts}[v]')
    cmd=['ffmpeg','-y','-v','warning','-i',str(baseline),'-i',str(patch)]
    if attempt=='v2':
        alignment=read(WORK/'native_audio_realignment.json')
        voice=TOPIC/alignment['voice_master']
        assert sha(voice)==alignment['sha256']
        music=ROOT/timeline['music']
        assert sha(music)==timeline['music_sha256']
        cmd+=['-i',str(voice),'-stream_loop','-1','-i',str(music)]
        total,notice=timeline['duration'],timeline['notice_start']
        silence=notice-.25
        filters+=(f';[2:a]aresample=48000,asetpts=N/SR/TB,asplit=2[voice][key];'
            f"[3:a]aresample=48000,atrim=0:{total},volume=-26dB,afade=t=in:d=2,afade=t=out:st={notice-1}:d=1,volume=0:enable='gte(t,{notice})'[music];"
            '[music][key]sidechaincompress=threshold=0.03:ratio=8:attack=30:release=500[ducked];'
            '[voice][ducked]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11[processed];'
            f'[processed]atrim=0:{silence},asetpts=PTS-STARTPTS[keep];'
            f'anullsrc=r=48000:cl=mono,atrim=0:{total-silence},asetpts=PTS-STARTPTS[silence];'
            '[keep][silence]concat=n=2:v=0:a=1[a]')
    cmd+=['-filter_complex',filters,'-map','[v]','-map','[a]' if attempt=='v2' else '0:a:0','-t',str(timeline['final_duration']),'-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p']
    cmd+=['-c:a','aac','-b:a','192k','-ar','48000'] if attempt=='v2' else ['-c:a','copy']
    cmd+=['-movflags','+faststart',str(output)]
    subprocess.run(cmd,cwd=WORK,check=True)
    digest=audio_hash(output)
    if attempt=='v1':assert digest==audio_hash(baseline),'音轨发生改变，不能沿用既有实际音频证据'
    checked=subprocess.run(['ffmpeg','-v','error','-i',str(output),'-f','null','-'],capture_output=True,text=True)
    assert checked.returncode==0 and not checked.stderr.strip(),checked.stderr[:300]
    shot['segments'][0].update(video=replacement['video'],sha256=replacement['sha256'])
    timeline.update(version='english270',final=output.relative_to(TOPIC).as_posix(),final_sha256=sha(output),
        previous_final=baseline.relative_to(TOPIC).as_posix(),previous_final_sha256=sha(baseline),locked=False,
        visual_patch={'shot':'V05','source':replacement['video'],'interval':[start,end]},
        audio_preservation={'policy':'AAC stream copy from revision259, decoded PCM identical','decoded_audio_sha256':digest})
    if attempt=='v2':
        timeline['audio_preservation']={'policy':'逐镜原生表演转PCM精确拼接并重新混音，修正旧后期样本时钟偏移；不使用TTS','decoded_audio_sha256':digest,'source_record':'_internal/english_delivery270/native_audio_realignment.json'}
        timeline['native_voice_master']=alignment['voice_master']
    package=f'reviews/native_media/en-{timeline["final_sha256"][:12]}'
    timeline['native_media_review']={'package':package,'status':'awaiting_actual_listening_and_dynamic_review'}
    timeline_path=WORK/f'production_timeline.en{suffix}.json'
    write(timeline_path,timeline)
    srt=output.with_suffix('.srt');finish.write_captions(timeline,srt)
    preview_folder='english270_en' if attempt=='v1' else f'english270_{attempt}_en'
    preview_path=TOPIC/f'previews/{preview_folder}/preview.en.json'
    assembly=NativeAssembly(production)
    assembly.preview('en',timeline,timeline_path,srt,preview_path)
    preview=read(preview_path)
    preview.update(title='Explore · Stomach t21 · English YouTube candidate270',status='english270_pending_actual_listening_not_locked',tagline='English native audio · 60px subtitles · YouTube 16:9')
    preview['languages']=[{'lang':'zh','label':'中文','preview':'ai_videos/edu_videos/tansuo/t21_h_pylori/previews/finish267_zh/preview.json'},{'lang':'en','label':'English','preview':f'ai_videos/edu_videos/tansuo/t21_h_pylori/previews/{preview_folder}/preview.en.json'}]
    write(preview_path,preview)
    ledger=[{'shot':s['id'],'path':s['segments'][0]['video'],'in':0,'out':s['duration'],'note':'V05画面标注重新本地化；原音不变' if s['id']=='V05' else '沿用259原生片源及剪辑'} for s in timeline['shots']]
    ledger_path=WORK/f'source_ledger{suffix}.json'
    write(ledger_path,ledger)
    review=NativeMediaReview(TOPIC)
    review.prepare(timeline['final'],timeline_path.relative_to(TOPIC).as_posix(),'en',package,['V05'],ledger=ledger_path.relative_to(TOPIC).as_posix())
    if attempt=='v2':
        review.transcribe(review.path(package),'用户follow-up270制作英文版；本次按原生片源修正音轨后期时钟，核对当前实际最终编码音轨，不提供预期台词提示，不冒记音色通过。')
    else:
        old=read(TOPIC/'_internal/reviews/native_media/en-efd0015936d2/package.json')
        current=read(review.path(package)/'package.json')
        assert current['audio_sha256']==old['audio_sha256'],'最终音频提取物不同，不可复用转写'
        current.update(checks={'remote_asr':'completed','listening':'not_reviewed','visual':'not_reviewed'},transcript=old['transcript'],term_flags=old['term_flags'],dialogue_comparison=old['dialogue_comparison'],remote_asr_reuse={'source_package':'_internal/reviews/native_media/en-efd0015936d2/package.json','basis':'最终编码AAC和实际解码FLAC指纹逐字节一致，复用同一实际音轨的转写。','audio_sha256':current['audio_sha256']})
        write(review.path(package)/'package.json',current)
    candidate={'video':timeline['final'],'timeline':timeline_path.relative_to(TOPIC).as_posix(),'sha256':timeline['final_sha256'],'decoded_audio_identical':attempt=='v1','native_performances_retained':True,'remote_asr_reused_same_flac':attempt=='v1','review':package,'preview':f'previews/{preview_folder}/preview.en.json','attempt':attempt}
    previous=WORK/'candidate.json'
    if attempt!='v1' and previous.exists() and not (WORK/'candidate.v1.json').exists():
        write(WORK/'candidate.v1.json',read(previous))
    write(WORK/f'candidate.{attempt}.json',candidate)
    write(WORK/'candidate.json',candidate)
    print(json.dumps(read(WORK/'candidate.json'),ensure_ascii=False))

if __name__=='__main__':main()
