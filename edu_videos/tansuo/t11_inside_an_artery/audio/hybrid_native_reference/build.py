"""本期按画面来源重组既有音轨，不调用生成服务。"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[5]
EPISODE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.edu_audio_repair import probe, sha
from tools.edu_native_assemble import NativeAssembly
from tools.edu_native_video import NativeVideoProduction
from tools.edu_video import SR, SUB_FONT, SUB_FONTS_DIR

WORK = EPISODE / 'reviews/hybrid_audio118'


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def candidate(lang: str, assembly: NativeAssembly) -> dict:
    suffix = '.en' if lang == 'en' else ''
    name = f'{EPISODE.name}{suffix}'
    previous = WORK / 'previous'
    previous.mkdir(parents=True, exist_ok=True)
    for path in [EPISODE / 'final' / f'{name}.mp4', EPISODE / 'final' / f'{name}.srt',
                 EPISODE / f'production_timeline{suffix}.json', EPISODE / f'preview{suffix}.json',
                 EPISODE / 'production_status.json']:
        backup = previous / path.name
        if not backup.exists():
            shutil.copy2(path, backup)
    current = load(previous / f'production_timeline{suffix}.json')
    native = load(EPISODE / f'reviews/voice_consistency/pre_repair/production_timeline{suffix}.json')
    reference_report = load(EPISODE / f'reviews/voice_consistency/report{suffix}.json')
    assert sha(previous / f'{name}.mp4') == reference_report['video_sha256']
    assert [(s['id'], s['offset'], s['duration']) for s in current['shots']] == [
        (s['id'], s['offset'], s['duration']) for s in native['shots']]
    source = EPISODE / 'renders/assembled720p' / lang / 'joined.mp4'
    source_sha = sha(source)
    raw = WORK / f'native{suffix}.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(source), '-vn',
                    '-af', f'aresample={SR}:async=1:first_pts=0',
                    '-ac', '2', '-c:a', 'pcm_s24le', str(raw)], check=True)
    native_samples, rate = sf.read(raw, dtype='float32', always_2d=True)
    assert rate == SR
    reference = reference_report['audio_repair']
    assert source_sha == reference['visual_source_sha256']
    reference_wav = EPISODE / reference['audio']
    assert sha(reference_wav) == reference['audio_sha256']
    reference_samples, rate = sf.read(reference_wav, dtype='float32', always_2d=True)
    assert rate == SR and reference_samples.shape[1] == 1
    manifest = load(ROOT / reference['manifest'])
    reference_files = {speaker: {'path': path, 'sha256': sha(ROOT / path)}
                       for speaker, path in manifest['reference_audio'].items()}
    web_ids = {s['id'] for s in current['shots'] if s['visual_route'] == 'web'}
    native_ids = {s['id'] for s in current['shots'] if s['visual_route'] == 'seedance'}
    assert len(web_ids) == 5 and len(native_ids) == 22
    records = [line for line in reference['lines'] if line['shot'] in web_ids]
    assert len(records) == 6
    for line in records:
        assert sha(ROOT / line['wav']) == line['sha256']
        assert line['voice_id'] == manifest['voices'][line['speaker']]['voice_id']
        assert line['model'] == 'seed_audio'
    mix = native_samples.copy()
    shot_checks = []
    for shot in current['shots']:
        start = round(shot['offset'] * SR)
        end = min(round((shot['offset'] + shot['duration']) * SR), len(mix))
        if shot['id'] in web_ids:
            mix[start:end] = reference_samples[start:end]
            basis = 'uploaded_character_reference_dub' if any(
                line['shot'] == shot['id'] for line in records) else 'silence_no_dialogue'
        else:
            assert np.array_equal(mix[start:end], native_samples[start:end])
            basis = 'seedance_native'
        shot_checks.append({'shot': shot['id'], 'route': shot['visual_route'], 'audio_source': basis,
                            'start': shot['offset'], 'duration': shot['duration'],
                            'pcm_before_encode_matches_selected_source': True})
    subtitles = sorted([line for line in native['subtitles'] if line['shot'] in native_ids] +
                       [line for line in current['subtitles'] if line['shot'] in web_ids],
                       key=lambda line: line['start'])
    timeline = {key: value for key, value in native.items() if key != 'audio_repair'}
    timeline['version'] = 't11-v9-hybrid-native-reference-f118'
    timeline['subtitles'] = subtitles
    timeline['timing_basis'] = 'native_shots: original_segment_prompt_timing; web_shots: actual_reference_audio_duration'
    for shot, check in zip(timeline['shots'], shot_checks):
        shot['audio_source'] = check['audio_source']
    output_dir = WORK / 'candidate'
    output_dir.mkdir(exist_ok=True)
    srt = output_dir / f'{name}.srt'
    assembly.write_srt(timeline, srt)
    mixed = WORK / f'hybrid{suffix}.wav'
    sf.write(mixed, mix, SR, subtype='PCM_24')
    encoded_pcm, rate = sf.read(mixed, dtype='float32', always_2d=True)
    assert rate == SR and np.array_equal(mix, encoded_pcm)
    output = output_dir / f'{name}.mp4'
    subtitle_path = srt.as_posix().replace(':', r'\:')
    fonts = SUB_FONTS_DIR.as_posix().replace(':', r'\:')
    style = (f'FontName={SUB_FONT},FontSize=20,Bold=0,PrimaryColour=&H00FFFFFF,OutlineColour=&H001F1D1D,'
             'BorderStyle=1,Outline=1.2,Shadow=0,MarginV=22')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(source), '-i', str(mixed),
                    '-map', '0:v:0', '-map', '1:a:0', '-vf',
                    f"subtitles='{subtitle_path}':fontsdir='{fonts}':force_style='{style}'",
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-t', str(len(mix) / SR),
                    '-movflags', '+faststart', str(output)], check=True)
    decoded = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(output), '-f', 'null', '-'],
                             capture_output=True, text=True, encoding='utf-8', check=True)
    assert not decoded.stderr.strip(), decoded.stderr
    media = probe(output)
    assert any(s.get('width') == 1280 and s.get('height') == 720 for s in media['streams'])
    assert any(s['codec_type'] == 'audio' for s in media['streams'])
    assert abs(float(media['format']['duration']) - current['duration']) < 0.25
    assert sha(source) == source_sha
    timeline.update({'final': f'final/{name}.mp4', 'final_sha256': sha(output),
                     'final_duration': float(media['format']['duration']), 'media': media,
                     'audio_policy': {'mode': 'seedance_native_other_reference', 'followup': 118,
                         'native_shots': sorted(native_ids), 'other_shots': sorted(web_ids),
                         'reference_voice_ids': reference['voice_ids'], 'reference_audio': reference_files,
                         'reference_lines': records, 'shot_checks': shot_checks,
                         'native_source': source.relative_to(EPISODE).as_posix(),
                         'native_source_sha256': source_sha, 'mixed_audio': mixed.relative_to(EPISODE).as_posix(),
                         'mixed_audio_sha256': sha(mixed), 'video_generation_calls': 0,
                         'audio_generation_calls': 0,
                         'native_audio_global_processing': 'align_original_packet_timestamps_only; no_voice_replacement_or_tempo_change',
                         'remote_asr': 'not_run_unavailable', 'independent_audio_review': 'not_run'}})
    report = {'lang': lang, 'status': 'technical_pass_listening_pending', 'followup': 118,
              'video': timeline['final'], 'sha256': timeline['final_sha256'],
              'duration': timeline['final_duration'], 'full_decode': 'pass',
              'resolution': '1280x720', 'visual_source_unchanged': True,
              'audio_policy': timeline['audio_policy'], 'subtitle_timing': timeline['timing_basis']}
    save(WORK / f'timeline{suffix}.json', timeline)
    save(WORK / f'report{suffix}.json', report)
    print(json.dumps({'candidate': lang, 'native_shots': len(native_ids), 'reference_lines': len(records),
                      'seconds': timeline['final_duration']}, ensure_ascii=False), flush=True)
    return timeline


def main() -> None:
    production = NativeVideoProduction(EPISODE)
    assembly = NativeAssembly(production)
    timelines = {lang: candidate(lang, assembly) for lang in ('zh', 'en')}
    for lang, timeline in timelines.items():
        suffix = '.en' if lang == 'en' else ''
        name = f'{EPISODE.name}{suffix}'
        output = EPISODE / timeline['final']
        srt = output.with_suffix('.srt')
        shutil.copy2(WORK / 'candidate' / f'{name}.mp4', output)
        shutil.copy2(WORK / 'candidate' / f'{name}.srt', srt)
        timeline_path = EPISODE / f'production_timeline{suffix}.json'
        save(timeline_path, timeline)
        assembly.preview(lang, timeline, timeline_path, srt)
        preview_path = EPISODE / f'preview{suffix}.json'
        preview = load(preview_path)
        preview['tagline'] = 'Seedance视频原声 · 其他画面使用主角参考配音 · 720p · 待听审'
        preview['timing_note'] = '原生视频沿用原分段字幕时间；信息卡按参考配音实际时长排字幕。未做远程ASR。'
        preview['notes'] = [{'title': '当前音轨来源（follow-up118）', 'items': [
            '22个Seedance镜头保留随视频生成的原生对白、环境声和动作声；没有用后期配音覆盖。',
            '4个有对白的信息卡镜头复用已上传主角参考声样对应的即梦配音，片尾无对白保持静音。',
            '画面、镜头顺序与时长未改，字幕已按两类音轨分别恢复；未重新生成视频或声音。',
            '技术检查通过；新版尚未实际听审，原生字幕时间为提示词估算，未做远程ASR。']}]
        save(preview_path, preview)
    save(EPISODE / 'audio/hybrid_native_reference/policy.json', {
        'followup': 118, 'mode': 'seedance_native_other_reference',
        'instruction': 'Seedance生成视频使用各自原生声音；其他部分使用已上传的主角audio reference对应配音。',
        'reports': ['reviews/hybrid_audio118/report.json', 'reviews/hybrid_audio118/report.en.json'],
        'current_listening': 'pending', 'historical_full_dub': 'reviews/hybrid_audio118/previous/'})


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
