import json
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[6]
sys.path.insert(0,str(ROOT))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
TOPIC=ROOT/'ai_videos/edu_videos/tansuo/t21_h_pylori'
WORK=TOPIC/'_internal/english_delivery270'
for shot in ('V17','V19','V26'):
    dest=WORK/'raw_asr'/shot
    dest.mkdir(parents=True,exist_ok=True)
    source=TOPIC/f'renders/production720p/{shot}/en/segment_01/video.mp4'
    audio=dest/'native.wav'
    if not audio.exists():
        subprocess.run(['ffmpeg','-y','-v','error','-i',str(source),'-vn','-ac','1','-ar','16000',str(audio)],check=True)
    output=dest/'transcript.json'
    if not output.exists():
        argv=['transcribe','--audio',str(audio),'--out',str(output),'--authorization','用户follow-up270制作英文版，定位英文成片bismuth疑点与结尾截句，远程核对原始片源，不提供预期文本。']
        RequestLog(TOPIC).invoke('media_generation_service','creation transcribe',{'argv':argv},lambda:MediaClient().provider_cli('creation',argv))
    result=json.loads(output.read_text(encoding='utf-8'))
    assert result['http_status']==200
    print(shot,result['actual_transcription']['text'],flush=True)
