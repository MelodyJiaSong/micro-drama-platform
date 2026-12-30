from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT))
from tools.media_client import MediaClient
from tools.service_request import RequestLog

TOPIC = ROOT / 'ai_videos/edu_videos/tansuo/t21_h_pylori'
WORK = TOPIC / '_internal/revision259'


def main() -> None:
    client = MediaClient()
    for shot in ('V01', 'V04'):
        task = json.loads((WORK / f'{shot}_task.json').read_text(encoding='utf-8'))
        if task['status'] != 'completed':
            raise RuntimeError(f'{shot}尚未生成完成')
        folder = WORK / 'retake_asr' / shot
        folder.mkdir(parents=True, exist_ok=True)
        wav = folder / 'native.wav'
        if not wav.exists():
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(TOPIC / task['video']),
                            '-vn', '-ar', '16000', '-ac', '1', str(wav)], check=True)
        output = folder / 'transcript.json'
        if not output.exists():
            argv = ['transcribe', '--audio', str(wav), '--out', str(output), '--authorization',
                    '用户follow-up259要求修复这两镜原生读音和音色；仅经媒体服务远程ASR核对实际新音轨，无预期文本提示。']
            RequestLog(TOPIC).invoke('media_generation_service', 'creation transcribe', {'argv': argv},
                                     lambda: client.provider_cli('creation', argv))
        transcript = json.loads(output.read_text(encoding='utf-8'))
        print(shot, json.dumps(transcript.get('actual_transcription'), ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
