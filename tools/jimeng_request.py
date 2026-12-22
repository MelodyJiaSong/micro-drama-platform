"""HTTP compatibility client. Implementation: media_generation_service."""
from pathlib import Path
import sys
if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
MODES = ("image", "video", "avatar", "action")
OPTIONS = {
    "image": {"text", "ratio", "resolution", "quality", "count", "negative_prompt", "seed"},
    "video": {"text", "duration_s", "ratio", "seed"},
    "avatar": {"image", "audio", "text", "seed"},
    "action": {"image", "template_id", "duration_s", "seed"},
}
RATIOS = {"1:1": 1, "3:4": 2, "16:9": 3, "4:3": 4, "9:16": 5, "2:3": 6, "3:2": 7, "21:9": 8}
MODEL_KEYS = {"image": "jimeng_smart_image_v1", "video": "dreamina_seedance_45_pro",
    "avatar": "dreamina_lib_sync_image_quick_1.5", "action": "dreamina_imitator_m20"}
_MODULE = 'jimeng_request'
def api_key():
    return "managed-by-media-service"
def __getattr__(name):
    if name.startswith('__'): raise AttributeError(name)
    return lambda *args, **kwargs: MediaClient().provider(_MODULE, name, args, kwargs)
def main():
    result=MediaClient().provider_cli(_MODULE, sys.argv[1:])
    print(result.get('stdout',''),end='')
    print(result.get('stderr',''),end='',file=sys.stderr)
    return result.get('returncode',0)

if __name__ == "__main__":
    raise SystemExit(main())
