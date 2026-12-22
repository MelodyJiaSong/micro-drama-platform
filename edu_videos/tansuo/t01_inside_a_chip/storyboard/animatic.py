"""按当前双语音频时间轴合成有声静帧故事板；逐镜缓存，可中断续跑。"""
import argparse
import hashlib
import json
import subprocess
import textwrap
import sys
from pathlib import Path
from PIL import ImageFont

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parent
ROOT = TOPIC.parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def probe(path):
    return json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)
    ]))


def stamp(seconds):
    cs = round(seconds * 100)
    return f'{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}'


def build(lang):
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf' if lang == 'en' else 'C:/Windows/Fonts/NotoSansSC-VF.ttf', 26)
    source = TOPIC / ('audio_preview.json' if lang == 'zh' else 'audio_preview.en.json')
    preview = json.loads(source.read_text(encoding='utf-8'))
    sys.path.insert(0, str(ROOT / 'tools'))
    from character_dialogue import CharacterDialogueReview
    from audio_preview import display
    manifest = json.loads((TOPIC / ('audio/preview_manifest.json' if lang == 'zh' else 'audio/preview_manifest.en.json')).read_text(encoding='utf-8'))
    CharacterDialogueReview(TOPIC).require_pass(manifest)
    planned_lines = [line for scene in manifest['scenes'] for shot in scene['shots'] for line in shot['lines']]
    assert [cue['text'] for cue in preview['cues']] == [display(line['text']) for line in planned_lines], '音频预览仍是旧台词，先重建音频'
    approvals = json.loads((HERE / 'frame_approvals.json').read_text(encoding='utf-8'))
    approved = {r['path']: r for r in approvals.values()}
    cache = TOPIC / 'renders' / 'animatic' / lang
    cache.mkdir(parents=True, exist_ok=True)
    parts, sources = [], []
    for index, item in enumerate(preview['items']):
        image = ROOT / item['image']
        image_sha = sha(image)
        assert approved[item['image']]['status'] == 'pass'
        assert image_sha == approved[item['image']]['sha256']
        duration = item['end'] - item['t']
        label = '有声故事板 · 静帧示意 · 待听审' if lang == 'zh' else 'Storyboard / still illustrations / listening review pending'
        ass = '''[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Noto Sans SC,26,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,2,40,40,18,1
Style: Label,Noto Sans SC,18,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,7,20,20,8,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
        if lang == 'en':
            ass = ass.replace('Noto Sans SC', 'Arial')
        ass += f"Dialogue: 0,0:00:00.00,{stamp(duration)},Label,,0,0,0,,{label} | {index + 1}/{len(preview['items'])}\n"
        for cue in preview['cues']:
            start, end = max(cue['t'], item['t']), min(cue['end'], item['end'])
            if end <= start:
                continue
            who = {'林工': 'Lin', '阿凯': 'Kai'}.get(cue['who'], cue['who']) if lang == 'en' else cue['who']
            text = f"{who}: {cue['text']}".replace('{', '(').replace('}', ')').replace('\\', '/')
            lines = textwrap.wrap(text, width=39)
            if lang == 'en':
                lines = ['']
                for word in text.split():
                    candidate = (lines[-1] + ' ' + word).strip()
                    if font.getlength(candidate) > 1120:
                        lines.append(word)
                    else:
                        lines[-1] = candidate
            assert len(lines) <= 4, (index, lines)
            caption = r'\N'.join(lines)
            ass += f"Dialogue: 1,{stamp(start-item['t'])},{stamp(end-item['t'])},Caption,,0,0,0,,{caption}\n"
        fingerprint = hashlib.sha256((image_sha + ass + str(duration) + sha(Path(__file__))).encode()).hexdigest()
        segment = cache / f'{index:03}.mp4'
        receipt = cache / f'{index:03}.json'
        if not (segment.exists() and receipt.exists() and json.loads(receipt.read_text())['fingerprint'] == fingerprint
                and abs(float(probe(segment)['format']['duration']) - duration) < .1):
            subtitle = cache / f'{index:03}.ass'
            subtitle.write_text(ass, encoding='utf-8-sig')
            temporary = cache / f'{index:03}.partial.mp4'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '12', '-i', str(image),
                 '-t', str(duration), '-vf', f'scale=1280:550:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:36,setsar=1,ass={subtitle.name}',
                 '-c:v', 'libx264', '-threads', '2', '-preset', 'ultrafast', '-crf', '20', '-pix_fmt', 'yuv420p', str(temporary)], cwd=cache, check=True)
            assert abs(float(probe(temporary)['format']['duration']) - duration) < .1
            temporary.replace(segment)
            receipt.write_text(json.dumps({'fingerprint': fingerprint}), encoding='utf-8')
        parts.append(segment)
        sources.append({'image': item['image'], 'sha256': image_sha, 'start': item['t'], 'end': item['end']})
        print(f"{lang} {index+1}/{len(preview['items'])}", flush=True)
    concat = cache / 'concat.txt'
    concat.write_text('\n'.join(f"file '{p.name}'" for p in parts), encoding='utf-8')
    audio = ROOT / preview['audio']
    temporary = HERE / f'animatic.{lang}.partial.mp4'
    output = HERE / f'animatic.{lang}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(concat),
         '-i', str(audio), '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy', '-t', str(preview['duration']),
         '-movflags', '+faststart', str(temporary)], check=True)
    info = probe(temporary)
    assert abs(float(info['format']['duration']) - preview['duration']) < .15
    assert {s['codec_type'] for s in info['streams']} == {'video', 'audio'}
    temporary.replace(output)
    result = {'language': lang, 'status': 'ready_for_listening_review', 'kind': '静帧有声故事板，非动态成片',
              'output': str(output.relative_to(ROOT)), 'sha256': sha(output), 'duration': float(info['format']['duration']),
              'shots': len(parts), 'preview_sha256': sha(source), 'audio_sha256': sha(audio), 'sources': sources}
    (HERE / f'animatic.{lang}.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(f"完成 {output}: {result['duration']}s", flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--lang', choices=['zh', 'en', 'both'], default='both')
    args = parser.parse_args()
    for language in (['zh', 'en'] if args.lang == 'both' else [args.lang]):
        build(language)
