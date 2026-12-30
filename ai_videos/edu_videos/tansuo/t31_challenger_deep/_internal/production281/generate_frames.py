from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / 'ai_videos/edu_videos/tansuo/t31_challenger_deep'
WORK = TOPIC / '_internal/production281'
REFERENCES = {
    'exterior': TOPIC / 'assets/concepts/submersible_exterior_v1.png',
    'cabin': TOPIC / 'assets/concepts/cabin_lin_kai_v1.png',
    'lin': ROOT / 'ai_videos/edu_videos/tansuo/_shared/cast/lin/portrait.png',
    'kai': ROOT / 'ai_videos/edu_videos/tansuo/_shared/cast/kai/portrait.png',
}


def generate(shot):
    key = shot['id']
    out = TOPIC / f'storyboard/keyframes/{key}_v1.png'
    record = WORK / f'frame_{key}.json'
    if out.is_file():
        return {'id': key, 'status': 'existing', 'sha256': hashlib.sha256(out.read_bytes()).hexdigest()}
    prompt_file = WORK / f'frame_{key}.txt'
    prompt_file.write_text(
        'Create ONE landscape 16:9 cinematic photorealistic science exploration production still. '
        'No collage, no split screen, no readable captions, logos or watermarks. '
        'All labels and numerical scales will be accurately composited later. '
        + shot['prompt'], encoding='utf-8')
    args = [sys.executable, '-X', 'utf8', str(ROOT / 'tools/codex_image.py'),
            '--out', str(out.relative_to(ROOT)), '--prompt-file', str(prompt_file.relative_to(ROOT)),
            '--timeout', '900']
    for ref in shot.get('refs', []):
        args.extend(['--ref', str(REFERENCES[ref].relative_to(ROOT))])
    result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
    data = {'id': key, 'returncode': result.returncode, 'stdout': result.stdout,
            'stderr': result.stderr, 'status': 'generated' if result.returncode == 0 and out.is_file() else 'failed'}
    if out.is_file():
        data.update(path=out.relative_to(ROOT).as_posix(), bytes=out.stat().st_size,
                    sha256=hashlib.sha256(out.read_bytes()).hexdigest())
    record.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    return data


def main():
    (TOPIC / 'storyboard/keyframes').mkdir(parents=True, exist_ok=True)
    shots = json.loads((WORK / 'visual_plan.json').read_text(encoding='utf-8'))['shots']
    selected = set(sys.argv[1:])
    shots = [s for s in shots if s['kind'] == 'generated' and (not selected or s['id'] in selected)]
    results = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(generate, shot) for shot in shots]
        for future in as_completed(futures):
            row = future.result()
            results.append(row)
            print(row['id'], row['status'], row.get('bytes', ''), flush=True)
    (WORK / 'frame_generation.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    return int(any(row['status'] == 'failed' for row in results))


if __name__ == '__main__':
    raise SystemExit(main())
