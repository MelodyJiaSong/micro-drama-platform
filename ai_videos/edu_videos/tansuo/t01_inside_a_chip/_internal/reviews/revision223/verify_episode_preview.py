import hashlib
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
PREVIEW_DIR = TOPIC / "previews/review223_zh"
OUT = TOPIC / "reviews/revision223/episode_browser"
OUT.mkdir(parents=True, exist_ok=True)
URL = "http://127.0.0.1:5174/episode-preview?path=edu_videos%2Ftansuo%2Ft01_inside_a_chip%2Fpreviews%2Freview223_zh"
notes = json.loads((PREVIEW_DIR / "preview.json").read_text(encoding="utf-8"))
assert len(notes["items"]) == 35 and len(notes["chapters"]) == 8
media_url = "http://127.0.0.1:5174/api/media?" + urllib.parse.urlencode({"path": notes["video"]})
with urllib.request.urlopen(media_url, timeout=60) as response:
    media_status = response.status
    media_headers = response.headers
    media_body = response.read()
assert media_status == 200
assert hashlib.sha256(media_body).hexdigest() == notes["video_sha256"]
assert hashlib.sha256(media_body).hexdigest() == hashlib.sha256((ROOT / notes["video"]).read_bytes()).hexdigest()

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True, args=["--autoplay-policy=no-user-gesture-required"])
    page = browser.new_page(viewport={"width": 1440, "height": 1100})
    errors = []
    failed_responses = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda response: failed_responses.append({"url": response.url, "status": response.status})
            if response.status >= 400 else None)
    page.goto(URL, wait_until="domcontentloaded", timeout=60000)
    video = page.locator("video").first
    video.wait_for(state="visible", timeout=30000)
    page.wait_for_function("document.querySelector('video').readyState >= 1", timeout=30000)
    initial = video.evaluate("v => ({src:v.currentSrc,duration:v.duration,currentTime:v.currentTime,paused:v.paused,muted:v.muted,volume:v.volume})")
    assert abs(initial["duration"] - notes["duration"]) < 0.1
    assert initial["currentTime"] == 0 and initial["paused"] and not initial["muted"]
    src_path = urllib.parse.parse_qs(urllib.parse.urlparse(initial["src"]).query)["path"][0]
    assert src_path == notes["video"]
    assert page.locator(".ep-timeline .ep-seg").count() == 35
    assert page.get_by_role("tab").count() == 8
    video.evaluate("v => {v.currentTime = 0.2; v.play()}")
    page.wait_for_timeout(500)
    assert "Scene 1 · st1" in page.locator(".ep-now-id").inner_text()
    page.screenshot(path=str(OUT / "opening.png"), full_page=False)
    video.evaluate("v => v.pause()")

    page.get_by_role("tab", name="Scene 6", exact=True).click()
    page.wait_for_timeout(250)
    segments = page.locator(".ep-timeline .ep-seg")
    target_index = next(index for index, item in enumerate(notes["items"]) if item["title"].startswith("v7_26"))
    target = notes["items"][target_index]
    segments.nth(target_index).click()
    page.wait_for_timeout(500)
    middle = video.evaluate("v => ({currentTime:v.currentTime,paused:v.paused,readyState:v.readyState})")
    assert abs(middle["currentTime"] - (target["t"] + 0.05)) < 0.8
    assert "Scene 6 · st2" in page.locator(".ep-now-id").inner_text()
    assert segments.nth(target_index).get_attribute("aria-current") == "step"
    page.screenshot(path=str(OUT / "scene6_st2.png"), full_page=False)
    video.evaluate("v => v.pause()")

    page.get_by_role("tab", name="Scene 2", exact=True).click()
    page.wait_for_timeout(250)
    assert abs(video.evaluate("v => v.currentTime") - (notes["chapters"][1]["t"] + 0.05)) < 0.8
    assert "Scene 2 · st1" in page.locator(".ep-now-id").inner_text()
    video.evaluate("v => v.pause()")

    segments.nth(len(notes["items"]) - 1).click()
    page.wait_for_timeout(250)
    video.evaluate(f"v => {{v.currentTime = {notes['duration'] - 0.35}; v.play()}}")
    page.wait_for_function("document.querySelector('video').ended", timeout=5000)
    ended = video.evaluate("v => ({currentTime:v.currentTime,duration:v.duration,ended:v.ended})")
    assert ended["ended"]
    expected_optional_404 = [row for row in failed_responses
                             if ("/api/file?" in row["url"] and row["url"].endswith("filming.json"))
                             or "/api/scene-cuts?" in row["url"]]
    unexpected_responses = [row for row in failed_responses if row not in expected_optional_404]
    assert not errors and not unexpected_responses, {"errors": errors, "responses": unexpected_responses}
    browser.close()

result = {
    "url": URL, "verified_utc": datetime.now(timezone.utc).isoformat(),
    "video": notes["video"], "video_sha256": notes["video_sha256"],
    "media_http": media_status, "media_content_type": media_headers.get("Content-Type"),
    "duration": notes["duration"], "chapters": 8, "timeline_segments": 35,
    "initial": initial, "scene6_st2": {"target": target, "actual": middle},
    "scene2_entry_verified": True, "ended": ended,
    "browser_errors": errors, "failed_responses": unexpected_responses,
    "expected_optional_404": expected_optional_404,
    "scope": "整集静帧配音MP4、scene/shot进度条、实际播放与跳转技术验证；不是Seedance动态成片或用户听审"
}
(OUT / "verification.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
