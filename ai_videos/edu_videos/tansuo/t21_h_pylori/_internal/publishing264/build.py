from __future__ import annotations

import hashlib
import json
import subprocess
import argparse
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / 'ai_videos/edu_videos/tansuo/t21_h_pylori'
WORK = TOPIC / '_internal/publishing264'
DEST = TOPIC / 'publishing/manual'
PAGE = 'http://127.0.0.1:5174/publish?path=ai_videos%2Fedu_videos%2Ftansuo%2Ft21_h_pylori&platform=douyin'


def read(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def sha(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def main(allow_pending_horizontal: bool = False, delivery: str = '_internal/revision259/delivery.json') -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    delivery_data = read(TOPIC / delivery)
    selected = delivery_data['files']['zh']
    video = TOPIC / selected['file']
    digest = sha(video)
    if digest != selected['sha256']:
        raise RuntimeError('已登记视频发生变化，停止制作发布资料')
    media = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
        'format=duration,size:stream=codec_type,width,height,r_frame_rate', '-of', 'json', str(video)],
        capture_output=True, text=True, check=True).stdout)
    stream = next(s for s in media['streams'] if s['codec_type'] == 'video')
    duration = float(media['format']['duration'])
    timeline = read(TOPIC / selected.get('timeline', 'production_timeline.json'))
    if timeline['final_sha256'] != digest:
        raise RuntimeError('章节与选用视频版本不一致')
    titles = ['没有症状，为什么阳性', '胃壁如何保护自己', '细菌怎样在胃里生存',
              '胃炎、萎缩与其他后果', '呼气试验怎么找到细菌', '联合治疗的分工', '常见影响与治疗后复查']
    chapters = '\n'.join(f"{int(s['t']) // 60:02d}:{int(s['t']) % 60:02d} {title}"
                         for s, title in zip(timeline['scenes'], titles, strict=True))
    title = '胃不疼，为什么幽门螺杆菌却阳性？'
    description = ('胃没疼，为什么呼气试验还是阳性？\n\n'
        '跟着林和凯进入胃黏膜，看幽门螺杆菌怎样生存、它与胃炎和黏膜萎缩有什么关系，'
        '再看呼气检测、联合治疗以及治疗后复查的原理。\n\n'
        '本片为科普，不构成医疗建议。个人检测、用药及复查安排请咨询医生。'
        '人物、画面和声音含AI生成/合成内容；结构、尺度及过程为示意。')
    topics = ['幽门螺杆菌', '胃健康', '健康科普', '胃炎', '科普探索']
    sources = [
        {'title': '中国幽门螺杆菌感染治疗指南（2022）· 中华医学会消化病学分会',
         'url': 'https://csg.cma.org.cn/csg/a/t0pdo0'},
        {'title': 'MedlinePlus · 幽门螺杆菌检测',
         'url': 'https://medlineplus.gov/lab-tests/helicobacter-pylori-h-pylori-tests/'},
        {'title': 'NCI · 幽门螺杆菌与癌症',
         'url': 'https://www.cancer.gov/about-cancer/causes-prevention/risk/infectious-agents/h-pylori-fact-sheet'},
        {'title': 'NIDDK · 消化性溃疡的治疗',
         'url': 'https://www.niddk.nih.gov/health-information/digestive-diseases/peptic-ulcers-stomach-ulcers/treatment'},
    ]
    settings = [
        {'label': '平台 / 账号', 'value': '抖音 / E世界；上传前核对当前登录账号。'},
        {'label': '画幅与声音', 'value': '使用本页16:9中文原片，保留大号字幕、原声与配乐，不再叠加自动字幕或平台音乐。'},
        {'label': '封面', 'value': '分别下载4:3横封面和3:4竖封面，按上传页对应入口设置，并检查标题、人脸的展示范围。'},
        {'label': '文案与话题', 'value': '复制本页完整简介与话题，在平台的话题入口选择对应话题。'},
        {'label': 'AI 内容声明', 'value': '按实际内容选择平台提供的AI生成/合成声明，本片人物、画面和声音含AI生成/合成内容。'},
        {'label': '合集', 'value': '如账号有合集入口，选择或新建“科普探索”。'},
        {'label': '可见范围与时间', 'value': '由你在抖音确认可见范围和发布时间；本页未上传、未设置定时、未发布。'},
    ]
    steps = ['下载中文视频及横、竖两张封面。',
             '打开抖音创作者中心的上传入口，核对目标账号。',
             '上传视频，复制标题和完整简介与话题。',
             '设置封面，检查文字和人物展示范围，按实际内容填写AI声明。',
             '如有合集入口，归入“科普探索”；核对可见范围和发布时间。',
             '预览视频、声音、封面和文案，由你手动完成发布。']
    covers = []
    for kind, label, ratio in [('horizontal', '横版封面', (4, 3)), ('vertical', '竖版封面', (3, 4))]:
        image = DEST / f'cover_{kind}.png'
        if kind == 'horizontal' and not image.exists() and allow_pending_horizontal:
            continue
        with Image.open(image) as picture:
            width, height = picture.size
        if abs(width / height - ratio[0] / ratio[1]) > .003:
            raise RuntimeError(f'{label}比例不符：{width}×{height}')
        covers.append({'label': label, 'ratio': f'{ratio[0]}:{ratio[1]}', 'width': width, 'height': height,
                       'path': rel(image), 'filename': image.name, 'sha256': sha(image)})
    platform = {'id': 'douyin', 'name': '抖音', 'cover_ratio': '4:3', 'title': title,
                'description': description, 'topics': topics, 'chapters': chapters,
                'playlist': {'title': '科普探索', 'description': '跟着林和凯走进人体与科技，看懂日常问题背后的科学。'},
                'comment': '你更想看懂哪一部分：呼气试验、胃黏膜的保护，还是联合治疗的分工？欢迎聊科普问题。',
                'settings': settings, 'steps': steps}
    pending_horizontal = not any(cover['ratio'] == '4:3' for cover in covers)
    if pending_horizontal:
        platform['cover_ratio'] = '3:4'
        settings[2]['value'] = '3:4竖封面已可下载；4:3横封面原生成任务超时，尚待恢复。按你的上传入口选择封面并检查标题、人脸展示范围。'
        steps[0] = '下载中文视频和已完成的3:4竖封面；4:3横封面待补。'
    kit = {'schema_version': 1, 'name': '探索·胃｜抖音发布资料', 'version': f"中文 {timeline.get('version', 'revision259')} · 大字幕与视频原音",
        'account': '抖音 / E世界', 'title': title, 'description': description, 'topics': topics,
        'video': {'path': rel(video), 'filename': 'stomach_h_pylori.zh.720p.mp4',
                  'duration': '5分54秒', 'duration_seconds': duration,
                  'resolution': f"{stream['width']}×{stream['height']} · 30fps",
                  'size': f'{video.stat().st_size / 1024 / 1024:.1f} MB', 'sha256': digest},
        'covers': covers, 'platforms': [platform], 'settings': settings, 'steps': steps,
        'sources': sources, 'chapters': chapters, 'text_file': rel(DEST / 'publish.txt'),
        'page_url': PAGE, 'manual_only': True, 'published': False,
        'status_label': '抖音资料已备 · 横封面待补' if pending_horizontal else ('发布资料已备 · 新音色待试听' if delivery_data.get('listening_review') != 'pass' and not delivery_data.get('user_acceptance') else '用户已确认 · 待你手动发布'), 'video_label': '中文视频',
        'cover_note': ('3:4竖封面已备；4:3横封面原生成任务超时、结果未知，尚未提供。'
                       if pending_horizontal else '4:3横版与3:4竖版为本期分别构图。') + '发布时查看封面预览，保留标题和两位主角。',
        'pending_assets': ['4:3横封面'] if pending_horizontal else [],
        'preview_url': selected['preview_url'],
        'selection': {'followup': 267 if delivery != '_internal/revision259/delivery.json' else 264,
                      'user_exact_words': '等你你所有的细节都处理完了，cover图片生成好了，给我publish url',
                      'scope': '制作手动发布资料；修复候选不代表已获实际听感确认。'},
        'quality_record': {'source': rel(TOPIC / delivery),
                           'actual_listening': delivery_data.get('listening_review', 'not_reviewed'), 'locked': False,
                           'known_audio_note': delivery_data.get('known_audio_issue', '既有原生声音疑点和实际听审记录保留。')},
    }
    if delivery_data.get('user_acceptance'):
        kit['selection'] = delivery_data['user_acceptance']
        kit['quality_record']['user_confirmation'] = delivery_data['user_acceptance']
    text = ['探索·胃｜抖音手动发布资料', '视频：stomach_h_pylori.zh.720p.mp4',
            '视频SHA256：' + digest, '', '标题', title, '', '完整简介与话题',
            description, '', ' '.join('#' + tag for tag in topics), '', '合集', platform['playlist']['title'],
            '', '首条评论（手动发布）', platform['comment'], '', '可选视频章节', chapters, '', '发布设置',
            *[row['label'] + '：' + row['value'] for row in settings], '', '参考来源',
            *[row['title'] + '\n' + row['url'] for row in sources]]
    (DEST / 'publish.txt').write_text('\n'.join(text) + '\n', encoding='utf-8-sig')
    write(DEST / 'package.json', kit)
    write(WORK / 'selection.json', kit['selection'] | {'video_sha256': digest})
    status = read(TOPIC / 'production_status.json')
    if 264 not in status['related_followups']:
        status['related_followups'].append(264)
    status['publishing264'] = {'page_url': PAGE, 'package': rel(DEST / 'package.json'),
        'video_sha256': digest, 'platform': 'douyin', 'manual_only': True, 'published': False,
        'pending_assets': kit['pending_assets'],
        'user_selection': rel(WORK / 'selection.json'), 'qc_records_unchanged': True}
    write(TOPIC / 'production_status.json', status)
    series_readme = TOPIC.parent / 'README.md'
    rows = series_readme.read_text(encoding='utf-8').splitlines()
    for index, row in enumerate(rows):
        if row.startswith('| t21 |'):
            marker = ' follow-up264：'
            base = row.split(marker, 1)[0].rstrip(' |')
            rows[index] = base + marker + '[抖音发布资料](' + PAGE + ')已备，含中文视频、可复制文案及3:4竖封面；' + ('4:3横封面生成超时待补；' if pending_horizontal else '4:3横封面已备；') + '未执行平台上传或发布。 |'
            break
    series_readme.write_text('\n'.join(rows) + '\n', encoding='utf-8')
    print(PAGE)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--allow-pending-horizontal', action='store_true')
    parser.add_argument('--delivery', default='_internal/revision259/delivery.json')
    args = parser.parse_args()
    main(args.allow_pending_horizontal, args.delivery)
