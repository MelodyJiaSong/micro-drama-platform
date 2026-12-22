import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT))

from tools.media_client import MediaClient
from tools.service_request import RequestLog

TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
AUDIO = TOPIC / "audio/reference222/preview.m4a"
OUT = TOPIC / "audio/reference222/asr/transcript.json"
AUTHORIZATION = "用户follow-up 220要求修改芯片整集并试听；远程ASR仅核对当前音频文本，不代替真实听审"

if OUT.exists():
    raise SystemExit(f"已有转写记录，不能自动重提：{OUT}")
OUT.parent.mkdir(parents=True, exist_ok=True)
client = MediaClient()
log = RequestLog(TOPIC)
argv = ["transcribe", "--audio", str(AUDIO), "--out", str(OUT), "--authorization", AUTHORIZATION]
log.invoke("media_generation_service", "creation transcribe", {"argv": argv},
           lambda: client.provider_cli("creation", argv))
result = json.loads(OUT.read_text(encoding="utf-8-sig"))
source_sha = hashlib.sha256(AUDIO.read_bytes()).hexdigest()
assert result.get("http_status") == 200 and result.get("source_sha256") == source_sha
assert result.get("actual_transcription", {}).get("text", "").strip()
print(json.dumps({"transcript": str(OUT), "source_sha256": source_sha,
                  "characters": len(result["actual_transcription"]["text"])}, ensure_ascii=False, indent=2))
