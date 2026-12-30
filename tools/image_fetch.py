"""图片工具显式选择 ElevenLabs 后使用的媒体服务客户端。"""

from pathlib import Path

if __name__ == "__main__":
    raise SystemExit("请使用对应的资产出图工具选择引擎和登记目标。")

from tools.image_engine import SCENE_MODEL as DEFAULT_MODEL
from tools.media_client import MediaClient

__all__ = ["DEFAULT_MODEL", "api_key", "inline", "create", "wait_download"]
_MODULE = "image_fetch"


def api_key() -> str:
    # 服务端协议保留这个位置。凭据仅由媒体服务持有。
    return "managed-by-media-service"


def inline(path: Path):
    return MediaClient().provider(_MODULE, "inline", (path,), {})


def create(key: str, prompt: str, *, target: Path, **options):
    return MediaClient().provider(_MODULE, "create", (key, prompt), {"target": target, **options})


def wait_download(key: str, generation_id: str, destination: Path):
    return MediaClient().provider(_MODULE, "wait_download", (key, generation_id, destination), {})
