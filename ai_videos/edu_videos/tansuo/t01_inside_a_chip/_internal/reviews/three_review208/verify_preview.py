import hashlib
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[5]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
OUT = TOPIC / "reviews/three_review208/browser_verification"
PREVIEW = TOPIC / "previews/review208_zh/preview.json"
URL = "http://127.0.0.1:5174/episode-preview?path=edu_videos%2Ftansuo%2Ft01_inside_a_chip%2Fpreviews%2Freview208_zh"


def get(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.status, response.read(), response.headers


OUT.mkdir(parents=True, exist_ok=True)
notes = json.loads(PREVIEW.read_text(encoding="utf-8"))
query = urllib.parse.urlencode({"path": notes["video"]})
page_status, page_body, _ = get(URL)
media_status, media_body, media_headers = get(f"http://127.0.0.1:5174/api/media?{query}")
actual_sha = hashlib.sha256(media_body).hexdigest()
assert page_status == media_status == 200
assert actual_sha == notes["video_sha256"]
assert len(media_body) == (TOPIC.parents[2] / notes["video"]).stat().st_size
assert len(notes["items"]) == 30 and len(notes["chapters"]) == 7

result = {
    "url": URL,
    "verified_utc": datetime.now(timezone.utc).isoformat(),
    "page_http": page_status,
    "media_http": media_status,
    "media_content_type": media_headers.get("Content-Type"),
    "media_bytes": len(media_body),
    "video_sha256": actual_sha,
    "timeline_entries": 30,
    "shots": 29,
    "chapters": 7,
    "scope": "技术播放验证，不是独立视觉审查或真实听审",
    "seeks": [],
    "console_errors": [],
    "page_errors": [],
    "failed_responses": [],
}

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True, args=["--autoplay-policy=no-user-gesture-required"])
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    page.on("console", lambda msg: result["console_errors"].append(msg.text) if msg.type == "error" else None)
    page.on("pageerror", lambda error: result["page_errors"].append(str(error)))
    page.on("response", lambda response: result["failed_responses"].append({"status": response.status, "url": response.url}) if response.status >= 400 else None)
    page.goto(URL, wait_until="domcontentloaded", timeout=60000)
    video = page.locator(".ep-player video").first
    video.wait_for(state="visible", timeout=30000)
    page.wait_for_function("document.querySelector('.ep-player video').readyState >= 1", timeout=30000)
    initial = video.evaluate("v => ({src:v.currentSrc,duration:v.duration,currentTime:v.currentTime,paused:v.paused})")
    result["initial"] = initial
    src_path = urllib.parse.parse_qs(urllib.parse.urlparse(initial["src"]).query)["path"][0]
    assert src_path == notes["video"]
    assert abs(initial["duration"] - notes["duration"]) < 0.1
    assert initial["currentTime"] == 0 and initial["paused"]
    video.screenshot(path=str(OUT / "initial.png"))

    timeline = page.locator(".ep-shot-timeline button")
    assert timeline.count() == 30
    for index in (0, 4, 13, 24, 28, 29):
        expected = notes["items"][index]["t"] + 0.05
        timeline.nth(index).click()
        page.wait_for_timeout(500)
        state = video.evaluate("v => ({currentTime:v.currentTime,paused:v.paused,readyState:v.readyState})")
        label = page.locator(".ep-now-id").inner_text()
        assert expected <= state["currentTime"] < expected + 0.8, (index, state, expected)
        chapter = next(c for c in notes["chapters"] if c["id"] == notes["items"][index]["chapter"])
        assert f"Scene {notes['chapters'].index(chapter) + 1}" in label
        result["seeks"].append({"item": index + 1, "expected": expected, **state, "label": label})
        if index in (13, 24, 28, 29):
            video.screenshot(path=str(OUT / f"item_{index + 1:02d}.png"))
        video.evaluate("v => v.pause()")

    chapters = page.locator(".ep-scene-timeline button")
    assert chapters.count() == 7
    for index in (1, 6):
        expected = notes["chapters"][index]["t"] + 0.05
        chapters.nth(index).click()
        page.wait_for_timeout(400)
        current = video.evaluate("v => v.currentTime")
        assert expected <= current < expected + 0.8, (index, current, expected)
        result["seeks"].append({"chapter": index + 1, "expected": expected, "actual": current})
        video.evaluate("v => v.pause()")

    video.evaluate(f"v => {{v.currentTime = {notes['duration'] - 0.35}; v.play()}}")
    page.wait_for_function("document.querySelector('.ep-player video').ended", timeout=5000)
    result["ended"] = video.evaluate("v => ({currentTime:v.currentTime,duration:v.duration,ended:v.ended})")
    assert result["ended"]["ended"]
    unexpected = [row for row in result["failed_responses"] if "/api/scene-cuts?" not in row["url"] and "filming.json" not in row["url"]]
    result["expected_film_mode_fallbacks"] = result["failed_responses"]
    result["unexpected_responses"] = unexpected
    assert not unexpected and not result["page_errors"], {"console": result["console_errors"], "page": result["page_errors"], "responses": unexpected}
    browser.close()

(OUT / "browser_verification.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
