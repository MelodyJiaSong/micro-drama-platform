import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(r"C:/workspace/micro-drama-platform/edu_videos/tansuo/t01_inside_a_chip/reviews/native189/actual_review")
URL = "http://127.0.0.1:5174/episode-preview?path=edu_videos%2Ftansuo%2Ft01_inside_a_chip%2Fpreviews%2Fpilot_zh"
OUT.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"] = str(OUT / "tmp")
os.environ["TMP"] = str(OUT / "tmp")
(OUT / "tmp").mkdir(exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=False)
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    def guard(route):
        u = route.request.url
        if u.startswith("http://127.0.0.1:5174/") or u.startswith("http://localhost:5174/") or u.startswith("blob:") or u.startswith("data:"):
            route.continue_()
        else:
            route.abort()
    page.route("**/*", guard)
    page.goto(URL, wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2000)
    data = page.evaluate("""() => ({
      title: document.title,
      text: document.body.innerText,
      videos: [...document.querySelectorAll('video')].map((v,i) => ({i, src:v.currentSrc || v.src, duration:v.duration, currentTime:v.currentTime, paused:v.paused, muted:v.muted, volume:v.volume, readyState:v.readyState, controls:v.controls, autoplay:v.autoplay, loop:v.loop, rect:v.getBoundingClientRect().toJSON()})),
      buttons: [...document.querySelectorAll('button')].map((b,i) => ({i, text:b.innerText, aria:b.getAttribute('aria-label'), title:b.title})),
      audios: [...document.querySelectorAll('audio')].map((a,i) => ({i,src:a.currentSrc||a.src,duration:a.duration,paused:a.paused,muted:a.muted,volume:a.volume}))
    })""")
    (OUT / "page_probe.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    page.screenshot(path=str(OUT / "page_initial.png"), full_page=True)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    context.close()
    browser.close()
