import hashlib
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
OUT = TOPIC / "reviews/revision221/audio_browser"
URL = "http://127.0.0.1:5174/episode-preview?path=edu_videos%2Ftansuo%2Ft01_inside_a_chip&audio=1"


def get(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.status, response.read(), response.headers


OUT.mkdir(parents=True, exist_ok=True)
notes = json.loads((TOPIC / "audio_preview.json").read_text(encoding="utf-8"))
query = urllib.parse.urlencode({"path": notes["audio"]})
page_status, _, _ = get(URL)
media_status, media_body, media_headers = get(f"http://127.0.0.1:5174/api/media?{query}")
actual_sha = hashlib.sha256(media_body).hexdigest()
assert page_status == media_status == 200
assert len(notes["items"]) == 35 and len(notes["chapters"]) == 8

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True, args=["--autoplay-policy=no-user-gesture-required"])
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(URL, wait_until="domcontentloaded", timeout=60000)
    audio = page.locator("audio").first
    audio.wait_for(state="visible", timeout=30000)
    page.wait_for_function("document.querySelector('audio').readyState >= 1", timeout=30000)
    initial = audio.evaluate("a => ({src:a.currentSrc,duration:a.duration,currentTime:a.currentTime,paused:a.paused})")
    assert abs(initial["duration"] - notes["duration"]) < 0.1
    src_path = urllib.parse.parse_qs(urllib.parse.urlparse(initial["src"]).query)["path"][0]
    assert src_path == notes["audio"]
    assert initial["currentTime"] == 0 and initial["paused"]
    first_chapter_end = next(item["t"] for item in notes["chapters"] if item["id"] == "c02")
    assert first_chapter_end < 20
    target = next(item["t"] for item in notes["items"] if item["title"].startswith("v7_26")) + 0.2
    audio.evaluate(f"a => {{a.currentTime = {target}; a.play()}}")
    page.wait_for_timeout(700)
    playing = audio.evaluate("a => ({currentTime:a.currentTime,paused:a.paused,readyState:a.readyState})")
    assert playing["currentTime"] >= target and not playing["paused"]
    audio.evaluate("a => a.pause()")
    audio.evaluate(f"a => {{a.currentTime = {notes['duration'] - 0.3}; a.play()}}")
    page.wait_for_function("document.querySelector('audio').ended", timeout=5000)
    ended = audio.evaluate("a => ({currentTime:a.currentTime,duration:a.duration,ended:a.ended})")
    assert ended["ended"] and not errors
    browser.close()

result = {
    "url": URL, "verified_utc": datetime.now(timezone.utc).isoformat(),
    "page_http": page_status, "media_http": media_status,
    "media_content_type": media_headers.get("Content-Type"), "media_bytes": len(media_body),
    "audio_sha256": actual_sha, "timeline_entries": 35, "chapters": 8,
    "intro_seconds_before_c02": first_chapter_end,
    "initial": initial, "c06_play": playing, "ended": ended,
    "scope": "音频页面与媒体技术验证，不是用户真实听审或发音验收"
}
assert actual_sha == hashlib.sha256((ROOT / notes["audio"]).read_bytes()).hexdigest()
(OUT / "verification.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
