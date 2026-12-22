"""Verify the current cut against encoded annotated segments, not old bare stills."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / 'edu_videos/tansuo/t01_inside_a_chip'
WORK = TOPIC / 'renders/review274/storyboard_cut'
REVIEW = TOPIC / '_internal/reviews/revision274'
VIDEO = TOPIC / 'renders/exports/review274/t01_inside_a_chip.zh.boundary274.mp4'
TIMELINE = TOPIC / 'production_timeline.review274.json'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding='utf8'))

def frame(path, t):
    data = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', f'{t:.6f}', '-i', str(path),
        '-frames:v', '1', '-vf', 'scale=640:360', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-threads', '1', '-'])
    return np.frombuffer(data, dtype=np.uint8).reshape(360, 640, 3)

def check(task):
    shot, point, local = task
    actual = frame(VIDEO, shot['offset'] + local)
    expected = frame(WORK / f"segments/{shot['id']}.mp4", local)
    mae = float(np.abs(actual.astype(float) - expected.astype(float)).mean())
    path = WORK / f"actual_frames/{shot['id']}_{point}.jpg"
    path.parent.mkdir(exist_ok=True)
    Image.fromarray(actual).save(path, quality=92)
    return {'shot': shot['id'], 'scene': shot['scene'], 'point': point,
        't': shot['offset'] + local, 'mae': mae, 'pass': mae < 8,
        'frame': path.relative_to(ROOT).as_posix()}

def main():
    tl = read(TIMELINE)
    tasks = [(s, name, t) for s in tl['shots'] for name, t in
        [('start', .15), ('mid', s['duration'] / 2 + .015), ('end', s['duration'] - .15)]]
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(check, tasks))
    report = {'video_sha256': sha(VIDEO), 'timeline_sha256': sha(TIMELINE),
        'method': 'Final cut start/mid/end versus corresponding encoded annotated segment; MAE<8.',
        'checks': rows, 'passed': all(r['pass'] for r in rows), 'count': len(rows)}
    (WORK / 'frame_verification.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf8')
    assert report['passed'], [r for r in rows if not r['pass']]
    font = ImageFont.truetype(str(ROOT / '.cache/fonts/misans/MiSans-Regular.ttf'), 22)
    sheets = REVIEW / 'actual_contact_sheets'
    sheets.mkdir(exist_ok=True)
    for scene in dict.fromkeys(s['scene'] for s in tl['shots']):
        shots = [s for s in tl['shots'] if s['scene'] == scene]
        canvas = Image.new('RGB', (1920, len(shots)*395), '#101820')
        draw = ImageDraw.Draw(canvas)
        for row, shot in enumerate(shots):
            for col, point in enumerate(['start', 'mid', 'end']):
                canvas.paste(Image.open(WORK/f"actual_frames/{shot['id']}_{point}.jpg"), (col*640,row*395+35))
                draw.text((col*640+10,row*395+5), f"{shot['id']} / {point}", font=font, fill='white')
        canvas.save(sheets/f'{scene}.jpg', quality=92)
    phase_rows=[]
    for shot in tl['shots']:
        key=shot.get('annotation_key')
        count=2 if key in {'selected','v7_09','cache_vs_ram'} else 0
        if not count:continue
        first=shot['lines'][0]
        for phase in range(count):
            if key=='v7_09':
                local=first['start']+(first['end']-first['start'])*(.25 if phase==0 else .8)
            elif key=='selected':local=shot['duration']*(phase+.5)/count
            elif key=='cache_vs_ram':
                boundary=first['start']+(first['end']-first['start'])*shot.get('annotation_switch_ratio',.6)
                local=(first['start']+boundary)/2 if phase==0 else (boundary+first['end'])/2
            else:local=first['start']+(first['end']-first['start'])*(phase+.5)/count
            t=shot['offset']+local
            target=WORK/f"actual_frames/{shot['id']}_phase{phase}.jpg"
            Image.fromarray(frame(VIDEO,t)).save(target,quality=94)
            phase_rows.append({'shot':shot['id'],'phase':phase,'t':t,'frame':target.relative_to(ROOT).as_posix()})
    phase_shots=list(dict.fromkeys(r['shot'] for r in phase_rows))
    canvas=Image.new('RGB',(1920,len(phase_shots)*395),'#101820')
    draw=ImageDraw.Draw(canvas)
    for row,key in enumerate(phase_shots):
        for item in [r for r in phase_rows if r['shot']==key]:
            x=item['phase']*640;y=row*395
            canvas.paste(Image.open(ROOT/item['frame']),(x,y+35))
            draw.text((x+10,y+5),f"{key} phase {item['phase']} / {item['t']:.2f}s",font=font,fill='white')
    canvas.save(sheets/'phase_transitions.jpg',quality=94)
    report['actual_phase_samples']=phase_rows
    def pcm(p):
        return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-vn','-ar','48000','-ac','1','-f','s16le','-'])
    original = pcm(TOPIC/'audio/reference274/preview.m4a')
    rendered = pcm(VIDEO)
    same = rendered == original[:len(rendered)]
    assert same, 'Final AAC does not match source AAC'
    report['audio_pcm_equals_reference_prefix'] = same
    report['audio_pcm_bytes'] = len(rendered)
    (WORK / 'frame_verification.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf8')
    print(json.dumps({'checks':len(rows),'passed':True,'audio_match':same,'sheets':str(sheets)}))

if __name__ == '__main__':
    main()
