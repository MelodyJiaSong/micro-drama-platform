import base64
import json
import os
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(r"C:/workspace/micro-drama-platform/edu_videos/tansuo/t01_inside_a_chip/reviews/native189/cold_browser")
FRAMES = OUT / "screencast_frames"
FRAMES.mkdir(exist_ok=True)
URL = "http://127.0.0.1:5174/episode-preview?path=edu_videos%2Ftansuo%2Ft01_inside_a_chip&audio=1"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
os.environ["TMPDIR"] = str(OUT)
os.environ["TEMP"] = str(OUT)
os.environ["TMP"] = str(OUT)

SNAPSHOT_JS = """() => {
  const a = document.querySelector('audio');
  const stage = document.querySelector('.ep-audio-stage');
  const activeSegs = Array.from(document.querySelectorAll('.ep-seg.ep-on')).map(e => ({text:e.innerText,title:e.title,aria:e.getAttribute('aria-label'),cls:e.className}));
  const activeShots = Array.from(document.querySelectorAll('.ep-shot.ep-on')).map(e => ({meta:e.querySelector('.ep-shot-meta')?.innerText || '',cls:e.className}));
  const player = document.querySelector('.ep-player');
  return {
    wallMs: performance.now(),
    media: a ? {currentTime:a.currentTime,duration:a.duration,readyState:a.readyState,networkState:a.networkState,paused:a.paused,ended:a.ended,playbackRate:a.playbackRate,muted:a.muted,volume:a.volume,error:a.error?{code:a.error.code,message:a.error.message}:null,src:a.currentSrc||a.src} : null,
    activeSegs, activeShots,
    playerText: player ? player.innerText : '',
    stage: stage ? {text:stage.innerText,html:stage.innerHTML.slice(0,1200),rect:(()=>{const r=stage.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height};})(),images:Array.from(stage.querySelectorAll('img')).map(e=>({src:e.currentSrc||e.src,alt:e.alt,naturalWidth:e.naturalWidth,naturalHeight:e.naturalHeight})),canvasCount:stage.querySelectorAll('canvas').length,svgCount:stage.querySelectorAll('svg').length} : null,
    scroll: {x:scrollX,y:scrollY,innerWidth,innerHeight}
  };
}"""

def snap(page):
    return page.evaluate(SNAPSHOT_JS)

result = {"url":URL,"browser":"installed Google Chrome via Python Playwright; CDP screencast","continuous":{"requested":"Scene 6 st5 (v6_23) 193s through Scene 7 st2 (v6_25) end 229s","samples":[],"screenshots":[]},"clicks":[],"errors":[],"console":[],"screencast":{"directory":FRAMES.name,"frames":[]}}
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=CHROME)
    context = browser.new_context(viewport={"width":1440,"height":1000})
    page = context.new_page()
    page.on("console", lambda m: result["console"].append({"type":m.type,"text":m.text}))
    page.on("pageerror", lambda e: result["console"].append({"type":"pageerror","text":str(e)}))
    cdp = context.new_cdp_session(page)
    recording = {"on":False}
    def on_frame(event):
        if not recording["on"]:
            try:
                cdp.send("Page.screencastFrameAck", {"sessionId":event["sessionId"]})
            except Exception:
                pass
            return
        idx = len(result["screencast"]["frames"])
        filename = "frame_%05d.jpg" % idx
        (FRAMES / filename).write_bytes(base64.b64decode(event["data"]))
        result["screencast"]["frames"].append({"file":filename,"sessionId":event["sessionId"],"metadata":event.get("metadata",{}),"receivedMonotonic":time.monotonic()})
        cdp.send("Page.screencastFrameAck", {"sessionId":event["sessionId"]})
    cdp.on("Page.screencastFrame", on_frame)
    try:
        response = page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        result["httpStatus"] = response.status if response else None
        page.wait_for_function("() => { const a=document.querySelector('audio'); return a && a.readyState>=3 && Number.isFinite(a.duration); }", timeout=60000)
        page.wait_for_timeout(1500)
        result["initial"] = snap(page)
        page.screenshot(path=str(OUT / "review_initial.png"))
        cdp.send("Page.startScreencast", {"format":"jpeg","quality":80,"maxWidth":1440,"maxHeight":1000,"everyNthFrame":1})
        recording["on"] = True

        start_button = page.locator('button[aria-label="跳到 Scene 6 · st5"]')
        start_button.click()
        page.wait_for_timeout(150)
        result["continuous"]["afterStartClick"] = snap(page)
        page.evaluate("document.querySelector('.ep-player').scrollIntoView({block:'start'})")
        page.evaluate("document.querySelector('audio').play()")
        wall_start = time.monotonic()
        targets = [193.2,195,197,199,201,203,205,206.7,207.3,209,211,213,215,217,219.5,220.3,222,224,226,228.7]
        target_index = 0
        last_sample = 0
        while True:
            s = snap(page)
            t = s["media"]["currentTime"]
            now = time.monotonic()
            if now - last_sample >= 0.20:
                result["continuous"]["samples"].append(s)
                last_sample = now
            if target_index < len(targets) and t >= targets[target_index]:
                target = targets[target_index]
                name = ("continuous_%06.1f" % target).replace(".","_")
                full = OUT / (name + ".png")
                stage = OUT / (name + "_stage.png")
                page.screenshot(path=str(full))
                stage_loc = page.locator('.ep-audio-stage')
                if stage_loc.count():
                    stage_loc.screenshot(path=str(stage))
                result["continuous"]["screenshots"].append({"target":target,"actualMediaTime":t,"wallElapsed":now-wall_start,"full":full.name,"stage":stage.name})
                target_index += 1
            if t >= 229.05 or s["media"]["ended"]:
                break
            if now - wall_start > 55:
                raise RuntimeError("continuous playback did not reach 229s within 55s wall time")
            page.wait_for_timeout(50)
        result["continuous"]["end"] = snap(page)
        result["continuous"]["wallElapsed"] = time.monotonic()-wall_start
        page.evaluate("document.querySelector('audio').pause()")
        page.wait_for_timeout(150)
        result["continuous"]["pausedAfter"] = snap(page)

        for label, aria, expected in [("v6_24","跳到 Scene 7 · st1",207),("v6_25","跳到 Scene 7 · st2",220)]:
            before = snap(page)
            page.locator('button[aria-label="'+aria+'"]').click()
            page.wait_for_timeout(120)
            after = snap(page)
            page.wait_for_timeout(500)
            settled = snap(page)
            filename = "click_"+label+".png"
            page.screenshot(path=str(OUT / filename))
            result["clicks"].append({"label":label,"aria":aria,"expected":expected,"before":before,"after120ms":after,"after620ms":settled,"screenshot":filename})
        result["completed"] = True
    except Exception as e:
        result["completed"] = False
        result["errors"].append(repr(e))
        try:
            result["failureState"] = snap(page)
            page.screenshot(path=str(OUT / "failure.png"))
        except Exception as e2:
            result["errors"].append("failure snapshot: "+repr(e2))
    finally:
        try:
            recording["on"] = False
            cdp.send("Page.stopScreencast")
        except Exception:
            pass
        context.close()
        browser.close()
        result["screencast"]["frameCount"] = len(result["screencast"]["frames"])
        (OUT / "dynamic_raw.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
        print(json.dumps({"completed":result["completed"],"errors":result["errors"],"frames":result["screencast"]["frameCount"],"samples":len(result["continuous"]["samples"]),"screenshots":len(result["continuous"]["screenshots"]),"clicks":[{"label":c["label"],"time":c["after120ms"]["media"]["currentTime"],"segs":c["after120ms"]["activeSegs"],"shots":c["after120ms"]["activeShots"]} for c in result["clicks"]]},ensure_ascii=True))
