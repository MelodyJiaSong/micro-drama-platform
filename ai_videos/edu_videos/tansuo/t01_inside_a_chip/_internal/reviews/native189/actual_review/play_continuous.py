import json
import os
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(r"C:/workspace/micro-drama-platform/edu_videos/tansuo/t01_inside_a_chip/reviews/native189/actual_review")
FRAMES = OUT / "frames"
RECORDINGS = OUT / "recordings"
TMP = OUT / "tmp"
for d in (OUT, FRAMES, RECORDINGS, TMP):
    d.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"] = str(TMP)
os.environ["TMP"] = str(TMP)
URL = "http://127.0.0.1:5174/episode-preview?path=edu_videos%2Ftansuo%2Ft01_inside_a_chip%2Fpreviews%2Fpilot_zh"
TARGETS = [0.5, 1.0, 2.0, 3.0, 3.5, 4.0, 4.75, 5.0, 5.25, 6.0, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 11.0, 12.0, 13.0, 13.2, 13.4, 13.6, 13.8, 14.0]
RECORDING = RECORDINGS / "continuous_desktop.mp4"

result = {
    "url": URL,
    "started_utc": datetime.now(timezone.utc).isoformat(),
    "method": "Headed local Google Chrome via Playwright; native HTMLVideoElement.play(); playbackRate=1; no seeking; muted=false; volume=1; loop=false; local ffmpeg gdigrab continuous desktop recording",
    "audio_perception": "Browser audio was not muted, but this review tool provides no real-time auditory perception; no ASR or subtitle listening substitute used.",
    "recording": "recordings/continuous_desktop.mp4",
    "external_requests_blocked": [],
    "console": [],
    "page_errors": [],
    "captures": [],
    "samples": [],
    "media_events": [],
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
    page.on("console", lambda msg: result["console"].append({"type": msg.type, "text": msg.text}))
    page.on("pageerror", lambda err: result["page_errors"].append(str(err)))
    page.goto(URL, wait_until="networkidle", timeout=60000)
    page.bring_to_front()
    page.wait_for_timeout(1000)
    video = page.locator("video").first
    video.scroll_into_view_if_needed()
    initial = video.evaluate("""v => ({src:v.currentSrc,duration:v.duration,currentTime:v.currentTime,paused:v.paused,ended:v.ended,muted:v.muted,volume:v.volume,playbackRate:v.playbackRate,loop:v.loop,readyState:v.readyState,networkState:v.networkState})""")
    result["initial"] = initial
    if initial["currentTime"] != 0 or not initial["paused"]:
        raise RuntimeError(f"Unexpected initial playback state: {initial}")
    video.evaluate("""v => {
      window.__mediaEvents = [];
      for (const name of ['play','playing','pause','ended','seeking','seeked','ratechange','volumechange','waiting','stalled','error']) {
        v.addEventListener(name, () => window.__mediaEvents.push({name, currentTime:v.currentTime, wall:performance.now(), paused:v.paused, ended:v.ended, muted:v.muted, volume:v.volume, playbackRate:v.playbackRate}));
      }
      v.playbackRate = 1;
      v.muted = false;
      v.volume = 1;
      v.loop = false;
    }""")
    video.screenshot(path=str(FRAMES / "t0000_initial.png"))
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("No local ffmpeg available for continuous screen recording")
    recorder_log_path = RECORDINGS / "ffmpeg_recorder.log"
    with recorder_log_path.open("wb") as recorder_log:
        recorder = subprocess.Popen([
            ffmpeg, "-y", "-loglevel", "warning", "-f", "gdigrab", "-framerate", "30",
            "-i", "desktop", "-t", "40", "-c:v", "libx264", "-preset", "ultrafast",
            "-crf", "18", "-pix_fmt", "yuv420p", str(RECORDING)
        ], stdin=subprocess.PIPE, stdout=recorder_log, stderr=subprocess.STDOUT)
        page.wait_for_timeout(500)
        wall_start = time.monotonic()
        result["play_wall_start_utc"] = datetime.now(timezone.utc).isoformat()
        video.evaluate("v => v.play()")
        next_sample = 0.0
        target_index = 0
        final_state = None
        while time.monotonic() - wall_start < 35:
            state = video.evaluate("""v => ({currentTime:v.currentTime,duration:v.duration,paused:v.paused,ended:v.ended,muted:v.muted,volume:v.volume,playbackRate:v.playbackRate,readyState:v.readyState,networkState:v.networkState,buffered:v.buffered.length ? v.buffered.end(v.buffered.length-1) : 0})""")
            elapsed = time.monotonic() - wall_start
            if elapsed >= next_sample:
                result["samples"].append({"wall_elapsed": round(elapsed, 4), **state})
                next_sample = elapsed + 0.2
            if target_index < len(TARGETS) and state["currentTime"] >= TARGETS[target_index] and not state["paused"]:
                target = TARGETS[target_index]
                actual = state["currentTime"]
                filename = f"t{target:05.2f}_actual_{actual:08.5f}.png"
                video.screenshot(path=str(FRAMES / filename))
                result["captures"].append({"target": target, "actual_currentTime": actual, "wall_elapsed": time.monotonic()-wall_start, "file": f"frames/{filename}"})
                target_index += 1
            if state["ended"]:
                final_state = state
                break
            page.wait_for_timeout(10)
        result["play_wall_end_utc"] = datetime.now(timezone.utc).isoformat()
        result["wall_duration"] = time.monotonic() - wall_start
        if final_state is None:
            final_state = video.evaluate("""v => ({currentTime:v.currentTime,duration:v.duration,paused:v.paused,ended:v.ended,muted:v.muted,volume:v.volume,playbackRate:v.playbackRate,readyState:v.readyState,networkState:v.networkState})""")
        result["final"] = final_state
        end_name = f"t_end_actual_{final_state['currentTime']:08.5f}.png"
        video.screenshot(path=str(FRAMES / end_name))
        result["captures"].append({"target": "ended", "actual_currentTime": final_state["currentTime"], "wall_elapsed": time.monotonic()-wall_start, "file": f"frames/{end_name}"})
        result["media_events"] = page.evaluate("window.__mediaEvents")
        result["seek_event_count"] = sum(1 for e in result["media_events"] if e["name"] in ("seeking", "seeked"))
        try:
            recorder.communicate(input=b"q\n", timeout=10)
        except subprocess.TimeoutExpired:
            recorder.kill()
            recorder.communicate(timeout=5)
            result["recorder_warning"] = "Recorder did not stop on q within 10s and was killed"
        result["recorder_returncode"] = recorder.returncode
    context.close()
    browser.close()

result["completed_utc"] = datetime.now(timezone.utc).isoformat()
(OUT / "playback_log.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"initial": result["initial"], "final": result["final"], "wall_duration": result["wall_duration"], "capture_count": len(result["captures"]), "seek_event_count": result["seek_event_count"], "recording": result["recording"], "recorder_returncode": result.get("recorder_returncode"), "external_requests_blocked": result["external_requests_blocked"]}, ensure_ascii=True, indent=2))
