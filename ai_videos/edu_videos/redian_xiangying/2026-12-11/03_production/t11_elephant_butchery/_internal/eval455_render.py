"""Prepare locally; render only after the coordinator explicitly releases the gate.

Preparation performs no media rendering and no remote requests. It keeps the frozen
evaluation candidate immutable. Usage: python .../eval455_render.py --prepare
After explicit release only: python .../eval455_render.py --render
"""
from __future__ import annotations

import argparse
from difflib import SequenceMatcher
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import time
import unicodedata

import numpy as np

from PIL import Image, ImageDraw, ImageFont

FILM = Path(__file__).resolve().parents[1]
REPO = next(p for p in FILM.parents if (p / 'tools/production_checklist.py').is_file())
sys.path.insert(0, str(REPO))
from tools.production_checklist import VideoSubmissionGate

CANDIDATE = REPO / '.audit/adhoc_agents/2026-12-12/elephant-eval-correction/production_r1/tested_output'
WORK = FILM / '_internal/render_eval455_r1'
EXPORT = FILM / 'renders/exports/eval455_r1'
DRONE = REPO / 'ai_videos/edu_videos/redian_xiangying/2026-12-11/02_topic/t11_elephant_butchery/assets/source/01_bone_traces/Feary_AT2_Video_1.mp4'
CAPTION_SOURCE = FILM / 'production/caption_plan.zh.json'
PREVIEW_SOURCE = FILM / 'audio_preview.json'
ASR_SOURCE = FILM / '_internal/audio_qa/zh/v2/transcript.json'
FPS, WIDTH, HEIGHT = 24, 1080, 1920
FONT_PX, MAX_WIDTH, BOTTOM_MARGIN = 96, 820, 260
# MiSans hhea ascent/descent are 1044/-282 at 1000 units/em. libass
# normalizes nominal font height by their sum; Pillow's 96px is em based.
# 132.6% restores the actual em to the same 96px design without changing fonts.
ASS_METRIC_SCALE = 132.6
BG = '0x10272B'


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def dump(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def probe(path):
    cp = subprocess.run([shutil.which('ffprobe') or 'ffprobe', '-v', 'error',
                         '-show_format', '-show_streams', '-of', 'json', str(path)],
                        capture_output=True, text=True, encoding='utf-8', check=True)
    return json.loads(cp.stdout)


def lexical(ch):
    return unicodedata.category(ch)[0] in 'LN'


def normalized(s):
    return ''.join(ch for ch in s if lexical(ch))


def asr_characters(words):
    result = []
    for wi, word in enumerate(words):
        if word.get('type', 'word') != 'word':
            continue
        chars = [c for c in word.get('text', '') if lexical(c)]
        for j, char in enumerate(chars):
            start, end = float(word['start']), float(word['end'])
            # Only split a multi-character ASR token within that ASR token's bounds.
            result.append({'char': char, 't': start + (end-start)*j/len(chars),
                           'end': start + (end-start)*(j+1)/len(chars),
                           'asr_word_index': wi, 'asr_word': word['text']})
    return result


def compare_approved_episode_audio(master_path, episodes, audio_cues):
    """Decode to memory for sample comparison; no audio/media file is generated."""
    def decode(path):
        argv = [shutil.which('ffmpeg') or 'ffmpeg', '-v', 'error', '-i', str(path),
                '-vn', '-ac', '1', '-ar', '48000', '-f', 'f32le', 'pipe:1']
        cp = subprocess.run(argv, capture_output=True, check=True)
        return np.frombuffer(cp.stdout, dtype='<f4'), argv
    master, command = decode(master_path)
    report = {'scope': 'local in-memory decoded waveform correspondence only; no ASR or listening verdict',
              'sample_rate': 48000, 'master_sha256': digest(master_path),
              'decode_argv': [command], 'episodes': []}
    for name, file, start, duration in episodes:
        samples, command = decode(file); report['decode_argv'].append(command)
        speech = []
        for cue in audio_cues:
            if not start <= cue['t'] < start+duration: continue
            a = round((cue['t']-start)*48000); b = round((cue['end']-start)*48000)
            ensure(0 <= a < b <= len(samples), 'Approved speech falls outside episode audio')
            observed = samples[a:b:12].astype(float)
            same = master[round(start*48000)+a:round(start*48000)+b:12].astype(float)
            ensure(len(same) == len(observed), 'Episode/master sample span mismatch')
            denom = np.linalg.norm(same)*np.linalg.norm(observed)
            ensure(denom > 0, 'Unexpected silent approved speech span')
            correlation = float(np.dot(same, observed)/denom)
            ensure(correlation >= .995, f'Approved episode differs from master speech at {cue["t"]}: {correlation}')
            speech.append({'approved_t': cue['t'], 'approved_end': cue['end'],
                           'episode_t': cue['t']-start, 'episode_end': cue['end']-start,
                           'zero_offset_waveform_correlation': correlation})
        report['episodes'].append({'id': name, 'path': str(file), 'sha256': digest(file),
                                   'start_in_master': start, 'duration_requested': duration,
                                   'decoded_samples': len(samples), 'speech_spans': speech})
    ensure(audio_cues[6]['end'] <= 34 <= audio_cues[7]['t'], 'Chapter boundary intersects approved spoken sentence')
    report['chapter_boundary_speech_intersection'] = False
    return report


def align_sentence(expected, actual, low, high):
    """Map expected characters to independent ASR timestamps, never call ASR."""
    exp = normalized(expected)
    actual = [a for a in actual if a['t'] >= low - .15 and a['t'] < high + .15]
    observed = ''.join(a['char'] for a in actual)
    matcher = SequenceMatcher(None, exp, observed, autojunk=False)
    mapped = [None] * len(exp)
    operations = []
    for tag, i, j, a, b in matcher.get_opcodes():
        operations.append({'operation': tag, 'expected': exp[i:j], 'actual': observed[a:b],
                           'expected_range': [i, j], 'actual_range': [a, b]})
        if tag == 'equal':
            for ei, ai in zip(range(i, j), range(a, b)):
                mapped[ei] = dict(actual[ai], expected_char=exp[ei], mapping='exact')
        elif tag == 'replace' and j-i == b-a:
            for ei, ai in zip(range(i, j), range(a, b)):
                mapped[ei] = dict(actual[ai], expected_char=exp[ei], mapping='ASR_substitution')
    # Only unmatched local spans are interpolated from surrounding actual ASR anchors.
    for tag, i, j, a, b in matcher.get_opcodes():
        if tag in ('equal', 'insert') or all(mapped[k] is not None for k in range(i, j)):
            continue
        if a < b:
            left, right = actual[a]['t'], actual[b-1]['end']
        else:
            left = actual[a-1]['end'] if a else low
            right = actual[a]['t'] if a < len(actual) else high
        left, right = max(low, left), min(high, max(left, right))
        for k in range(i, j):
            mapped[k] = {'char': None, 'expected_char': exp[k],
                         't': left+(right-left)*(k-i)/(j-i),
                         'end': left+(right-left)*(k-i+1)/(j-i),
                         'mapping': 'local_unmatched_span_interpolation',
                         'asr_word_index': None}
    ensure(all(x is not None for x in mapped), 'ASR alignment contains unmapped characters')
    exact = sum(x['mapping'] == 'exact' for x in mapped)
    ensure(exact/max(1, len(exp)) >= .90, 'ASR exact character coverage below 90%; stop for inspection')
    for a in mapped:
        a['t'] = max(low, min(high, a['t']))
        a['end'] = max(a['t'], min(high, a['end']))
    return mapped, {'expected_normalized': exp, 'actual_normalized': observed,
                    'exact_coverage': exact/max(1, len(exp)), 'operations': operations}


def validate_block(block, font, drawer):
    rows = block.split('\n')
    ensure(1 <= len(rows) <= 2, f'Too many subtitle rows: {block!r}')
    ensure(all(normalized(row) for row in rows), f'Empty or punctuation-only subtitle row: {block!r}')
    ensure(all(drawer.textlength(row, font=font) <= MAX_WIDTH for row in rows),
           f'Subtitle exceeds {MAX_WIDTH}px at {FONT_PX}px: {block!r}')
    ensure(not any(row[0] in '，。！？；：、）》】」』' for row in rows),
           f'Closing punctuation starts a subtitle row: {block!r}')
    return rows


def srt_time(t):
    ms = round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'


def ass_time(t):
    cs = round(t*100)
    return f'{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}'


def write_subtitles(cues, suffix, offset=0.0, duration=71.0):
    selected = [dict(c, t=max(0.0, c['t']-offset), end=min(duration, c['end']-offset))
                for c in cues if offset <= c['t'] < offset+duration]
    stem = WORK / f'captions.{suffix}.zh'
    dump(str(stem)+'.json', {'font_px': FONT_PX, 'max_width_px': MAX_WIDTH,
                           'bottom_margin_px': BOTTOM_MARGIN, 'offset': offset,
                           'ASS_nominal_font_size': 96, 'ASS_scale_percent': ASS_METRIC_SCALE,
                           'font_metric_conversion': 'MiSans hhea 1044 + 282 / units-per-em 1000 = 1.326; converts libass normalized nominal96 to design em96',
                           'row_anchor_step_px': 112,
                           'duration': duration, 'cues': selected})
    Path(str(stem)+'.srt').write_text('\n\n'.join(
        f'{i+1}\n{srt_time(c["t"])} --> {srt_time(c["end"])}\n{c["text"]}'
        for i, c in enumerate(selected))+'\n', encoding='utf-8')
    header = '''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Dialogue,MiSans,96,&H00E7F7FF,&H00E7F7FF,&H002B2710,&H002B2710,-1,0,0,0,100,100,0,0,3,4,0,2,130,130,260,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
    events = []
    for c in selected:
        rows = c['text'].split('\n')
        for ri, row in enumerate(rows):
            safe = row.replace('\\', '\\\\').replace('{', r'\{').replace('}', r'\}')
            anchor_y = 1660-112*(len(rows)-1-ri)
            events.append(f'Dialogue: 0,{ass_time(c["t"])},{ass_time(c["end"])},Dialogue,,0,0,0,,{{\\q2\\an2\\fscx{ASS_METRIC_SCALE}\\fscy{ASS_METRIC_SCALE}\\pos(540,{anchor_y})}}{safe}')
    Path(str(stem)+'.ass').write_text(header+'\n'.join(events)+'\n', encoding='utf-8-sig')


def prepare():
    WORK.mkdir(parents=True, exist_ok=True)
    ensure((CANDIDATE/'FROZEN.json').is_file(), 'Candidate is not frozen')
    frozen = load(CANDIDATE/'FROZEN.json')
    for entry in frozen['files']:
        file = Path(entry['path'])
        ensure(file.resolve().is_relative_to(CANDIDATE.resolve()), 'Frozen path escaped candidate')
        ensure(digest(file) == entry['sha256'], f'Frozen candidate changed: {file}')
    preview = load(CANDIDATE/'preview.json')
    composition = {x['shot']: x for x in load(CANDIDATE/'composition.json')}
    audio_preview = load(PREVIEW_SOURCE)
    source_plan = load(CAPTION_SOURCE)
    plan = dict(source_plan['cues'])
    plan['l02'] = ['十二月九日', '《自然》的\n新研究，', '分析了埃塞俄比亚', '象骨旁的\n数百件石器。']
    audio = REPO / audio_preview['audio']
    episodes = [('s1', audio.parent/'ep01.m4a', 0, 34), ('s2', audio.parent/'ep02.m4a', 34, 37)]
    transcript = load(ASR_SOURCE)
    ensure(digest(audio) == transcript['source_sha256'], 'Remote ASR is not bound to current approved audio bytes')
    words = asr_characters(transcript['actual_transcription']['words'])
    font_source = Path(composition['V01']['layers_in_paint_order'][0]['kwargs']['font']['path'])
    # The first operation carries the regular MiSans path; candidate bold lives beside it.
    bold_source = font_source.parent / 'MiSans-Bold.ttf'
    font = ImageFont.truetype(str(bold_source), FONT_PX)
    ensure(font.getname()[0] == 'MiSans', f'Unexpected font family: {font.getname()}')
    drawer = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    ensure(len(preview) == len(audio_preview['cues']) == 13, 'Expected 13 shots and approved audio lines')
    all_cues, alignment, timeline = [], [], []
    for shot, audio_cue in zip(preview, audio_preview['cues']):
        key = shot['shot']; lid = 'l'+key[1:]
        expected = audio_cue['text']
        blocks = plan[lid]
        ensure(''.join(blocks).replace('\n', '') == expected, f'Manual blocks alter approved text: {lid}')
        mapped, record = align_sentence(expected, words, audio_cue['t'], audio_cue['end'])
        record.update(shot=key, line_id=lid, characters=mapped)
        alignment.append(record)
        offset, group = 0, []
        for bi, block in enumerate(blocks):
            rows = validate_block(block, font, drawer)
            count = len(normalized(block)); local = mapped[offset:offset+count]; offset += count
            ensure(local, f'No lexical characters in cue: {lid}/{bi}')
            first, last = local[0]['t'], max(x['end'] for x in local)
            start_frame = max(round(shot['t']*FPS), math.floor(first*FPS))
            end_frame = min(round(shot['end']*FPS), math.ceil(min(audio_cue['end'], last+.12)*FPS))
            ensure(end_frame > start_frame, f'No positive duration for {lid}/{bi}')
            group.append({'shot': key, 'line_id': lid, 'block': bi, 'text': block,
                          'rows': rows, 't': start_frame/FPS, 'end': end_frame/FPS,
                          'start_frame': start_frame, 'end_frame': end_frame,
                          'observed_first_character_t': first, 'observed_last_character_end': last,
                          'mapping_counts': {kind: sum(a['mapping'] == kind for a in local)
                                             for kind in sorted(set(a['mapping'] for a in local))}})
        for i in range(len(group)-1):
            group[i]['end_frame'] = min(group[i]['end_frame'], group[i+1]['start_frame'])
            group[i]['end'] = group[i]['end_frame']/FPS
            ensure(group[i]['end'] > group[i]['t'], 'Caption overlap collapse')
        all_cues.extend(group)
        clean = CANDIDATE/'clean_frames'/f'{key}.png'
        ensure(Image.open(clean).size == (WIDTH, HEIGHT), f'Bad clean frame: {key}')
        ensure(shot['t']*FPS == round(shot['t']*FPS) and shot['end']*FPS == round(shot['end']*FPS), 'Non-frame-exact shot')
        imageops = [x for x in composition[key]['layers_in_paint_order'] if x['operation'] == 'image']
        timeline.append({'shot': key, 'line_id': lid, 'scene': shot['scene'], 't': shot['t'],
                         'end': shot['end'], 'frames': round((shot['end']-shot['t'])*FPS),
                         'clean_frame': str(clean), 'clean_sha256': digest(clean),
                         'source_image_operations': imageops,
                         'motion': 'source drone overlay from 5 seconds; fixed labels' if key == 'V02' else 'stable evidence or principle diagram; no camera movement',
                         'speech_actual_t': audio_cue['t'], 'speech_actual_end': audio_cue['end']})
    def speech_frame(lid, phrase):
        record = next(x for x in alignment if x['line_id'] == lid)
        at = record['expected_normalized'].index(normalized(phrase))
        return round(record['characters'][at]['t']*FPS)
    for shot in timeline:
        if shot['shot'] == 'V03':
            flake = speech_frame('l03', '敲下来的石片')
            edge = speech_frame('l03', '锋利的边缘')
            shot['motion'] = {'identity': '原理示意；仅顺序揭示原候选的石片及原有橙色刃缘；无位移或古人动作',
                              'stages': [{'state': 'core_only', 't': shot['t'], 'end': flake/FPS},
                                         {'state': 'flake_neutral_edge', 't': flake/FPS, 'end': edge/FPS},
                                         {'state': 'original_orange_edge', 't': edge/FPS, 'end': shot['end']}],
                              'ASR_phrases': ['敲下来的石片', '锋利的边缘']}
        elif shot['shot'] == 'V05':
            edge = speech_frame('l05', '刃口')
            shot['motion'] = {'identity': '原理示意；石片固定，仅按“刃口”口播显现原有橙色刃缘',
                              'stages': [{'state': 'flake_neutral_edge', 't': shot['t'], 'end': edge/FPS},
                                         {'state': 'original_orange_edge', 't': edge/FPS, 'end': shot['end']}],
                              'ASR_phrases': ['刃口']}
    ensure(timeline[0]['t'] == 0 and timeline[-1]['end'] == 71, 'Fixed master duration changed')
    for i in range(len(timeline)-1): ensure(timeline[i]['end'] == timeline[i+1]['t'], 'Timeline gap')
    dump(WORK/'caption_plan.zh.json', {'source': str(CAPTION_SOURCE), 'source_sha256': digest(CAPTION_SOURCE),
                                      'changes': ['l02 reblocked to retain complete date / title / new-study / analysis phrases'],
                                      'cues': plan, 'verbatim_preserved': True})
    dump(WORK/'alignment.zh.json', {'method': 'SequenceMatcher expected Chinese to independent remote ASR character times; punctuation ignored only for alignment',
                                   'ASR_source': str(ASR_SOURCE), 'ASR_sha256': digest(ASR_SOURCE),
                                   'expected_text_never_submitted_to_ASR': True, 'lines': alignment})
    for suffix, off, dur in [('master', 0, 71), ('s1', 0, 34), ('s2', 34, 37)]:
        write_subtitles(all_cues, suffix, off, dur)
    dump(WORK/'timeline.json', {'fps': FPS, 'canvas': [WIDTH, HEIGHT], 'duration': 71,
                              'episodes': [{'id': 's1', 't': 0, 'end': 34}, {'id': 's2', 't': 34, 'end': 71}],
                              'shots': timeline, 'audio_source': str(audio), 'audio_sha256': digest(audio),
                              'motion_policy': 'V02 replaces its exact image rectangle with source drone video. Evidence and arrows remain registered. V03/V05 reveal only existing principle-diagram layers at recorded ASR-bound times; no geometry moves.'})
    audio_probe, drone_probe = probe(audio), probe(DRONE)
    ensure(float(drone_probe['format']['duration']) >= 11, 'Drone source shorter than requested 5-11 second excerpt')
    dump(WORK/'source_ffprobe.json', {'approved_audio': audio_probe, 'source_drone': drone_probe,
                                    'approved_episodes': {name: probe(file) for name, file, _, _ in episodes}})
    audio_integrity = compare_approved_episode_audio(audio, episodes, audio_preview['cues'])
    dump(WORK/'audio_integrity.json', audio_integrity)
    fonts = WORK/'fonts'; fonts.mkdir(exist_ok=True)
    for f in [font_source, bold_source]:
        if not (fonts/f.name).exists() or digest(fonts/f.name) != digest(f): shutil.copyfile(f, fonts/f.name)
    inputs = [Path(__file__), CANDIDATE/'FROZEN.json', CANDIDATE/'preview.json',
              CANDIDATE/'composition.json', CAPTION_SOURCE, PREVIEW_SOURCE, ASR_SOURCE, audio, DRONE,
              font_source, bold_source]+[episode[1] for episode in episodes]
    manifest = {'state': 'prepared_no_media_rendering', 'actual_render_started': False,
                'font': font.getname(), 'caption_blocks': len(all_cues),
                'inputs': [{'path': str(f), 'sha256': digest(f)} for f in inputs],
                'checks': {'candidate_frozen_hashes': True, 'source_ASR_audio_SHA': True,
                           'caption_exact_characters': True, 'caption_width_96px': True,
                           'max_two_rows': True, 'no_punctuation_only_rows': True,
                           'source_dimensions_and_duration_probed': True},
                'limitations': ['This preparation is structural validation, not a rendered subtitle review or audio listening verdict.',
                                'Approved AAC source container is 71.100 seconds; fixed visual timeline ends at 71.000. Master stream-copy mux stops at that timeline; AAC packets may cause sub-frame container tolerance.',
                                'Episode audio uses the existing approved ep01.m4a / ep02.m4a AAC packets. No new voice, music, effects, gain or speed transformation.',
                                'Locally unmatched expected/ASR character spans use surrounding ASR anchors and are listed in alignment.zh.json.',
                                'V03/V05 reveal existing stone/edge layers at recorded ASR times. Geometry, labels and sources stay fixed; no simulated ancient action or new factual visual detail.'],
                'pending': ['coordinator explicit evaluation/gate release', 'VideoSubmissionGate.require(FILM)',
                            'actual FFmpeg render', 'rendered subtitle/visual/audio-sync review', 'ffprobe output validation']}
    dump(WORK/'prepare_manifest.json', manifest)
    return {'timeline': timeline, 'cues': all_cues, 'audio': audio, 'fonts': fonts, 'episodes': episodes,
            'regular_font': font_source, 'composition': composition}


def principle_stage_frames(shot, composition):
    """Reuse the exact existing geometry; reveal layers without moving pixels."""
    key = shot['shot']
    ops = composition['layers_in_paint_order']
    if key == 'V03':
        body = next(x for x in ops if x['operation'] == 'polygon' and x['args'][0][0] == [650, 460])
        edge = next(x for x in ops if x['operation'] == 'line' and x['args'][0][0] == [910, 570])
    else:
        body = next(x for x in ops if x['operation'] == 'polygon' and x['args'][0][0] == [230, 475])
        edge = next(x for x in ops if x['operation'] == 'line' and x['args'][0][0] == [930, 815])
    original = Image.open(shot['clean_frame']).convert('RGB')
    neutral = original.copy(); pen = ImageDraw.Draw(neutral)
    # Erase the old edge stroke, then restore the original body polygon unchanged.
    pen.line([tuple(p) for p in edge['args'][0]], fill='#10272B', width=17)
    pen.polygon([tuple(p) for p in body['args'][0]], fill=body['kwargs']['fill'])
    # Restore original fracture lines and annotation pointers, excluding the one
    # edge highlight being revealed. All points are copied from candidate layers.
    for op in ops[ops.index(body)+1:]:
        if op is edge or op['operation'] not in ['line', 'polygon']: continue
        kwargs = dict(op['kwargs'])
        getattr(pen, op['operation'])([tuple(p) for p in op['args'][0]], **kwargs)
    stages = []
    for state in shot['motion']['stages']:
        image = original if state['state'] == 'original_orange_edge' else neutral
        if state['state'] == 'core_only':
            image = neutral.copy(); pen = ImageDraw.Draw(image)
            pen.rectangle((575, 430, 945, 855), fill='#10272B')
            # The existing blade pointer is hidden with the absent blade, while
            # the separate labels, explanation, title and source remain intact.
            pen.line([(775, 1028), (851, 817)], fill='#10272B', width=25)
        path = WORK/'stages'/f'{key}.{state["state"]}.png'
        path.parent.mkdir(exist_ok=True); image.save(path)
        stages.append({'path': str(path), 'sha256': digest(path), **state})
    return stages


def ffmpeg_log(args, name):
    log = WORK/'logs'/f'{name}.{time.time_ns()}.log'; log.parent.mkdir(exist_ok=True)
    record = {'name': name, 'argv': args, 'started_unix': time.time()}
    print('START '+name, flush=True)
    with log.open('w', encoding='utf-8') as output:
        output.write(json.dumps(record, ensure_ascii=False)+'\n'); output.flush()
        cp = subprocess.run(args, cwd=WORK, stdout=output, stderr=subprocess.STDOUT)
    record.update(returncode=cp.returncode, ended_unix=time.time(), log=str(log), log_sha256=digest(log))
    with (WORK/'render_commands.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps(record, ensure_ascii=False)+'\n')
    ensure(cp.returncode == 0, f'FFmpeg failed; inspect {log}')
    print('DONE '+name, flush=True)


def audio_packets(path):
    argv = [shutil.which('ffprobe') or 'ffprobe', '-v', 'error', '-select_streams', 'a:0',
            '-show_packets', '-show_entries', 'packet=pts_time,duration_time,data_hash',
            '-show_data_hash', 'sha256', '-of', 'json', str(path)]
    return json.loads(subprocess.run(argv, capture_output=True, text=True, check=True).stdout)['packets']


def check_audio_payload(source, output, duration, last_spoken):
    expected, actual = audio_packets(source), audio_packets(output)
    a, b = [x['data_hash'] for x in expected], [x['data_hash'] for x in actual]
    ensure(b and b == a[:len(b)], f'AAC payload was altered, dropped internally or repeated: {output}')
    dropped = expected[len(b):]
    ensure(not dropped or float(dropped[0]['pts_time']) >= duration-.025,
           f'AAC packets dropped before the intended end: {output}')
    covered = float(actual[-1]['pts_time'])+float(actual[-1].get('duration_time', 0))
    ensure(covered >= last_spoken, f'Approved final speech not covered: {output}')
    return {'source': str(source), 'source_sha256': digest(source), 'output': str(output),
            'source_packets': len(a), 'output_packets': len(b), 'source_prefix_payload_exact': True,
            'first_dropped_source_packet_t': dropped[0]['pts_time'] if dropped else None,
            'last_packet_end': covered, 'last_approved_speech_end': last_spoken,
            'packet_payload_sequence_sha256': hashlib.sha256('\n'.join(b).encode()).hexdigest()}


def observe_motion(timeline):
    """Measure actual encoded transition frames, including expression rounding."""
    report = []
    for shot in timeline:
        if shot['shot'] not in ['V03', 'V05']: continue
        transitions = [(1, (700, 600), 'body'), (2, (900, 620), 'orange')] if shot['shot'] == 'V03' else [(1, (870, 909), 'orange')]
        observed = [dict(s) for s in shot['motion']['stages']]
        samples = []
        for si, (x, y), kind in transitions:
            planned = round((observed[si]['t']-shot['t'])*FPS)
            frames = list(range(max(0, planned-1), planned+3))
            expr = '+'.join(f'eq(n\\,{n})' for n in frames)
            argv = [shutil.which('ffmpeg') or 'ffmpeg', '-v', 'error', '-i', str(WORK/'shots'/f'{shot["shot"]}.mp4'),
                    '-vf', 'select='+expr, '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', 'pipe:1']
            raw = subprocess.run(argv, capture_output=True, check=True).stdout
            images = np.frombuffer(raw, dtype=np.uint8).reshape((-1, HEIGHT, WIDTH, 3))
            ensure(len(images) == len(frames), 'Motion diagnostic decode incomplete')
            pixels = [image[y, x].tolist() for image in images]
            active = [rgb[0] > 100 if kind == 'body' else rgb[0] > 200 and rgb[1] > 100 and rgb[2] < 140 for rgb in pixels]
            ensure(not active[0] and any(active), 'No encoded reveal transition found near planned time')
            onset = frames[active.index(True)]
            actual = shot['t']+onset/FPS
            observed[si]['t'] = actual; observed[si-1]['end'] = actual
            samples.append({'state': observed[si]['state'], 'frames': frames, 'sample_pixel': [x, y],
                            'decoded_RGB': pixels, 'actual_local_frame': onset, 'actual_global_t': actual})
        shot['motion']['stages_planned'] = shot['motion']['stages']
        shot['motion']['stages'] = observed
        shot['motion']['timing_basis'] = 'Actual encoded reveal frames measured from decoded pixels; one-frame expression rounding is included.'
        report.append({'shot': shot['shot'], 'measurements': samples, 'actual_stages': observed})
    return report


def validate_video(path, expected_duration):
    meta = probe(path)
    video = next(s for s in meta['streams'] if s['codec_type'] == 'video')
    ensure((video['width'], video['height']) == (WIDTH, HEIGHT), f'Export size changed: {path}')
    ensure(video['r_frame_rate'] == '24/1', f'Export fps changed: {path}')
    ensure(abs(float(video['duration'])-expected_duration) <= 1/FPS+.001, f'Video duration mismatch: {path}')
    ensure(int(video['nb_frames']) == round(expected_duration*FPS), f'Video frame count mismatch: {path}')
    ensure(abs(float(meta['format']['duration'])-expected_duration) <= .001,
           f'Container duration differs from exact timeline: {path}')
    ensure(any(s['codec_type'] == 'audio' for s in meta['streams']), f'Missing approved audio: {path}')
    return meta


def render(reuse_shots=False):
    # Must precede every actual rendering path. No --force or bypass option exists.
    VideoSubmissionGate.require(FILM)
    data = prepare()
    ensure(not any(EXPORT.glob('*.mp4')), 'Export already contains MP4s; do not overwrite completed outputs')
    EXPORT.mkdir(parents=True, exist_ok=True)
    (WORK/'shots').mkdir(exist_ok=True)
    dump(WORK/'render_started.json', {'gate': 'VideoSubmissionGate.require(FILM) returned successfully',
                                     'target': str(FILM), 'at_unix': time.time()})
    ff = shutil.which('ffmpeg') or 'ffmpeg'
    common = [ff, '-hide_banner', '-nostdin', '-n', '-filter_complex_threads', '1']
    encoded = []
    reuse = load(WORK/'font_repair_reuse.json') if reuse_shots else None
    for shot in data['timeline']:
        key, duration = shot['shot'], shot['end']-shot['t']
        out = WORK/'shots'/f'{key}.mp4'
        if reuse_shots:
            previous = reuse['shots'][key]
            ensure(previous['motion'] == shot['motion'] and previous['clean_sha256'] == shot['clean_sha256'],
                   'Reuse would change a visual or motion source')
            ensure(digest(out) == previous['encoded_sha256'], 'Encoded shot changed before reuse')
            video = next(s for s in probe(out)['streams'] if s['codec_type'] == 'video')
            ensure(int(video['nb_frames']) == shot['frames'], 'Reused shot frame count mismatch')
            print('REUSE '+key, flush=True); encoded.append(out); continue
        ensure(not out.exists(), f'Shot output already exists; inspect prior run before cleanup: {out}')
        base_frame = shot['clean_frame']
        if key == 'V02':
            # Correct only the media identity when the still becomes a source clip.
            # The fixed title, date, source credit and all image geometry stay fixed.
            stage = WORK/'V02.movie_base.png'
            still = Image.open(base_frame).convert('RGB')
            pen = ImageDraw.Draw(still)
            pen.rectangle((60,245,1040,305), fill='#10272B')
            pen.text((64,250), '现代遗址航拍 · 来源视频片段',
                     font=ImageFont.truetype(str(data['regular_font']), 30), fill='#F6B85C')
            still.save(stage); base_frame = str(stage)
        stages = None
        if key in ['V03', 'V05']:
            stages = principle_stage_frames(shot, data['composition'][key])
            base_frame = stages[0]['path']
        args = common+['-loop', '1', '-framerate', str(FPS), '-i', base_frame]
        if stages:
            for stage in stages[1:]: args += ['-loop', '1', '-framerate', str(FPS), '-i', stage['path']]
            chain, previous = [], '0:v'
            for i, stage in enumerate(stages[1:], 1):
                now = f's{i}'
                onset = stage['t']-shot['t']
                chain.append(f'[{previous}][{i}:v]overlay=0:0:enable=gte(t\\,{onset:.9f})[{now}]')
                previous = now
            chain.append(f'[{previous}]format=yuv420p,setsar=1[v]')
            args += ['-filter_complex', ';'.join(chain), '-map', '[v]']
            dump(WORK/'stages'/f'{key}.json', {'shot': key, 'stages': stages})
        elif key == 'V02':
            op = next(x for x in shot['source_image_operations'] if x['source_id'] == 'M06')
            x, y, w, h = op['placement_px']
            args += ['-ss', '5', '-i', str(DRONE)]
            filt = (f'[0:v]fps={FPS},setsar=1[base];'
                    f'[1:v]trim=duration={duration},setpts=PTS-STARTPTS,fps={FPS},'
                    f'scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,'
                    f'pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color={BG},setsar=1[drone];'
                    f'[base][drone]overlay=x={x}:y={y}:shortest=1,format=yuv420p[v]')
            args += ['-filter_complex', filt, '-map', '[v]']
        else:
            args += ['-vf', f'fps={FPS},setsar=1,format=yuv420p']
        args += ['-an', '-frames:v', str(shot['frames']), '-c:v', 'libx264', '-threads', '2', '-preset', 'medium',
                 '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-g', '48', '-movflags', '+faststart', str(out)]
        ffmpeg_log(args, 'shot_'+key)
        encoded.append(out)
    listing = WORK/'shots.ffconcat'
    listing.write_text('ffconcat version 1.0\n'+'\n'.join(f"file 'shots/{x.name}'" for x in encoded)+'\n', encoding='utf-8')
    joined = WORK/'master.silent.mp4'
    if reuse_shots:
        ensure(digest(joined) == reuse['silent_master_sha256'], 'Reused silent master changed')
    else:
        ffmpeg_log(common+['-f', 'concat', '-safe', '0', '-i', str(listing), '-map', '0:v:0',
                           '-c:v', 'copy', '-an', str(joined)], 'concat')
    # Relative filter filenames avoid Windows drive-colon escaping in libass.
    master = EXPORT/'elephant.zh.master.71s.mp4'
    ffmpeg_log(common+['-i', str(joined), '-i', str(data['audio']),
                       '-vf', "ass=filename='captions.master.zh.ass':fontsdir='fonts'",
                       '-map', '0:v:0', '-map', '1:a:0', '-t', '71',
                       '-c:v', 'libx264', '-threads', '2', '-preset', 'medium', '-crf', '18',
                       '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'copy',
                       '-bsf:a', 'setts=duration=min(DURATION\\,max(0\\,71/TB-PTS))',
                       '-movflags', '+faststart', str(master)], 'master_subtitles_mux')
    outputs = [(master, 71)]
    for suffix, episode_audio, start, duration in data['episodes']:
        out = EXPORT/f'elephant.zh.{suffix}.{duration}s.mp4'
        # Existing episode AAC packets avoid a fresh master cut and encoder priming.
        ffmpeg_log(common+['-ss', str(start), '-i', str(master), '-i', str(episode_audio),
                           '-map', '0:v:0', '-map', '1:a:0', '-t', str(duration),
                           '-frames:v', str(duration*FPS), '-c:v', 'libx264', '-threads', '2', '-preset', 'medium', '-crf', '18',
                           '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'copy',
                           '-movflags', '+faststart', str(out)], 'episode_'+suffix)
        outputs.append((out, duration))
    probes = {p.name: validate_video(p, dur) for p, dur in outputs}
    dump(EXPORT/'ffprobe.json', probes)
    payloads = [check_audio_payload(data['audio'], master, 71, 70.75)]
    for (out, duration), (name, source, start, _) in zip(outputs[1:], data['episodes']):
        end = max(s['speech_actual_end']-start for s in data['timeline'] if s['scene'] == name)
        payloads.append(check_audio_payload(source, out, duration, end))
    dump(EXPORT/'audio_payload_verification.json', payloads)
    for out, _ in outputs:
        ffmpeg_log([ff, '-hide_banner', '-nostdin', '-v', 'error', '-i', str(out),
                    '-map', '0:v:0', '-map', '0:a:0', '-f', 'null', '-'], 'full_decode_'+out.stem)
    for pattern in ['captions.*.zh.json', 'captions.*.zh.srt', 'captions.*.zh.ass', 'timeline.json', 'alignment.zh.json', 'audio_integrity.json', 'source_ffprobe.json', 'prepare_manifest.json', 'render_commands.jsonl']:
        for source in WORK.glob(pattern): shutil.copyfile(source, EXPORT/source.name)
    exported_timeline = load(EXPORT/'timeline.json')
    observations = observe_motion(exported_timeline['shots'])
    dump(EXPORT/'timeline.json', exported_timeline)
    dump(EXPORT/'motion_observed.json', observations)
    manifest = {'state': 'rendered_pending_independent_review', 'fps': FPS,
                'approved_audio': str(data['audio']), 'approved_audio_sha256': digest(data['audio']),
                'approved_episode_audio': [{'id': name, 'path': str(path), 'sha256': digest(path)} for name, path, _, _ in data['episodes']],
                'review': 'No visual, listening, sync or independent pass is asserted by this script.',
                'outputs': [{'path': str(p), 'sha256': digest(p), 'bytes': p.stat().st_size,
                             'duration_requested': dur} for p, dur in outputs],
                'sidecars': [{'path': str(p), 'sha256': digest(p)} for p in sorted(EXPORT.iterdir()) if p.is_file() and p.suffix != '.mp4']}
    dump(EXPORT/'render_manifest.json', manifest)
    # Recheck the immutable candidate after all rendering; it is never opened for write.
    for entry in load(CANDIDATE/'FROZEN.json')['files']:
        ensure(digest(entry['path']) == entry['sha256'], 'Frozen candidate changed during rendering')
    print(json.dumps({'status': 'rendered_pending_review', 'export': str(EXPORT)}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--prepare', action='store_true', help='Read-only media inspection and subtitle preparation; no rendering')
    mode.add_argument('--render', action='store_true', help='Only after explicit coordinator release; invokes hard video gate first')
    parser.add_argument('--reuse-shots', action='store_true', help='Font repair only: verify prior visual hashes and reuse fixed, already-rendered evidence shots')
    args = parser.parse_args()
    if args.render:
        render(args.reuse_shots)
    else:
        prepare()
        print(json.dumps({'status': 'prepared_no_media_rendering', 'work': str(WORK),
                          'render': 'pending explicit coordinator notice and VideoSubmissionGate'}, ensure_ascii=False))


if __name__ == '__main__':
    main()
