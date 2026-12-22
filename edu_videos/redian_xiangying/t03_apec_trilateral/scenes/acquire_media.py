from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import urllib.request

TOPIC = Path(__file__).resolve().parents[1]


def probe(path: Path) -> dict:
    result = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
        "-of", "json", str(path)
    ], check=True, capture_output=True, text=True, encoding="utf-8")
    return json.loads(result.stdout)


def download(entry: dict) -> dict:
    out = TOPIC / entry["local"]
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists():
        if entry["kind"] == "video":
            subprocess.run([
                "ffmpeg", "-v", "error", "-y", "-rw_timeout", "30000000", "-reconnect", "1",
                "-reconnect_streamed", "1", "-reconnect_delay_max", "10", "-i", entry["url"],
                "-map", "0:v:0", "-map", "0:a:0?", "-c", "copy", "-movflags", "+faststart",
                str(out.with_suffix(".tmp.mp4"))
            ], check=True, timeout=180)
            out.with_suffix(".tmp.mp4").replace(out)
        else:
            request = urllib.request.Request(entry["url"], headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=60) as response:
                data = response.read()
            out.write_bytes(data)
    data = out.read_bytes()
    result = {k: v for k, v in entry.items() if k != "url"}
    result["url"] = entry["page"]
    result["download_url"] = entry["url"]
    result["bytes"] = len(data)
    result["sha256"] = hashlib.sha256(data).hexdigest()
    result["downloaded"] = "2026-11-21"
    result["media_info"] = probe(out)
    result["used"] = []
    print(entry["id"], len(data), flush=True)
    return result


def main() -> None:
    source = json.loads((TOPIC / "assets/media_sources.json").read_text(encoding="utf-8"))
    items, failures = [], []
    for entry in source["items"]:
        try:
            items.append(download(entry))
        except (OSError, subprocess.SubprocessError) as exc:
            failures.append({"id": entry["id"], "error": str(exc)[-500:]})
            print("FAILED", entry["id"], str(exc)[-300:], flush=True)
    ledger = {
        "note": "热点相迎素材台账。真实新闻素材按系列README §4使用；每条记录来源、下载地址、哈希与使用区间。",
        "items": items,
        "failures": failures,
    }
    (TOPIC / "media_ledger.json").write_text(
        json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    if failures:
        raise SystemExit("未下载：" + ", ".join(x["id"] for x in failures))


if __name__ == "__main__":
    main()
