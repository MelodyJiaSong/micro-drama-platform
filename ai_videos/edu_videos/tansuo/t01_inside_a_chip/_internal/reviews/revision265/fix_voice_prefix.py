"""Remove only the ASR-located out-of-script prefix; preserve the provider original."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
import soundfile as sf

ROOT=Path(__file__).resolve().parents[6]
sys.path.insert(0,str(ROOT))
from tools.edu_video import SR,trimmed

P=ROOT/'edu_videos/tansuo/t01_inside_a_chip'
A=P/'audio/reference265'
read=lambda p:json.loads(p.read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
receipt=A/'林/l38.json'
original=read(receipt)
assert original['wav']=='audio/reference265/林/l38_s1.wav','Already edited; do not repeat'
run=read(A/'run.json')
assert len(run['jobs'])==51 and not run['failures']
archive=A/'before_prefix_fix';archive.mkdir(exist_ok=True)
for name in ['run.json','preview.m4a','preview.wav']:
    assert not (archive/name).exists()
    shutil.copyfile(A/name,archive/name)
old_report=P/'_internal/reviews/revision265/audio_verification.json'
shutil.copyfile(old_report,old_report.with_name('audio_verification.initial.json'))
shutil.copyfile(receipt,receipt.with_name('l38.pre_edit.json'))
timeline=read(P/'production_timeline.review265.json')
line=next(r for r in timeline['subtitles'] if r['id']=='l38')
assert line['start']==148.558
source=P/original['wav']
assert sha(source)==original['sha256']
# Original full-mix remote ASR: last unwanted word ends 152.36;
# desired first word starts 153.24. Cut at 153.00 leaves 240 ms pre-roll.
cut_seconds=153.00-line['start']
audio=trimmed(source)
target=receipt.with_name('l38_prefix_removed.wav')
sf.write(target,audio[round(cut_seconds*SR):],SR,subtype='PCM_24')
edited={**original,'wav':target.relative_to(P).as_posix(),'sha256':sha(target),
    'audio_edit':{'kind':'remove_out_of_script_prefix','source':original['wav'],'source_sha256':original['sha256'],
        'cut_seconds_in_trimmed_source':cut_seconds,'asr_original_mix_sha256':run['preview_sha256'],
        'asr_transcript':'audio/reference265/asr/transcript_final.json',
        'last_unwanted_word_end_global':152.36,'first_desired_word_start_global':153.24,
        'cut_global':153.00,'expected_first_word_preroll_seconds':.24,
        'scope':'Editorial removal; script and provider original unchanged. Re-transcribe the final mix.'}}
write(receipt,edited)
run['jobs']=[edited if j['id']=='l38' else j for j in run['jobs']]
run.pop('preview_sha256',None)
run['audio_edit_pending_reassembly']=True
write(A/'run.json',run)
write(P/'_internal/reviews/revision265/audio_prefix_fix.json',edited['audio_edit'])
print('Removed prefix from l38; original, old mix and ASR retained; reassembly required.')
