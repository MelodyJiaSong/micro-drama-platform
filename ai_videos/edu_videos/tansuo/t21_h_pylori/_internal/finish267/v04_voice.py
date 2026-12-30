from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT))
from tools.edu_native_video import NativeVideoProduction, Segment
from tools.production_checklist import ProductionChecklist

TOPIC = ROOT / 'ai_videos/edu_videos/tansuo/t21_h_pylori'
WORK = TOPIC / '_internal/finish267'
REFERENCE = TOPIC / 'audio/references/finish267/lin_v03_zh.wav'
TASK = WORK / 'V04_second_task.json'


class RevisedSegment(Segment):
    @property
    def folder(self) -> Path:
        return Path('renders/finish267/retakes/V04/zh/segment_01')


class VoiceRevision(NativeVideoProduction):
    def references(self, segment: Segment):
        images, voices = super().references(segment)
        if segment.shot == 'V04' and segment.lang == 'zh':
            voices = {'林': REFERENCE}
        return images, voices

    def prompt(self, segment: Segment) -> str:
        result = super().prompt(segment)
        if segment.shot != 'V04' or segment.lang != 'zh':
            return result
        result = result.replace('林自己建立视频的中文原声', '林在相邻已采用镜头V03中的中文原声')
        result += ('\n本次为用户follow-up268指出的S2 st2音色不一致的第二次原生修复。'
            '@音频1直接取自紧邻V03中林说话的原音，是本镜唯一声音参考；'
            '务必沿用这位女性的同一音色、音高、共鸣、口音、自然停连与语气，让前后镜头听起来是同一个人连续讲解。'
            '不要换成男旁白、陌生女声、播音腔或低沉合成声；不复述参考录音中的句子。'
            '只自然说本镜原定中文台词，画面没有说话人物，不生成字幕、标题、文字或配乐。'
            '黏液读nián yè；碳酸氢盐读tàn suān qīng yán，最后一字是第二声的“盐”，不是“碱”。'
            '发音说明只指导读音，不读出说明内容。\n')
        return result


def prepare_reference() -> None:
    REFERENCE.parent.mkdir(parents=True, exist_ok=True)
    source = TOPIC / 'renders/production720p/V03/zh/segment_01/video.mp4'
    if not REFERENCE.exists():
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '4.128', '-i', str(source), '-t', '5.86',
                        '-vn', '-ac', '1', '-ar', '48000', '-c:a', 'pcm_s24le', str(REFERENCE)], check=True)
    evidence = {'followup': 268, 'source_shot': 'V03', 'source': source.relative_to(TOPIC).as_posix(),
        'source_sha256': hashlib.file_digest(source.open('rb'), 'sha256').hexdigest(),
        'source_in': 4.128, 'source_out': 9.988, 'reference': REFERENCE.relative_to(TOPIC).as_posix(),
        'reference_sha256': hashlib.file_digest(REFERENCE.open('rb'), 'sha256').hexdigest(),
        'speaker': '林', 'alignment_evidence': '_internal/reviews/native_media/zh-657fdd0f6114/transcript.json',
        'reason': '该段真实ASR为林speaker_1，已排除凯的说话区间；参考直接取邻镜源片原音，未用TTS。'}
    NativeVideoProduction.save(WORK / 'v04_reference.json', evidence)


def main(action: str) -> None:
    prepare_reference()
    production = VoiceRevision(TOPIC)
    original = next(s for s in production.segments() if s.shot == 'V04' and s.lang == 'zh')
    segment = RevisedSegment(**original.__dict__)
    folder = TOPIC / segment.folder
    folder.mkdir(parents=True, exist_ok=True)
    task = production.load(TASK) if TASK.exists() else {'key': segment.key, 'shot': 'V04', 'lang': 'zh',
        'segment': 1, 'duration_s': segment.duration, 'status': 'pending', 'followup': 268,
        'authorization': '用户要求所有细节处理完再交publish，实际试听后再次指出S2 st2音色不一致；仅做该镜第二次原生修复。',
        'retry_of': '20449cab-f0ed-4ea1-8ad1-404e887c94e9'}
    if action == 'submit' and task['status'] == 'pending' and not task.get('submit_id'):
        ProductionChecklist().gate(TOPIC)
        (folder / 'prompt.txt').write_text(production.prompt(segment), encoding='utf-8')
        production.submit(segment, task)
        production.save(TASK, task)
    if action == 'poll' and task.get('submit_id') and task['status'] not in {'completed', 'failed'}:
        production.query(segment, task)
        production.save(TASK, task)
    print(json.dumps({k: task.get(k) for k in ['status', 'submit_id', 'credit_count', 'error']}, ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['submit', 'poll', 'status'])
    main(parser.parse_args().action)
