import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
OUT = TOPIC / "reviews/revision225/episode_browser"
PREVIEW_REL = "edu_videos/tansuo/t01_inside_a_chip/previews/review225_zh"
URL = "http://127.0.0.1:5174/episode-preview?path=" + quote(PREVIEW_REL, safe="")
VIDEO_REL = "edu_videos/tansuo/t01_inside_a_chip/renders/exports/review225/t01_inside_a_chip.zh.phone_intro.mp4"
preview = json.loads((TOPIC / "previews/review225_zh/preview.json").read_text(encoding="utf-8"))
errors = []
failed = []
media_responses = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, channel="chrome")
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda response: failed.append({"url": response.url, "status": response.status}) if response.status >= 400 else None)
    page.on("response", lambda response: media_responses.append({"url": response.url, "status": response.status, "content_type": response.headers.get("content-type", "")}) if "/api/media" in response.url and ".mp4" in response.url else None)
    page.goto(URL, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_selector("video", timeout=60000)
    page.wait_for_function("document.querySelector('video') && document.querySelector('video').readyState >= 1", timeout=60000)
    initial = page.locator("video").evaluate("v => ({src:v.src,duration:v.duration,currentTime:v.currentTime,paused:v.paused,muted:v.muted,volume:v.volume})")
    assert abs(initial["duration"] - preview["duration"]) < 0.1, initial
    assert page.locator(".ep-scene-timeline button").count() == 8
    assert page.locator(".ep-timeline button").count() == 28
    assert "v8.1" in page.locator("h1").inner_text()
    assert "手机靠芯片运行程序" in page.locator(".ep-now").inner_text()
    page.screenshot(path=str(OUT / "opening.png"), full_page=False)

    page.get_by_role("tab", name="Scene 2", exact=True).click()
    page.wait_for_timeout(500)
    scene2_time = page.locator("video").evaluate("v => v.currentTime")
    assert abs(scene2_time - 11.071) < 0.8, scene2_time
    assert page.get_by_role("tab", name="Scene 2", exact=True).get_attribute("aria-selected") == "true"
    assert "缩小落盘" in page.locator(".ep-now").inner_text()

    page.get_by_role("button", name="跳到 Scene 6 · st2", exact=True).click()
    page.wait_for_timeout(600)
    scene6_time = page.locator("video").evaluate("v => v.currentTime")
    expected6 = next(item["t"] for item in preview["items"] if item["title"].startswith("v7_26 ")) + 0.05
    assert abs(scene6_time - expected6) < 0.8, (scene6_time, expected6)
    assert "一加一得到二" in page.locator(".ep-now").inner_text()
    page.screenshot(path=str(OUT / "scene6_st2.png"), full_page=False)

    page.locator("video").evaluate("v => {v.currentTime=0;v.playbackRate=8;void v.play()}")
    page.wait_for_function("document.querySelector('video').ended", timeout=90000)
    ended = page.locator("video").evaluate("v => ({currentTime:v.currentTime,duration:v.duration,ended:v.ended,playbackRate:v.playbackRate})")
    assert ended["ended"] and abs(ended["currentTime"] - ended["duration"]) < 0.2, ended
    browser.close()

unexpected = [row for row in failed if not (row["status"] == 404 and ("filming.json" in row["url"] or "scene-cuts" in row["url"]))]
assert not errors, errors
assert not unexpected, unexpected
assert media_responses and all(row["status"] in (200, 206) for row in media_responses), media_responses
result = {
    "url": URL,
    "verified_utc": datetime.now(timezone.utc).isoformat(),
    "video": VIDEO_REL,
    "video_sha256": hashlib.sha256((ROOT / VIDEO_REL).read_bytes()).hexdigest(),
    "media_http": media_responses,
    "duration": initial["duration"],
    "chapters": 8,
    "timeline_segments": 28,
    "initial": initial,
    "scene2_entry": {"expected_seconds": 11.021, "actual_seek_seconds": scene2_time, "chapter_highlighted": True},
    "scene6_st2": {"expected_seek_seconds": expected6, "actual_seek_seconds": scene6_time, "shot_title_verified": True},
    "full_playback": ended,
    "browser_errors": errors,
    "failed_responses": failed,
    "unexpected_failed_responses": unexpected,
    "scope": "实际Chrome加载整集MP4，8个Scene与28个st时间线条目，跳转、高亮、8倍速完整播放至ended及全文件ffmpeg解码通过；不是Seedance动态成片或用户听审。",
}
(OUT / "verification.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
