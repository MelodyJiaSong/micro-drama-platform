import hashlib
import json
from pathlib import Path

from segment_timing import audio_pieces

SB = Path(__file__).resolve().parent
TOPIC = SB.parent
ROOT = TOPIC.parents[3]
REVIEW_VOICE_IDS = {'lin': 'Xb7hH8MSUJpSbSDYk0k2', 'kai': 'IKne3meq5aSn9XLyUdCD'}
REMOTE_VOICE_IDS = {
    'lin': '7595863924013011498',
    'kai': '7597005173025673755',
}


def rel(path):
    return path.relative_to(ROOT).as_posix()


def unique_paths(paths):
    result = []
    for path in paths:
        if path and path.is_file() and path not in result:
            result.append(path)
    return result


def build_visual_prompts(plan, direction):
    prompts = {}
    manifest = []
    native_manifest = []
    timelines = {}
    takes = {}
    for lang, suffix in [('zh', ''), ('en', '/en')]:
        path = TOPIC / f'audio/preview{suffix}/timeline.json'
        timelines[lang] = json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {'shots': []}
        take_path = TOPIC / f'audio/preview{suffix}/lines/takes.json'
        takes[lang] = json.loads(take_path.read_text(encoding='utf-8'))
    timeline_shots = {lang: {shot['id']: shot for shot in data['shots']} for lang, data in timelines.items()}
    cast_sheets = {
        '林': TOPIC.parent / '_shared/cast/lin/turnaround.png',
        '阿凯': TOPIC.parent / '_shared/cast/kai/turnaround.png',
    }
    cast_voices = {
        name: json.loads((TOPIC.parent / f'_shared/cast/{key}/voice.json').read_text(encoding='utf-8'))['voices']
        for name, key in [('林', 'lin'), ('阿凯', 'kai')]
    }

    def audio_references(shot, lang):
        speakers = dict.fromkeys(line['speaker'] for line in shot['dialogue'] if line['speaker'] in cast_voices)
        return {name: cast_voices[name][lang]['reference'] for name in speakers}

    def segment_plan(shot, lang):
        timing = timeline_shots[lang].get(shot['id'], {})
        duration = shot['duration_estimate_en' if lang == 'en' else 'duration_estimate']
        lines = audio_pieces(shot, timing, takes[lang], ROOT, lang) if timing else []
        if not lines:
            return [(0.0, duration, [])]
        groups = []
        start, current = 0.0, []
        for line in lines:
            if current and line['end'] - start > 12:
                groups.append((start, current[-1]['end'], current))
                start = current[-1]['end']
                current = []
            current.append(line)
        groups.append((start, duration, current))
        return groups

    def segment_directives(shot, lang, segments):
        groups = segment_plan(shot, lang)
        result = []
        for index, (start, end, spoken) in enumerate(groups):
            dialogue = ' / '.join(f"{line['speaker']}：{line['text']}" for line in spoken) or '本段无对白'
            result.append(f"第{index + 1}/{len(groups)}段（{start:g}–{end:g}秒）：{dialogue}")
        return result

    def write_native_prompt(scene, shot, specific, segments, lang, web):
        shot_id = shot['id']
        path = SB / 'video_prompts' / (f'{shot_id}.txt' if lang == 'zh' else f'en/{shot_id}.txt')
        path.parent.mkdir(parents=True, exist_ok=True)
        style = direction['native_voice_style' if web else 'video_style'] if lang == 'zh' else direction['native_voice_style_en' if web else 'video_style_en']
        references = audio_references(shot, lang)
        text_key = 'text' if lang == 'zh' else 'text_en'
        dialogue = ' / '.join(f"{line['speaker']}：{line[text_key]}" for line in shot['dialogue']) or '无'
        lines = [
            style,
            f"镜头：{shot_id} {shot['title']}｜{scene['location']}｜{scene['time']}",
            f"设计时长：中文估算{shot['duration_estimate']}秒，英文估算{shot.get('duration_estimate_en', shot['duration_estimate'])}秒；建议生成段数：{segments}，正式以Seedance原声回听校准。",
        ]
        if web:
            lines.append('配音载体：本镜最终画面为网页渲染；此Seedance视频只提供原生配音音轨。')
        else:
            lines.append(f"首帧：{specific.get('preview_image', '待生成并验收生成式首帧')}")
        lines += [
            f"画面动作：{shot['action']}",
            f"摄影：{shot['camera']}",
            f"调度：{shot['blocking']}",
            '分拍：' + '；'.join(f"{cue['start']:g}–{cue['end']:g}秒：{cue['action']}" for cue in shot['cues']),
            f"本镜特效与运动约束：{specific.get('motion', '画面简单稳定，只承载指定对白与自然声音。')}",
            '静帧审查保留的动态与标注边界：' + json.dumps(specific.get('scientific_guardrails', []), ensure_ascii=False),
            f"转场：{shot['transition']}",
            f"科学与后期图形边界：{shot['graphic']}",
            '分段生成安排（每段只生成本段对白，不重复整镜台词）：' + '；'.join(segment_directives(shot, lang, segments)),
            ('原生配音声样（来自主角自己建立视频，只锁定音色，不作为成片音轨；不得使用preview配音作reference）：' if lang == 'zh' else 'Native voice references from the character’s own establishment video (timbre only; never use preview dubbing as the reference or lay it over the final cut): ') + json.dumps(references, ensure_ascii=False),
            ('台词（中文；由Seedance原生生成，成片保留原声）：' if lang == 'zh' else 'Dialogue (English; generate natively in Seedance and retain the original audio): ') + dialogue,
        ]
        path.write_text('\n'.join(lines), encoding='utf-8')
        return path

    for scene in plan['scenes']:
        for shot in scene['shots']:
            shot_id = shot['id']
            specific = direction['shots'].get(shot_id, {})
            web = shot_id in direction['web_shots']
            segments = max(len(segment_plan(shot, 'zh')), len(segment_plan(shot, 'en')))
            video_prompt = write_native_prompt(scene, shot, specific, segments, 'zh', web)
            video_prompt_en = write_native_prompt(scene, shot, specific, segments, 'en', web)
            native_manifest.append({
                'id': shot_id,
                'visual_route': 'web' if web else 'seedance',
                'audio_use': 'extract_native_audio_only' if web else 'retain_native_video_audio',
                'video_prompt': rel(video_prompt),
                'video_prompt_en': rel(video_prompt_en),
                'voice_references': {lang: audio_references(shot, lang) for lang in ('zh', 'en')},
                'estimated_segments': segments,
                'segment_timings': {
                    lang: [
                        {'start': start, 'end': end, 'lines': spoken}
                        for start, end, spoken in segment_plan(shot, lang)
                    ] for lang in ('zh', 'en')
                },
                'external_tts_in_final': False,
            })
            if web:
                prompts[shot_id] = {
                    'route': 'web',
                    'video_prompt': video_prompt,
                    'video_prompt_en': video_prompt_en,
                    'segments': segments,
                }
                continue
            keyframe_prompt = SB / 'keyframe_prompts' / f'{shot_id}.txt'
            keyframe_prompt.parent.mkdir(exist_ok=True)
            old_image = SB / shot['preview_image'] if shot.get('preview_image') else None
            refs = unique_paths([TOPIC / path for path in specific.get('references', [])]) or unique_paths([
                old_image,
                SB / 'P08.png' if not shot['cast'] else None,
                *(cast_sheets[name] for name in shot['cast'] if name in cast_sheets),
            ])[:5]
            if not specific.get('manual_keyframe'):
                reference_lines = []
                if refs:
                    reference_lines.append('Reference image 1 is only the previous composition and scientific-structure reference; do not copy its schematic materials, labels or text.')
                if not shot['cast'] and len(refs) > 1:
                    reference_lines.append('Reference image 2 is only the cinematic organic-material and lighting reference; do not copy its people or setting.')
                for index, name in enumerate((name for name in shot['cast'] if name in cast_sheets), start=len(refs) - len(shot['cast']) + 1):
                    reference_lines.append(f'Reference image {index} is the identity sheet for {name}; preserve the same fictional adult face, hair, clothes and body proportions.')
                keyframe_prompt.write_text('\n\n'.join([
                    direction['keyframe_style'],
                    f"Shot {shot_id}: {shot['title']}. Location and scale: {scene['location']}; {scene['time']}.",
                    f"Required subject and action: {shot['action']}",
                    f"Camera and composition: {shot['camera']}",
                    f"Blocking and spatial constraints: {shot['blocking']}",
                    f"Scientific and graphic constraints: {shot['graphic']}",
                    *reference_lines,
                    'Frame the exact story moment as a strong starting image for subsequent video motion. Preserve the stated particle, character and membrane identities. Any label, scale readout, evidence text or icon will be added later rather than generated in the image.',
                ]), encoding='utf-8')
            output = specific.get('preview_image', f'keyframes/{shot_id}_v1.png')
            prompts[shot_id] = {
                'route': 'codex_seedance',
                'keyframe_prompt': keyframe_prompt,
                'video_prompt': video_prompt,
                'video_prompt_en': video_prompt_en,
                'output': output,
                'segments': segments,
            }
            manifest.append({
                'id': shot_id,
                'status': 'candidate' if specific.get('preview_image') else 'pending',
                'prompt': rel(keyframe_prompt),
                'output': rel(SB / output),
                'video_prompt': rel(video_prompt),
                'video_prompt_en': rel(video_prompt_en),
                'native_audio': True,
                'voice_references': {lang: audio_references(shot, lang) for lang in ('zh', 'en')},
                'references': [rel(path) for path in refs],
                'estimated_segments': segments,
            })
    (SB / 'keyframe_manifest.json').write_text(json.dumps({
        'version': direction['version'],
        'generated_candidates': sum(item['status'] == 'candidate' for item in manifest),
        'pending': sum(item['status'] == 'pending' for item in manifest),
        'shots': manifest,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    (SB / 'native_audio_manifest.json').write_text(json.dumps({
        'version': 'follow-up082 Seedance原生配音',
        'provider': 'seedance',
        'external_tts_in_final': False,
        'preview_only_audio': '既有整集音频只用于出片前听审，不进入成片，也不得作为正片声音reference。',
        'voice_reference_policy': '正片只使用主角自己建立视频或其提取声轨作声音reference，preview音色不得复用。',
        'source_videos': {
            '林': 'ai_videos/edu_videos/tansuo/_shared/cast/lin/turntable.mp4',
            '阿凯': 'ai_videos/edu_videos/tansuo/_shared/cast/kai/turntable.mp4',
        },
        'generation_authorization': '所有收费视频由用户人工提交；本清单不触发生成。',
        'shots': native_manifest,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    return prompts


def build():
    plan_path = SB / 'shot_plan.json'
    direction_path = SB / 'visual_direction.json'
    plan = json.loads(plan_path.read_text(encoding='utf-8'))
    direction = json.loads(direction_path.read_text(encoding='utf-8'))
    prompts = build_visual_prompts(plan, direction)
    panels = {p['id']: p for p in json.loads((SB / 'panels.json').read_text(encoding='utf-8'))['panels']}
    source_sha = hashlib.sha256(plan_path.read_bytes() + direction_path.read_bytes()).hexdigest()
    scenes, ids = [], set()
    for scene in plan['scenes']:
        result = {k: v for k, v in scene.items() if k != 'shots'}
        result['shots'] = []
        for shot in scene['shots']:
            assert shot['id'] not in ids, f"重复镜号：{shot['id']}"
            ids.add(shot['id'])
            assert shot['duration_estimate'] > 0
            assert all(shot[f] and shot[f] != '—' for f in ('camera', 'blocking', 'action'))
            assert shot['cues'][0]['start'] == 0 and shot['cues'][-1]['end'] == shot['duration_estimate']
            assert all(a['end'] == b['start'] for a, b in zip(shot['cues'], shot['cues'][1:]))
            panel = panels[shot['panel']]
            visual_panel = panels[shot.get('reference_panel', shot['panel'])]
            diagram = SB / 'diagrams' / f"{shot['id']}.png"
            specific = direction['shots'].get(shot['id'], {})
            route = prompts[shot['id']]
            if specific.get('preview_image'):
                image = SB / specific['preview_image']
            elif shot.get('preview_image'):
                image = SB / shot['preview_image']
            else:
                image = diagram if diagram.exists() else SB / visual_panel.get('image', f"{visual_panel['id']}.png")
            assert image.is_file(), f'缺参考图：{image}'
            if route['route'] == 'codex_seedance':
                kind = specific.get('visual_medium') or '旧图仅作构图/结构参考；生成式写实首帧待出；Seedance动态提示词已设计'
                visual_source = '生成式关键帧（逐镜来源见视觉方向与请求回执） + Seedance视频及原生配音（未提交，须用户人点）+ 后期网页标注；不叠外部TTS'
            else:
                kind = shot.get('visual_medium') or ('本镜功能示意图' if diagram.exists() else f"{visual_panel['id']}场景概念参考；非本镜已生成首帧")
                visual_source = shot.get('visual_source', panel['source']) + '；配音使用单独Seedance视频的原生音轨，不用外部TTS'
            if shot.get('reference_note') and route['route'] != 'codex_seedance':
                kind += '；' + shot['reference_note']
            prompt = SB / 'shots' / f"{shot['id']}.txt"
            prompt.parent.mkdir(exist_ok=True)
            cues = '；'.join(f"{c['start']:g}–{c['end']:g}秒：{c['action']}" for c in shot['cues'])
            prompt_lines = [
                f"{shot['id']} {shot['title']}｜{scene['location']}",
                f"估算 {shot['duration_estimate']} 秒；须用Seedance原生配音回听校准。", kind,
                '摄影：' + shot['camera'], '调度：' + shot['blocking'], '分拍：' + cues,
                '转场：' + shot['transition'], '图形：' + shot['graphic'],
                '台词：' + ' / '.join(f"{d['speaker']}：{d['text']}" for d in shot['dialogue']),
                '画面来源：' + visual_source, '事实台账：' + ', '.join(shot['claims']),
            ]
            if route['route'] == 'codex_seedance':
                prompt_lines += [
                    '生成式首帧提示词：' + rel(route['keyframe_prompt']),
                    'Seedance动态提示词：' + rel(route['video_prompt']),
                    f"建议生成段数：{route['segments']}；段间承接末帧，正式以Seedance原声为准。",
                    '中文原生配音Prompt：' + rel(route['video_prompt']),
                    '英文原生配音Prompt：' + rel(route['video_prompt_en']),
                    '成片只保留对应语言的Seedance原声音轨，不叠外部TTS。',
                    '旧运动参考：' + (shot.get('preview_video') or '无'),
                    '收费视频未提交；生成永远人点。',
                ]
            else:
                prompt_lines += [
                    '动态预演：' + shot.get('preview_video', '无；当前为静态设计参考'),
                    '中文Seedance原生配音载体Prompt：' + rel(route['video_prompt']),
                    '英文Seedance原生配音载体Prompt：' + rel(route['video_prompt_en']),
                    '网页画面配Seedance载体视频的原声音轨；不叠外部TTS，收费生成须人点。',
                ]
            prompt_lines.append('结构以研究模型重建；此为分镜设计，不是收费视频提交包。')
            prompt.write_text('\n'.join(prompt_lines), encoding='utf-8')
            result_shot = {
                'id': shot['id'], 'key': shot['id'], 'title': shot['title'],
                'duration': shot['duration_estimate'], 'durationBasis': 'estimate',
                'min': shot['duration_estimate'],
                'cast': shot['cast'], 'dialogue': [{k: v for k, v in d.items() if k != '_id'} for d in shot['dialogue']],
                'action': f"【{kind}】{shot['title']}：{shot['action']}",
                'blocking': shot['blocking'], 'beats': '估算分拍：' + cues,
                'camera': shot['camera'] + ' 转场：' + shot['transition'] + ' 图形：' + shot['graphic'] + ' 画面来源：' + visual_source,
                'previewVideo': rel(SB / shot['preview_video']) if shot.get('preview_video') and route['route'] != 'codex_seedance' else '',
                'image': {'path': rel(image), 'mtime': image.stat().st_mtime_ns // 1_000_000_000},
                'framePrompt': rel(prompt), 'packPrompt': rel(route['video_prompt']) if route['route'] == 'codex_seedance' else '',
                'shotDir': rel(SB / 'shots'),
                'sourceLinks': shot.get('source_links', []),
                'note': '估算时长；' + kind, 'sourcePanel': panel['id'], 'claims': shot['claims'],
                'productionRoute': route['route'],
            }
            if route['route'] == 'codex_seedance':
                result_shot['keyframePrompt'] = rel(route['keyframe_prompt'])
                result_shot['videoPrompt'] = rel(route['video_prompt'])
                result_shot['motionReference'] = rel(SB / shot['preview_video']) if shot.get('preview_video') else ''
            result_shot['nativeAudio'] = {
                'provider': 'seedance',
                'mode': 'extract_native_audio_only' if route['route'] == 'web' else 'retain_native_video_audio',
                'prompt': rel(route['video_prompt']),
                'promptEn': rel(route['video_prompt_en']),
                'externalTtsInFinal': False,
            }
            result['shots'].append(result_shot)
        result['total'] = sum(s['duration'] for s in result['shots'])
        scenes.append(result)
    total = sum(s['total'] for s in scenes)
    candidate_count = sum(prompts[shot_id]['route'] == 'codex_seedance' and bool(direction['shots'].get(shot_id, {}).get('preview_image')) for shot_id in ids)
    board = {
        'title': plan.get('board_title', '探索 · 血脂 t11：血管里的小船'), 'eyebrow': '教学视频 · 探索 · t11 选择性滞留预览',
        'lang': 'zh', 'version': direction['version'], 'updated': direction['date'], 'source_sha256': source_sha,
        'notes': [
            f"{direction['version']}：{len(scenes)}场、{len(ids)}镜，当前音频时间轴 {total // 60}分{total % 60:02d}秒。正式镜头须按Seedance原声回听校准。",
            direction['image_policy'],
            f"当前复用{candidate_count}张首帧候选；旧静帧审查不自动覆盖新组合，静帧也不代表视频动作已审。",
            *plan.get('preview_notes', []),
        ],
        'links': [{'label': label, 'path': rel(path)} for label, path in [
            ('镜头设计源', plan_path), ('生成式首帧/Seedance视觉方向', direction_path),
            ('生成式首帧生成清单', SB / 'keyframe_manifest.json'),
            ('Seedance中英文原生配音清单', SB / 'native_audio_manifest.json'),
            ('本版节拍与主线', TOPIC / 'beats.md'), ('事实台账', TOPIC / 'claims.json'),
            ('中文讲稿', TOPIC / 'script.md'), ('英文讲稿', TOPIC / 'script.en.md'),
            ('片尾第二屏', SB / 'diagrams/V38b.png')]],
        'scenes': scenes,
    }
    if plan.get('liver_preview'):
        board['links'].append({'label': '肝脏运动参考（历史，无声）', 'path': rel(SB / plan['liver_preview'])})
    (SB / 'storyboard.json').write_text(json.dumps(board, ensure_ascii=False, indent=2), encoding='utf-8')
    voices = {}
    for speaker, key in [('林', 'lin'), ('阿凯', 'kai')]:
        voices[speaker] = {'voice_id': REMOTE_VOICE_IDS[key], 'review_voice_id': REVIEW_VOICE_IDS[key]}
    manifest = {
        'title': board['title'], 'path': rel(TOPIC), 'lang': 'zh', 'voices': voices, 'source_sha256': source_sha,
        'preview_audio_only': True,
        'final_audio_policy': '成片只用Seedance生成视频的原生配音；本清单对应的外部TTS仅作整集听感预览。',
        'review_status': plan.get('review_status', '分镜草稿待审'),
        'notes': [{'title': '分镜草稿', 'items': [plan['timing_basis']]}],
        'scenes': [{'id': s['id'], 'title': s['location'], 'subtitle': s['time'],
                    'shots': [{'id': x['id'], 'title': x['title'], 'image': x['image']['path'],
                               'min': x.get('min', 0),
                               'lines': [{'speaker': d['speaker'], 'text': d['text']} for d in x['dialogue']]}
                              for x in s['shots']]} for s in scenes],
    }
    (TOPIC / 'audio/preview_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    if all('text_en' in d for s in plan['scenes'] for x in s['shots'] for d in x['dialogue']):
        import copy
        line_ids = {x['shot']: x['lines'] for x in json.loads((TOPIC / 'script_shots.json').read_text(encoding='utf-8'))['shots']}
        for s in manifest['scenes']:
            for x in s['shots']:
                assert len(line_ids[x['id']]) == len(x['lines'])
                for lid, line in zip(line_ids[x['id']], x['lines']):
                    line['id'] = lid
        en = copy.deepcopy(manifest)
        en['lang'] = 'en'
        for speaker, key in [('林', 'lin'), ('阿凯', 'kai')]:
            en['voices'][speaker] = {'voice_id': REMOTE_VOICE_IDS[key], 'review_voice_id': REVIEW_VOICE_IDS[key]}
        source_shots = {x['id']: x for s in plan['scenes'] for x in s['shots']}
        for s in en['scenes']:
            for x in s['shots']:
                src = source_shots[x['id']]
                x['min'] = src['duration_estimate_en']
                x['lines'] = [{'id': lid, 'speaker': d['speaker'], 'text': d['text_en']} for lid, d in zip(line_ids[x['id']], src['dialogue'])]
                if x['id'] not in prompts or prompts[x['id']]['route'] != 'codex_seedance':
                    poster = SB / 'liver_motion/v5' / f"{x['id']}_poster.en.png"
                    if poster.is_file():
                        x['image'] = rel(poster)
        en['notes'].append({'title': '待制作', 'items': ['写实镜头共用无文字生成式首帧；文字与标签后期按语言叠加。']})
        for lang, data in [('zh', manifest), ('en', en)]:
            suffix = '' if lang == 'zh' else '.en'
            data['script_sha256'] = hashlib.sha256((TOPIC / f'script{suffix}.md').read_bytes()).hexdigest()
            data['status'] = '整集音频只作听感预览；成片待Seedance原生配音'
            (TOPIC / f'audio/preview_manifest{suffix}.candidate.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
            (TOPIC / f'audio/preview_manifest{suffix}.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    seedance_count = sum(route['route'] == 'codex_seedance' for route in prompts.values())
    web_count = sum(route['route'] == 'web' for route in prompts.values())
    print(f'{len(scenes)}场，{len(ids)}镜，估算{total}秒；生成式首帧/Seedance {seedance_count}镜，网页{web_count}镜；全部{len(ids)}镜已生成中英文Seedance原生配音Prompt；复用首帧候选{candidate_count}张。')


if __name__ == '__main__':
    build()
