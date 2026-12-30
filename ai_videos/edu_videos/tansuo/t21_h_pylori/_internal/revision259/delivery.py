from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

TOPIC = Path(__file__).resolve().parents[2]
WORK = TOPIC / '_internal/revision259'
sys.path.insert(0, str(TOPIC.parents[3]))
from tools.edu_native_video import NativeVideoProduction


def read(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main() -> None:
    review = WORK / 'independent_visual.md'
    if not review.exists() or 'status: complete' not in review.read_text(encoding='utf-8'):
        raise RuntimeError('独立视觉报告尚未冻结完成')
    files = {}
    for lang in ('zh', 'en'):
        suffix = '.en' if lang == 'en' else ''
        timeline = read(WORK / f'production_timeline{suffix}.json')
        verified = read(WORK / f'verification/{lang}/summary.json')
        if timeline['final_sha256'] != verified['video_sha256']:
            raise RuntimeError('核验视频版本与时间线不一致')
        movie = TOPIC / timeline['final']
        if hashlib.file_digest(movie.open('rb'), 'sha256').hexdigest() != timeline['final_sha256']:
            raise RuntimeError('最终视频已变化')
        name = f'preview{suffix}.json'
        source = TOPIC / f'previews/revision259_{lang}' / name
        preview = read(source)
        preview['status'] = 'revision259_candidate_listening_pending_not_locked'
        preview['notes'] = [{'title': '本次修订259', 'items': [
            '上方后期标题及提示全部移除，字幕从20放大到60，按大字号重新断句。',
            '中文S1 st1（V01）与S2 st2（V04）已用对应角色原声参考重出；正式版保留视频原音。',
            '中文V01最终编码远程ASR识别幽门螺杆菌正确；V04仍将碳酸氢盐识别为碳酸氢碱，保留实际听辨疑点。',
            '双语完整解码、30fps连续帧、片尾8秒实际静音与独立静态视觉复核完成；没有把ASR或抽帧当作真人听感、音色或口型通过。',
            '浏览器控制未完成本轮播放和跳转复测；页面、清单及视频Range读取已实测可访问。',
            '未锁片、未发布；旧导出保留。',
        ]}]
        for item in preview['items']:
            shot = item['title'].split(' · ')[0]
            item['flag'] = 'note' if lang == 'zh' and shot in {'V01', 'V04', 'V17', 'V19', 'V24'} else 'pending'
            item['note'] = ('静态视觉已复核；原生听感、音色与口型待用户确认。' +
                            ('碳酸氢盐有远程ASR疑点。' if lang == 'zh' and shot == 'V04' else ''))
        write(source, preview)
        active = TOPIC / f'previews/native_{lang}' / name
        backup = WORK / 'before' / f'previews/native_{lang}' / name
        if active.exists() and not backup.exists():
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(active, backup)
        write(active, preview)
        if lang == 'en' and (active.parent / 'preview.json').exists():
            write(active.parent / 'preview.json', preview)
        write(TOPIC / f'production_timeline{suffix}.json', timeline)
        files[lang] = {'file': timeline['final'], 'sha256': timeline['final_sha256'],
                       'duration_seconds': timeline['final_duration'], 'bytes': movie.stat().st_size,
                       'preview_url': 'http://127.0.0.1:5174/episode-preview?path=ai_videos%2Fedu_videos%2Ftansuo%2Ft21_h_pylori%2Fpreviews%2Frevision259_' + lang + ('&lang=en' if lang == 'en' else '')}
    production = NativeVideoProduction(TOPIC)
    state = read(production.run_path)
    state_backup = WORK / 'before/production_run.json'
    if not state_backup.exists():
        shutil.copy2(production.run_path, state_backup)
    for shot in ('V01', 'V04'):
        selected = read(WORK / f'{shot}_task.json')
        original = next(task for task in state['tasks'] if task['key'] == selected['key'])
        if original.get('video_sha256') != selected['video_sha256']:
            original.setdefault('previous_attempts', []).append({k: v for k, v in original.items() if k != 'previous_attempts'})
            original.update(selected)
    production.write_state(state)
    data = read(TOPIC / 'production_status.json')
    if 259 not in data['related_followups']:
        data['related_followups'].append(259)
    data.update({'active_followup': None, 'version': 'revision259',
                 'stage': 'revision259_candidate_listening_pending_not_locked',
                 'next': '打开revision259_delivery中的中文整片，重点听S1 st1的幽门螺杆菌与S2 st2林的音色、碳酸氢盐；实际听感和口型未通过，不锁片、不发布。'})
    data['revision259_delivery'] = {'followup': 259, 'files': files,
        'changes': ['中文V01原生读音重出', '中文V04原生音色重出', '双语撤去上方标题与提示', '双语字幕20改60'],
        'new_video_generation_calls': 2, 'known_video_credits': 460,
        'generation_tasks': {'V01': 'e93ea173-5f97-4b35-8741-f305a7069f39', 'V04': '20449cab-f0ed-4ea1-8ad1-404e887c94e9'},
        'reference_audit': '_internal/revision259/reference_audit.json',
        'remote_asr': '_internal/reviews/native_media/zh-657fdd0f6114/package.json',
        'independent_static_review': '_internal/revision259/independent_visual.md',
        'listening_review': 'not_reviewed', 'lip_sync_review': 'not_reviewed',
        'known_audio_issue': 'V04碳酸氢盐在最终编码远程ASR中仍识别为碳酸氢碱，需实际听辨；其余铋剂疑点沿原音保留。',
        'browser_playback_retest': 'not_completed', 'http_page_manifest_media': '200/200/206',
        'locked': False, 'published': False}
    write(TOPIC / 'production_status.json', data)
    write(WORK / 'delivery.json', data['revision259_delivery'])
    readme = TOPIC.parent / 'README.md'
    lines = readme.read_text(encoding='utf-8').splitlines()
    for index, line in enumerate(lines):
        if line.startswith('| t21 |'):
            lines[index] = ('| t21 | `t21_h_pylori/` | follow-up259：中英720p整片撤去上方标题与提示，字幕20改60并重新断句。'
                '中文V01读音与V04音色各原生重出一次，视频原音保留；费用460积分，另外26镜不重出。'
                '中文5分53.77秒、英文6分26.78秒；完整解码、连续30fps、片尾8秒实际静音、双语168帧独立静态视觉复核完成。'
                '中文V01最终编码ASR正确识别幽门螺杆菌；V04碳酸氢盐仍有ASR疑点，音色、声调、口型和连续动态待实际听看。'
                '当前预览 `previews/revision259_zh/`、`previews/revision259_en/`，原native预览入口同步指向本次候选；未锁片、未发布。 |')
            break
    readme.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(json.dumps(files, ensure_ascii=False))


if __name__ == '__main__':
    main()
