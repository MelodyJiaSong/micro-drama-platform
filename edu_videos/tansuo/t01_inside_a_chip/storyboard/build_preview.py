"""从当前分镜与讲稿构建双语故事板/音频清单，不合成音频。"""
from __future__ import annotations
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

SB = Path(__file__).resolve().parent
TOPIC = SB.parent
ROOT = TOPIC.parents[2]
PLAN_VERSION = 'v7' if (SB / 'plan_v7.json').is_file() else 'v6'
PLAN_PATH = SB / f'plan_{PLAN_VERSION}.json'
REVIEW_DIR = '../_internal/reviews/revision276' if PLAN_VERSION == 'v7' else 'three_review208'
sys.path.insert(0, str(ROOT / 'tools'))
from character_dialogue import CharacterDialogueReview


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding='utf-8-sig'))


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def write(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temporary.replace(path)


def voice(character: str, lang: str) -> dict[str, Any]:
    path = TOPIC.parent / '_shared/cast' / character / 'voice.json'
    data = read(path)['voices'][lang]
    if not data.get('voice_id'):
        raise ValueError(f'远程音色 voice_id 缺失：{path}')
    return {'voice_id': data['voice_id'], 'review_voice_id': data['review_voice_id'], 'source': rel(path)}


def build(plan: dict[str, Any], lang: str) -> tuple[dict[str, Any], dict[str, Any]]:
    suffix = '.en' if lang == 'en' else ''
    rows = re.findall(r'^- (l\d+):\s*\[([^\]]+)\]\s*(.+)$', (TOPIC / f'script{suffix}.md').read_text(encoding='utf-8-sig'), re.M)
    aliases = {'林': '林工', 'Lin': '林工', '凯': '阿凯', 'Kai': '阿凯'}
    lines = {key: {'id': key, 'speaker': aliases[speaker], 'text': text.strip(), 'pause': 0} for key, speaker, text in rows}
    planned = [s for scene in plan['scenes'] for s in scene['shots']]
    used = [key for s in planned for key in s['lines']]
    if used != [key for key, _, _ in rows] or len(used) != plan['line_count']:
        raise ValueError(f'{lang} 必须按序覆盖当前全部句号')
    shot_ids = [s['id'] for s in planned]
    shot_pattern = rf"{re.escape(plan['id_prefix'])}_\d{{2}}[a-z]?"
    if len(set(shot_ids)) != len(shot_ids) or any(not re.fullmatch(shot_pattern, key) for key in shot_ids):
        raise ValueError('当前镜号必须唯一；新增插入镜使用后缀，不重编号既有镜头')
    conversation_path = TOPIC / read(TOPIC / 'dialogue_review.json')['conversation_review']
    conversation = read(conversation_path)
    fingerprints = CharacterDialogueReview(TOPIC).fingerprints()
    if conversation.get('input_sha256') != fingerprints:
        raise ValueError(f'{lang} 双人整段会话审查指纹过期')
    reviewed = [row.get('id') for row in conversation.get('rows', [])]
    if reviewed != list(lines) or conversation.get('blockers') or conversation.get('summary', {}).get('overall_verdict') != 'pass':
        raise ValueError(f'{lang} 双人整段会话审查未完整通过')
    if any(row.get('zh_verdict') != 'pass' or row.get('en_verdict') != 'pass' for row in conversation['rows']):
        raise ValueError(f'{lang} 双人整段会话仍有未解问题')
    if conversation.get('review_version') != 2 or conversation.get('rewrite_first') is not True:
        raise ValueError(f'{lang} 双人整段会话缺少v2先开口再审口语记录')
    if any(not row.get('spoken_zh_reason', '').strip() or not row.get('spoken_en_reason', '').strip() for row in conversation['rows']):
        raise ValueError(f'{lang} 双人整段会话缺少独立于意图的双语口语证据')
    science_path = SB / 'science_overlays.json'
    science = read(science_path)
    if science['script_sha256'] != hashlib.sha256((TOPIC / 'script.md').read_bytes()).hexdigest():
        raise ValueError('科学标注绑定的中文讲稿已变，须复核标注')
    for item in science['required_overlays'] + science['mechanism_frames']:
        if not set(item['line_ids']).issubset(lines):
            raise ValueError(f'科学标注含不存在的句号：{item["line_ids"]}')
    timeline_path = (TOPIC / 'production_timeline.review276.json') if PLAN_VERSION == 'v7' and lang == 'zh' else TOPIC / 'audio/preview' / ('en' if lang == 'en' else '') / 'timeline.json'
    timeline = read(timeline_path) if timeline_path.exists() else {}
    previous = {s['id']: s for s in timeline.get('shots', [])}
    board_scenes, manifest_scenes = [], []
    for scene in plan['scenes']:
        board_shots, manifest_shots = [], []
        for shot in scene['shots']:
            spoken = [lines[key] for key in shot['lines']]
            overlays = [item[lang] for item in science['required_overlays'] if set(item['line_ids']).intersection(shot['lines'])]
            requirements = [text for text in [science.get('shot_requirements',{}).get(shot['id'],'')] if text]
            science_note = '\n'.join(['制作科学限定（不把整段文字印在画面）：' + text for text in overlays]
                                     + ['科学动作约束：' + text for text in dict.fromkeys(requirements)])
            frame = SB / shot.get('image_en' if lang == 'en' else 'image', shot['image'])
            prompt_path = SB / shot.get('image_prompt', f'image_prompts/v7/{shot["id"]}.txt')
            image = {'path': rel(frame), 'mtime': int(frame.stat().st_mtime)} if frame.is_file() else None
            video_name = shot.get('video_en' if lang == 'en' else 'video')
            video = SB / video_name if video_name else None
            note = shot.get('note', '') + '；本版文字审查见_internal/reviews/revision276；首帧按当前动作复核，新声音及动态成片待制作。'
            if science_note:
                note += '\n' + science_note
            if image is None:
                note += f'；首帧待补：{rel(frame)}'
            if video is not None and not video.is_file():
                note += f'；本地动画待补：{rel(video)}'
            old = previous.get(shot['id'], {})
            speaker_key = lambda value: {'林工': '林', '阿凯': '凯'}.get(value, value)
            matched = bool(old) and [(speaker_key(x['speaker']), x['text']) for x in old.get('lines', [])] == [(speaker_key(x['speaker']), x['text']) for x in spoken]
            duration = old.get('duration', 0) if matched else 0
            if duration > plan['max_seconds']:
                raise ValueError(f'{lang} {shot["id"]} 超过30秒，须重排分镜')
            if not matched:
                note += '；无当前镜头匹配时间轴，0秒表示待实测。'
            board_shots.append({'id': shot['id'], 'key': shot['id'], 'title': shot['title'], 'duration': duration,
                'cast': shot.get('cast', ['林', '凯']), 'dialogue': [{'speaker': x['speaker'], 'direction': '', 'text': x['text']} for x in spoken],
                'action': shot['action'], 'blocking': shot.get('blocking', '讲机制时人物退到边上，保持结构不动。'),
                'beats': scene['purpose'] + '；' + shot['action'], 'camera': shot['camera'], 'image': image,
                'framePrompt': rel(prompt_path) if prompt_path.is_file() else '',
                'packPrompt': science_note, 'science_overlays': overlays, 'shotDir': rel(SB), 'note': note, 'planned_image': rel(frame), 'timing_status': 'matched' if matched else 'pending'})
            manifest_shots.append({'id': shot['id'], 'title': shot['title'], 'image': image['path'] if image else None,
                'video': rel(video) if video is not None and video.is_file() else None,
                'note': note, 'lines': spoken, 'lead': shot.get('lead', 0.4 if lang == 'en' else 0.6), 'tail': shot.get('tail', 0.8), 'min': shot.get('min', 4)})
        board_scenes.append({'id': scene['id'], 'location': scene['location'], 'time': '比例尺 ' + scene['scale'],
            'purpose': scene['purpose'], 'question': scene['question'], 'shots': board_shots, 'total': sum(s['duration'] for s in board_shots)})
        manifest_scenes.append({'id': scene['id'], 'title': scene['id'] + ' ' + scene['location'], 'subtitle': '比例尺 ' + scene['scale'], 'shots': manifest_shots})
    notes = [plan['visual_rules'], f"{len(plan['scenes'])}场{len(planned)}镜、{len(rows)}句；无当前匹配音频显示0秒，不继承旧镜计时。",
        '当前逐角色文字审查见dialogue_review.json；文字代入不是音频听审。此构建器只刷新页面数据。',
        '新旧首帧均需按本版动作和台词审查；构图参考不等于科学模型或动态成片验收。']
    links = [{'label': '当前讲稿', 'path': rel(TOPIC / f'script{suffix}.md')}, {'label': '逐角色审查', 'path': rel(TOPIC / 'dialogue_review.json')}, {'label': '镜头计划', 'path': rel(PLAN_PATH)}]
    if PLAN_VERSION == 'v6' and (SB / 'native_audio_manifest.json').is_file():
        native = read(SB / 'native_audio_manifest.json')
        languages = native.get('submission_languages', ['zh', 'en'])
        segment_count = sum(len(shot['segment_timings'][lang]) for shot in native['shots'] for lang in languages)
        scope = '中文' if languages == ['zh'] else '双语'
        notes.append(f'v6_24另有真人空间特效{scope}原生试片候选；静帧与{segment_count}段资料包均未提交视频，须独立验收后再扩展到全片。')
        links += [{'label': 'v6_24原生试片资料包', 'path': rel(SB / 'native_audio_manifest.json')},
                  {'label': '难词与代表试片', 'path': rel(TOPIC / 'pronunciation.json')},
                  {'label': '试片视觉方向', 'path': rel(SB / 'visual_direction.json')}]
    review_summary = conversation_path
    links += [{'label': '出片前检查清单', 'path': rel(TOPIC / 'production_checklist.md')}, {'label': '本轮审查摘要', 'path': rel(review_summary)}]
    board = {'title': plan['titles'][lang], 'eyebrow': f'教学视频 · 探索 · t01 故事板 {PLAN_VERSION}', 'lang': lang, 'version': plan['version'],
        'updated': date.today().isoformat(), 'notes': notes, 'links': links, 'input_sha256': fingerprints,
        'plan_sha256': hashlib.sha256(PLAN_PATH.read_bytes()).hexdigest(),
        'science_overlays_sha256': hashlib.sha256(science_path.read_bytes()).hexdigest(), 'scenes': board_scenes}
    manifest = {'title': plan['titles'][lang], 'path': rel(TOPIC), 'lang': lang,
        'say': {},
        'defaults': {'split': False, 'max': plan['max_seconds']}, 'voices': {'林工': voice('lin', lang), '阿凯': voice('kai', lang)},
        'scenes': manifest_scenes, 'links': links, 'notes': [{'title': f'{PLAN_VERSION}分镜与动画执行边界', 'items': notes}], 'input_sha256': fingerprints}
    CharacterDialogueReview(TOPIC).require_pass(manifest)
    return board, manifest


def main() -> None:
    plan = read(PLAN_PATH)
    outputs = {lang: build(plan, lang) for lang in ('zh', 'en')}
    for lang, (board, manifest) in outputs.items():
        suffix = '.en' if lang == 'en' else ''
        write(SB / f'storyboard{suffix}.json', board)
        write(TOPIC / f'audio/preview_manifest{suffix}.json', manifest)
        shots = [s for scene in board['scenes'] for s in scene['shots']]
        print(f'{lang}: {len(plan["scenes"])}场 / {len(shots)}镜 / {plan["line_count"]}句；缺图{sum(s["image"] is None for s in shots)}镜；待实测{sum(s["timing_status"] == "pending" for s in shots)}镜')


if __name__ == '__main__':
    main()
