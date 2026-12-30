from pathlib import Path
import json
import sys

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[6]
P = ROOT / "edu_videos/data_history/t01_scd_quant"
OUT = P / "reviews/append_case_v2/browser"
URL = "http://127.0.0.1:5174/episode-preview?path=edu_videos/data_history/t01_scd_quant&audio=1"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
CHANGED = ["l01", "l05", "l06", "l09", "l13", "l17", "l19", "l25", "l36", "l37", "l39", "l48"]
SCREENSHOTS = {
    "l01": "zh_initial.png",
    "l06": "zh_time_columns.png",
    "l13": "zh_scd1.png",
    "l19": "zh_scd2.png",
    "l37": "zh_terms.png",
    "l48": "zh_outro.png",
}

preview = json.loads((P / "audio_preview.json").read_text(encoding="utf-8"))
assert preview["version"] == "append_case_v2"
assert [lang["lang"] for lang in preview["languages"]] == ["zh"]
assert len(preview["cues"]) == 48
cues = {f"l{i:02d}": cue for i, cue in enumerate(preview["cues"], 1)}
items = preview["items"]
report = {
    "version": preview["version"],
    "duration": preview["duration"],
    "language_switch_entries": preview["languages"],
    "checks": [],
    "human_listening": "pending_not_claimed_by_browser_playback",
}

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=CHROME, headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(URL, wait_until="domcontentloaded")
    page.locator(".ep-audio-stage audio").wait_for(state="visible")
    page.wait_for_function("() => { const a = document.querySelector('.ep-audio-stage audio'); return a && a.readyState >= 1; }")
    assert page.locator('nav[aria-label="语言版本"]').count() == 0
    assert "中文" not in page.locator(".ep-audio-stage").inner_text()

    audio = page.locator(".ep-audio-stage audio")
    audio.evaluate("a => a.play()")
    page.wait_for_timeout(1600)
    report["actual_playback"] = audio.evaluate("a => ({time: a.currentTime, paused: a.paused, duration: a.duration})")
    assert report["actual_playback"]["time"] >= 1 and not report["actual_playback"]["paused"]

    for line_id in CHANGED:
        cue = cues[line_id]
        mid = (cue["t"] + cue["end"]) / 2
        audio.evaluate("(a, t) => { a.pause(); a.currentTime = t; }", mid)
        page.wait_for_function("text => document.querySelector('.ep-audio-cue')?.textContent.includes(text)", arg=cue["text"])
        item = next(item for item in items if item["t"] <= mid < item["end"])
        image = Path(item["image"]).name
        page.wait_for_function("name => { const i = document.querySelector('.ep-audio-frame img'); return i && i.complete && i.src.includes(name); }", arg=image)
        active_shots = page.locator('.ep-shot-timeline .ep-seg[aria-current="step"]').all_inner_texts()
        active_scenes = page.locator('.ep-scene-timeline [aria-selected="true"]').all_inner_texts()
        assert active_shots and active_scenes
        check = {
            "line": line_id,
            "time": mid,
            "caption": page.locator(".ep-audio-cue").inner_text(),
            "image": image,
            "active_shots": active_shots,
            "active_scenes": active_scenes,
        }
        report["checks"].append(check)
        if line_id in SCREENSHOTS:
            page.locator(".ep-audio-frame").screenshot(path=str(OUT / SCREENSHOTS[line_id]))

    target_index = next(i for i, item in enumerate(items) if item["chapter"] == "s5" and item["title"] and item["t"] >= cues["l29"]["t"] - 1)
    shot_button = page.locator(".ep-shot-timeline .ep-seg").nth(target_index)
    shot_label = shot_button.get_attribute("aria-label")
    expected = items[target_index]["t"] + 0.05
    shot_button.click()
    page.wait_for_function("t => Math.abs(document.querySelector('.ep-audio-stage audio').currentTime - t) < 0.6", arg=expected)
    report["shot_click"] = {"label": shot_label, "expected": expected, "actual": audio.evaluate("a => a.currentTime")}

    scene_button = page.get_by_role("tab", name="Scene 8", exact=True)
    expected = preview["chapters"][7]["t"] + 0.05
    scene_button.click()
    page.wait_for_function("t => Math.abs(document.querySelector('.ep-audio-stage audio').currentTime - t) < 0.6", arg=expected)
    report["scene_click"] = {"label": "Scene 8", "expected": expected, "actual": audio.evaluate("a => a.currentTime")}

    audio.evaluate("a => { a.currentTime = Math.max(0, a.duration - 1.2); a.play(); }")
    page.wait_for_function("() => document.querySelector('.ep-audio-stage audio').ended", timeout=10000)
    report["end_playback"] = audio.evaluate("a => ({ended: a.ended, time: a.currentTime, paused: a.paused})")
    assert report["end_playback"]["ended"] and report["end_playback"]["paused"]
    report["page_errors"] = errors
    assert not errors
    browser.close()

(OUT / "browser_verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"duration": report["duration"], "changed_lines": len(report["checks"]), "playback": report["actual_playback"], "ended": report["end_playback"], "page_errors": report["page_errors"]}, ensure_ascii=False))
