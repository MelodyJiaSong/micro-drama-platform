from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT))
from tools.edu_native_video import NativeVideoProduction, Segment
from tools.production_checklist import ProductionChecklist

TOPIC = ROOT / 'ai_videos/edu_videos/tansuo/t21_h_pylori'
WORK = TOPIC / '_internal/revision259'


class RevisionSegment(Segment):
    @property
    def folder(self) -> Path:
        return Path('renders/revision259/retakes') / self.shot / self.lang / f'segment_{self.number:02d}'


class Retake(NativeVideoProduction):
    def __init__(self, shot: str):
        super().__init__(TOPIC)
        self.shot = shot

    def prompt(self, segment: Segment) -> str:
        text = super().prompt(segment)
        if segment.shot != self.shot or segment.lang != 'zh':
            return text
        if self.shot == 'V01':
            text += ('\n本次为follow-up259的S1 st1原生读音修复。林必须完整清晰地说“幽门螺杆菌”：'
                     '幽yōu、门mén、螺luó、杆gǎn、菌jūn，合读yōu mén luó gǎn jūn。'
                     '“杆”为第三声，“菌”为第一声，不读guān或jùn，不吞最后一个音节。'
                     '发声提示只用于读音，不读出拼音或提示语。凯仍只说自己的第一句。\n')
        else:
            text += ('\n本次为follow-up259的S2 st2林音色修复。整段只有林的中文女性画外音。'
                     '@音频1是唯一的声音身份依据，严格保持这位女性原声的音高、共鸣、音色、口音与自然语气；'
                     '不能变成男性旁白、另一位女声、播音腔或低沉合成声。'
                     '黏液读nián yè，碳酸氢盐读tàn suān qīng yán；不读碳酸钙剂。'
                     '画面只保留原黏膜剖面，不出现说话人物、文字、标题、提示卡或字幕。\n')
        return text


def state_path(shot: str) -> Path:
    return WORK / f'{shot}_task.json'


def run(action: str) -> None:
    if action == 'submit':
        ProductionChecklist().gate(TOPIC)
    reference_audit = {}
    for shot in ('V01', 'V04'):
        production = Retake(shot)
        original = next(s for s in production.segments() if s.shot == shot and s.lang == 'zh')
        segment = RevisionSegment(**original.__dict__)
        folder = TOPIC / segment.folder
        folder.mkdir(parents=True, exist_ok=True)
        task_file = state_path(shot)
        task = production.load(task_file) if task_file.exists() else {
            'key': segment.key, 'shot': shot, 'lang': 'zh', 'segment': 1,
            'duration_s': segment.duration, 'status': 'pending', 'followup': 259,
            'authorization': '用户明确指出S1 st1发音错误、S2 st2声音不一致并要求修复；沿用437的720p正片授权，仅修这两镜。',
        }
        images, voices = production.references(segment)
        reference_audit[shot] = {'voices': {name: {'path': str(path.relative_to(ROOT)),
            'sha256': hashlib.file_digest(path.open('rb'), 'sha256').hexdigest()}
            for name, path in voices.items()}, 'images': [str(p.relative_to(ROOT)) for p in images]}
        if action == 'submit' and task['status'] == 'pending' and not task.get('submit_id'):
            (folder / 'prompt.txt').write_text(production.prompt(segment), encoding='utf-8')
            production.submit(segment, task)
            production.save(task_file, task)
        elif action == 'poll' and task.get('submit_id') and task['status'] not in {'completed', 'failed'}:
            production.query(segment, task)
            production.save(task_file, task)
        print(json.dumps({k: task.get(k) for k in ['key', 'status', 'submit_id', 'credit_count', 'error']}, ensure_ascii=False), flush=True)
    NativeVideoProduction.save(WORK / 'reference_audit.json', reference_audit)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['submit', 'poll', 'status'])
    run(parser.parse_args().action)
