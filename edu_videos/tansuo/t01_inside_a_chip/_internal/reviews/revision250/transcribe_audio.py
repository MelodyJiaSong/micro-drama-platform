import os
from pathlib import Path

from tools.media_client import MediaClient
from tools.service_request import RequestLog

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
REVIEW_NUMBER = os.environ.get("CHIP_REVISION", "review250").removeprefix("review")
AUDIO = TOPIC / f"audio/reference{REVIEW_NUMBER}/preview.m4a"
TARGET = TOPIC / f"audio/reference{REVIEW_NUMBER}/asr/transcript.json"
AUTHORIZATION = "用户要求修订芯片内容并生成当前中文整集预览；远程ASR仅用于当前配音技术检查，不代替真实听审"

if TARGET.exists():
    raise SystemExit(f"已有转写记录，先核对恢复，不自动重提：{TARGET}")
TARGET.parent.mkdir(parents=True, exist_ok=True)
argv = [
    "transcribe", "--audio", str(AUDIO), "--out", str(TARGET),
    "--authorization", AUTHORIZATION,
]
client = MediaClient()
log = RequestLog(TOPIC)
result = log.invoke(
    "media_generation_service", "creation transcribe", {"argv": argv},
    lambda: client.provider_cli("creation", argv),
)
print(result)
