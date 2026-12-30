"""只核对 c18d1aa83f3f4c2bac053ef8504bb7b6 的原任务并补收，不提供提交入口。"""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import subprocess
import uuid

from tools import shot_take, video_review
from tools.gen_turntable_videos import video_url
from tools.preview_handoff import digest
from tools.service_request import RequestLog

HERE = Path(__file__).resolve().parent
EPISODE = HERE.parents[2]
GROUP = 'M023R133'
BATCH = 'c18d1aa83f3f4c2bac053ef8504bb7b6'
read = lambda f: json.loads(f.read_bytes())


def save(f, data):
    temp = f.with_suffix('.tmp')
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf8', newline='\n')
    temp.replace(f)


def receive():
    queue = video_review.QUEUE / BATCH
    record = video_review.load(BATCH)
    proof = read(queue/'clicked.json')
    assert proof['digest'] == video_review.fingerprint(record) == read(HERE/'review-link.json')['fingerprint']
    assert proof['approval']['channel'] == 'chat' and proof['approval']['quote'] == '出片'
    plan = record['plan']
    row, = plan['rows']
    assert row['group'] == GROUP and len(row['inputs']) == 5
    assert row['seconds'] == 4 and len(row['shots']) == 1 and row['shots'][0]['key'] == 's34_st22'
    target = video_review.ROOT / plan['source']
    assert digest(target) == plan['source_hash'] == read(HERE/'validation.json')['source']
    if not (queue/'0.json').exists():
        print('管理端已登记，平台回执暂未写入')
        return
    job = read(queue/'0.json')
    assert job['request_id'] == str(uuid.uuid5(uuid.UUID(BATCH), GROUP))
    if not job.get('receipt'):
        print('请求状态待查', job.get('stopped'), job['request_id'])
        return
    sid = job['receipt']['submit_id']
    dest = HERE/GROUP
    dest.mkdir(exist_ok=True)
    if not (dest/'receipt.json').is_file():
        save(dest/'receipt.json', job)
    assert job == read(dest/'receipt.json')
    print('原任务', sid, '回执积分', job['receipt'].get('credit_count'), flush=True)
    video = dest/'original.mp4'
    if (dest/'video.json').exists():
        assert read(dest/'video.json')['sha'] == digest(video) and read(dest/'video.json')['sid'] == sid
        print('已完整下载')
        return
    state = read(dest/'status.json') if (dest/'status.json').exists() else {}
    if state.get('state') in ('failed','fail','cancelled','canceled'):
        print('平台终态',state.get('state'), state.get('reason','')[:180])
        return
    if not video.exists():
        result = shot_take.query(EPISODE, sid, None)
        status = result.get('gen_status') or 'unknown'
        current = dict(at=datetime.now(timezone.utc).isoformat(timespec='seconds'), sid=sid, state=status,
                       attempt=state.get('attempt',0)+1, downloads=state.get('downloads',0),
                       remaining=result.get('estimated_remaining_seconds'), credits=result.get('credit_count'),
                       reason=str(result.get('fail_reason') or result.get('error') or '')[:250])
        save(dest/'status.json',current)
        print(current['at'],status,'预计剩余秒',current['remaining'],'原因',current['reason'][:120],flush=True)
        if status!='success' or not video_url(result):
            return
        current['downloads'] += 1
        assert current['downloads']<=3
        save(dest/'status.json',current)
        partial = dest/('download-%d.mp4'%current['downloads'])
        assert not partial.exists()
        RequestLog(target).download('dreamina',video_url(result),partial,timeout=155,attempt=current['downloads'])
        issue = shot_take.media_problem(partial,row['seconds'])
        if issue:
            raise ValueError(issue)
        partial.replace(video)
    streams = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_type,codec_name,width,height,duration,sample_rate,channels,start_time,nb_frames,r_frame_rate',
        '-of','json',str(video)]))['streams']
    stream, = [x for x in streams if x['codec_type']=='video']
    assert stream['width']==1280 and stream['height']==720
    prompt = hashlib.sha256(row['prompt'].encode('utf-8')).hexdigest()
    assert prompt == read(target)['seedance']['groups'][0]['promptSha256']
    meta = dict(sid=sid, batch=BATCH, group=GROUP, sha=digest(video), file=video.relative_to(video_review.ROOT).as_posix(),
                referenceUse='preview-only', purpose='cut', streams=streams, prompt=prompt,
                originalInputs=[x['sha256'] for x in row['inputs']], at=datetime.now(timezone.utc).isoformat(timespec='seconds'))
    save(dest/'video.json',meta)
    print('完整解码通过', stream['nb_frames'],'帧',stream['duration'],'s',meta['sha'][:12])


if __name__ == '__main__':
    receive()
