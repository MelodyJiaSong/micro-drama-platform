from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from array import array
from pathlib import Path

from PIL import Image, ImageDraw

TOPIC = Path(__file__).resolve().parents[2]
WORK = TOPIC / '_internal/revision259'


def verify(lang: str) -> None:
    suffix = '.en' if lang == 'en' else ''
    timeline_path = WORK / f'production_timeline{suffix}.json'
    timeline = json.loads(timeline_path.read_text(encoding='utf-8'))
    movie = TOPIC / timeline['final']
    digest = hashlib.file_digest(movie.open('rb'), 'sha256').hexdigest()
    assert digest == timeline['final_sha256']
    destination = WORK / 'verification' / lang
    destination.mkdir(parents=True, exist_ok=True)
    frames = []
    for shot in timeline['shots']:
        cues = [c for c in timeline['subtitles'] if c['shot'] == shot['id']]
        selected = max(cues, key=lambda c: len(c['text'])) if cues else None
        middle = (selected['start'] + selected['end']) / 2 if selected else shot['offset'] + shot['duration'] / 2
        times = [shot['offset'] + 0.2, middle, shot['offset'] + shot['duration'] - 0.2]
        row = []
        for label, time in zip(['start', 'dialogue', 'end'], times, strict=True):
            output = destination / f"{shot['id']}_{label}.jpg"
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(time), '-i', str(movie),
                            '-frames:v', '1', '-q:v', '2', str(output)], capture_output=True, check=True)
            row.append({'shot': shot['id'], 'sample': label, 't': round(time, 3),
                        'path': output.relative_to(TOPIC).as_posix(),
                        'sha256': hashlib.file_digest(output.open('rb'), 'sha256').hexdigest()})
        frames.append(row)
    contacts = []
    for page in range(0, len(frames), 7):
        rows = frames[page:page + 7]
        contact = Image.new('RGB', (1280, 264 * len(rows)), '#181818')
        draw = ImageDraw.Draw(contact)
        for y, row in enumerate(rows):
            for x, item in enumerate(row):
                with Image.open(TOPIC / item['path']) as picture:
                    picture.thumbnail((426, 240))
                    contact.paste(picture, (426 * x, 264 * y + 24))
                draw.text((426 * x + 5, 264 * y + 5), f"{item['shot']} / {item['sample']} / {item['t']}s", fill='white')
        output = destination / f'contact_{page // 7 + 1}.jpg'
        contact.save(output, quality=95)
        contacts.append(output.relative_to(TOPIC).as_posix())
    silence = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(timeline['notice_start']), '-i', str(movie),
                              '-vn', '-ac', '1', '-ar', '48000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
    assert silence and not any(array('h', silence))
    packets = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                         'packet=pts_time', '-of', 'json', str(movie)], capture_output=True, text=True, check=True).stdout)
    ordered = sorted(float(p['pts_time']) for p in packets['packets'])
    max_gap = max(b - a for a, b in zip(ordered, ordered[1:]))
    assert max_gap < 0.067
    result = {'lang': lang, 'video': timeline['final'], 'video_sha256': digest,
              'duration': timeline['final_duration'], 'frame_samples': frames, 'contacts': contacts,
              'frame_count': len(ordered), 'maximum_frame_gap': max_gap,
              'notice_silence': True, 'subtitle_size': 60, 'upper_headlines_and_beats': False,
              'listening_review': 'not_reviewed', 'independent_visual_review': 'pending'}
    (destination / 'summary.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['lang', 'video_sha256', 'duration', 'frame_count', 'maximum_frame_gap']}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    verify(sys.argv[1])
