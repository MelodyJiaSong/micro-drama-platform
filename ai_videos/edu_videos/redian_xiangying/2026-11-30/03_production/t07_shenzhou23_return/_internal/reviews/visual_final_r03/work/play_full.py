from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from datetime import datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

EPISODE = Path("edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return")
CHROME = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")
EXPECTED_DURATIONS = {"zh": 84, "en": 89}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seconds(value: str) -> float:
    hours, minutes, rest = value.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(rest.replace(",", "."))


def cues(path: Path) -> list[dict]:
    result = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig").strip()):
        lines = block.strip().splitlines()
        match = re.match(r"(\d{2}:\d{2}:\d{2},\d{3})\s+-->\s+(\d{2}:\d{2}:\d{2},\d{3})", lines[1])
        start, end = (seconds(value) for value in match.groups())
        result.append({"index": int(lines[0]), "start": start, "end": end, "mid": (start + end) / 2, "text": lines[2:]})
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", choices=["zh", "en"], required=True)
    args = parser.parse_args()
    expected_duration = EXPECTED_DURATIONS[args.lang]
    suffix = ".en" if args.lang == "en" else ""
    video = EPISODE / f"final/t07_shenzhou23_return{suffix}.mp4"
    srt = EPISODE / f"final/t07_shenzhou23_return{suffix}.srt"
    timeline_path = EPISODE / f"timeline{suffix}.json"
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    assert timeline["total"] == expected_duration
    cue_list = cues(srt)
    output = Path(__file__).resolve().parent
    nodes_dir = output / args.lang / "nodes"
    cues_dir = output / args.lang / "cues"
    nodes_dir.mkdir(parents=True, exist_ok=True)
    cues_dir.mkdir(parents=True, exist_ok=True)
    targets = {key: value["offset"] + value["duration"] / 2 for key, value in timeline["segments"].items()}
    captured_nodes: dict[str, dict] = {}
    captured_cues: dict[int, dict] = {}
    samples = []
    log_path = output / f"{args.lang}_playback.jsonl"
    started_iso = datetime.now().astimezone().isoformat(timespec="seconds")
    video_sha256 = sha256(video)

    handler = partial(SimpleHTTPRequestHandler, directory=str(Path.cwd()))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    server_thread = Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    video_url = f"http://127.0.0.1:{server.server_port}/{video.as_posix()}"

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=str(CHROME),
            headless=True,
            args=["--autoplay-policy=no-user-gesture-required", "--disable-dev-shm-usage"],
        )
        page = browser.new_page(viewport={"width": 600, "height": 1000}, device_scale_factor=1)
        page.set_content(
            "<!doctype html><html><body style='margin:0;background:#050b14;width:100vw;height:100vh;display:flex;align-items:center;justify-content:center'>"
            f"<video id='v' src='{video_url}' style='width:540px;height:960px;object-fit:contain' preload='auto'></video>"
            "</body></html>"
        )
        page.wait_for_function("document.getElementById('v').readyState >= 1", timeout=30000)
        page.evaluate(
            """() => {
                const v = document.getElementById('v');
                window._events = [];
                window._frameCount = 0;
                for (const name of ['play', 'pause', 'seeking', 'seeked', 'ended', 'stalled', 'waiting']) {
                    v.addEventListener(name, () => window._events.push({event:name, mediaTime:v.currentTime, wallTime:performance.now()}));
                }
                window._frameCallback = () => {
                    window._frameCount += 1;
                    v.requestVideoFrameCallback(window._frameCallback);
                };
                if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(window._frameCallback);
                v.playbackRate = 1;
                v.muted = false;
                v.volume = 1;
            }"""
        )
        initial = page.evaluate(
            """() => { const v=document.getElementById('v'); return {currentTime:v.currentTime,duration:v.duration,videoWidth:v.videoWidth,videoHeight:v.videoHeight,playbackRate:v.playbackRate,muted:v.muted,volume:v.volume}; }"""
        )
        assert initial["currentTime"] == 0
        assert initial["duration"] == expected_duration
        assert initial["videoWidth"] == 1080 and initial["videoHeight"] == 1920
        assert initial["playbackRate"] == 1 and not initial["muted"] and initial["volume"] == 1
        wall_start = time.monotonic()
        page.evaluate("document.getElementById('v').play()")
        last_sample = -1.0
        while True:
            state = page.evaluate(
                """() => {
                    const v=document.getElementById('v');
                    const q=v.getVideoPlaybackQuality();
                    return {currentTime:v.currentTime,paused:v.paused,ended:v.ended,playbackRate:v.playbackRate,muted:v.muted,volume:v.volume,
                        played:Array.from({length:v.played.length},(_,i)=>[v.played.start(i),v.played.end(i)]),
                        frameCount:window._frameCount,totalVideoFrames:q.totalVideoFrames,droppedVideoFrames:q.droppedVideoFrames,events:window._events};
                }"""
            )
            now = time.monotonic() - wall_start
            assert state["playbackRate"] == 1 and not state["muted"] and state["volume"] == 1
            for key, target in targets.items():
                if key not in captured_nodes and state["currentTime"] >= target:
                    path = nodes_dir / f"{key}.png"
                    actual = page.evaluate("document.getElementById('v').currentTime")
                    page.screenshot(path=str(path))
                    captured_nodes[key] = {"target": target, "actual": actual, "path": str(path.relative_to(output))}
            for cue in cue_list:
                if cue["index"] not in captured_cues and state["currentTime"] >= cue["mid"]:
                    path = cues_dir / f"cue_{cue['index']:02d}.png"
                    actual = page.evaluate("document.getElementById('v').currentTime")
                    page.screenshot(path=str(path))
                    captured_cues[cue["index"]] = {"target": cue["mid"], "actual": actual, "path": str(path.relative_to(output)), "text": cue["text"]}
            if now - last_sample >= 1 or state["ended"]:
                row = {"wallElapsed": round(now, 3), **{k: v for k, v in state.items() if k != "events"}}
                samples.append(row)
                last_sample = now
            if state["ended"]:
                break
            if now > expected_duration + 30:
                raise TimeoutError(f"Playback did not finish: {state}")
            time.sleep(0.08)
        wall_duration = time.monotonic() - wall_start
        final_state = page.evaluate(
            """() => { const v=document.getElementById('v'); const q=v.getVideoPlaybackQuality(); return {currentTime:v.currentTime,duration:v.duration,paused:v.paused,ended:v.ended,playbackRate:v.playbackRate,muted:v.muted,volume:v.volume,
                played:Array.from({length:v.played.length},(_,i)=>[v.played.start(i),v.played.end(i)]),frameCount:window._frameCount,totalVideoFrames:q.totalVideoFrames,droppedVideoFrames:q.droppedVideoFrames,events:window._events}; }"""
        )
        page.screenshot(path=str(output / args.lang / "ended.png"))
        browser.close()
    server.shutdown()
    server.server_close()
    server_thread.join()

    with log_path.open("w", encoding="utf-8") as stream:
        for row in samples:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    summary = {
        "lang": args.lang,
        "started_at": started_iso,
        "ended_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "method": "Google Chrome HTML5 video via 127.0.0.1 temporary HTTP service, Playwright, headless, continuous 1x playback from currentTime 0 to ended; no seeking; unmuted volume 1; 540x960 display of native 1080x1920 video",
        "video": {"path": video.as_posix(), "sha256": video_sha256},
        "srt": {"path": srt.as_posix(), "sha256": sha256(srt)},
        "timeline": {"path": timeline_path.as_posix(), "sha256": sha256(timeline_path)},
        "initial": initial,
        "wall_duration_seconds": round(wall_duration, 3),
        "final": final_state,
        "node_screenshots": captured_nodes,
        "cue_screenshots": captured_cues,
        "sample_count": len(samples),
        "log": log_path.name,
    }
    assert len(captured_nodes) == 7
    assert len(captured_cues) == len(cue_list)
    assert final_state["ended"] and abs(final_state["currentTime"] - expected_duration) < 0.05
    assert final_state["playbackRate"] == 1 and not final_state["muted"] and final_state["volume"] == 1
    assert not [event for event in final_state["events"] if event["event"] in {"seeking", "seeked"}]
    played = final_state["played"]
    assert len(played) == 1 and played[0][0] == 0 and abs(played[0][1] - expected_duration) < 0.05
    assert final_state["frameCount"] > expected_duration * 20
    (output / f"{args.lang}_playback_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"lang": args.lang, "wall_duration": wall_duration, "final": final_state, "nodes": len(captured_nodes), "cues": len(captured_cues)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
