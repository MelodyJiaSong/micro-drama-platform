import base64
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(r"C:/workspace/micro-drama-platform/edu_videos/tansuo/t01_inside_a_chip/reviews/native189/actual_review")
CAP = OUT / "browser_screencast_frames"
TMP = OUT / "tmp"
for d in (OUT, CAP, TMP):
    d.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"] = str(TMP)
os.environ["TMP"] = str(TMP)
URL = "http://127.0.0.1:5174/episode-preview?path=edu_videos%2Ftansuo%2Ft01_inside_a_chip%2Fpreviews%2Fpilot_zh"
result = {
    "url": URL,
    "started_utc": datetime.now(timezone.utc).isoformat(),
    "method": "Second full continuous headed-Chrome playback with Chrome DevTools Protocol Page.startScreencast; browser page only; playbackRate=1; no seeking; muted=false; volume=1; loop=false",
    "frames": [],
    "samples": [],
    "media_events": [],
    "external_requests_blocked": [],
}
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=False, args=["--autoplay-policy=no-user-gesture-required"])
    result["browser_version"] = browser.version
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    def guard(route):
        u = route.request.url
        if u.startswith("http://127.0.0.1:5174/") or u.startswith("http://localhost:5174/") or u.startswith("blob:") or u.startswith("data:"):
            route.continue_()
        else:
            result["external_requests_blocked"].append(u)
            route.abort()
    page.route("**/*", guard)
    page.goto(URL, wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1000)
    video = page.locator("video").first
    initial = video.evaluate("v => ({currentTime:v.currentTime,duration:v.duration,paused:v.paused,ended:v.ended,muted:v.muted,volume:v.volume,playbackRate:v.playbackRate,loop:v.loop,readyState:v.readyState})")
    result["initial"] = initial
    if initial["currentTime"] != 0 or not initial["paused"]:
        raise RuntimeError(f"Unexpected initial state: {initial}")
    video.evaluate("""v => {
      window.__mediaEvents = [];
      for (const name of ['play','playing','pause','ended','seeking','seeked','ratechange','volumechange','waiting','stalled','error']) {
        v.addEventListener(name, () => window.__mediaEvents.push({name,currentTime:v.currentTime,wall:performance.now(),paused:v.paused,ended:v.ended,muted:v.muted,volume:v.volume,playbackRate:v.playbackRate}));
      }
      v.playbackRate=1; v.muted=false; v.volume=1; v.loop=false;
    }""")
    cdp = context.new_cdp_session(page)
    capture_wall_zero = time.monotonic()
    def on_frame(params):
        idx = len(result["frames"])
        name = f"frame_{idx:05d}.jpg"
        (CAP / name).write_bytes(base64.b64decode(params["data"]))
        result["frames"].append({"file": name, "received_elapsed": time.monotonic()-capture_wall_zero, "sessionId": params["sessionId"]})
        cdp.send("Page.screencastFrameAck", {"sessionId": params["sessionId"]})
    cdp.on("Page.screencastFrame", on_frame)
    cdp.send("Page.startScreencast", {"format":"jpeg","quality":90,"maxWidth":1440,"maxHeight":1000,"everyNthFrame":1})
    page.wait_for_timeout(300)
    result["play_wall_start_utc"] = datetime.now(timezone.utc).isoformat()
    wall_start = time.monotonic()
    video.evaluate("v => v.play()")
    next_sample = 0.0
    final = None
    while time.monotonic()-wall_start < 35:
        state = video.evaluate("v => ({currentTime:v.currentTime,duration:v.duration,paused:v.paused,ended:v.ended,muted:v.muted,volume:v.volume,playbackRate:v.playbackRate,readyState:v.readyState})")
        elapsed = time.monotonic()-wall_start
        if elapsed >= next_sample:
            result["samples"].append({"wall_elapsed":elapsed,**state})
            next_sample = elapsed+0.1
        if state["ended"]:
            final = state
            break
        page.wait_for_timeout(10)
    result["play_wall_end_utc"] = datetime.now(timezone.utc).isoformat()
    result["wall_duration"] = time.monotonic()-wall_start
    result["final"] = final
    result["media_events"] = page.evaluate("window.__mediaEvents")
    result["seek_event_count"] = sum(1 for e in result["media_events"] if e["name"] in ("seeking","seeked"))
    page.wait_for_timeout(200)
    cdp.send("Page.stopScreencast")
    context.close()
    browser.close()
result["completed_utc"] = datetime.now(timezone.utc).isoformat()
(OUT / "playback_log_browser_capture.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
lines = ["ffconcat version 1.0"]
for i, frame in enumerate(result["frames"]):
    lines.append(f"file '{frame['file']}'")
    if i+1 < len(result["frames"]):
        duration = max(0.001, result["frames"][i+1]["received_elapsed"]-frame["received_elapsed"])
    else:
        duration = 0.1
    lines.append(f"duration {duration:.6f}")
if result["frames"]:
    lines.append(f"file '{result['frames'][-1]['file']}'")
(CAP / "timeline.ffconcat").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"initial":result["initial"],"final":result["final"],"wall_duration":result["wall_duration"],"frame_count":len(result["frames"]), "seek_event_count":result["seek_event_count"],"external_requests_blocked":result["external_requests_blocked"]},ensure_ascii=True,indent=2))
