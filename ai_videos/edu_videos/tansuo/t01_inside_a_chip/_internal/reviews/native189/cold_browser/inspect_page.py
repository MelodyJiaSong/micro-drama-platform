import json
import os
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(r"C:/workspace/micro-drama-platform/edu_videos/tansuo/t01_inside_a_chip/reviews/native189/cold_browser")
URL = "http://127.0.0.1:5174/episode-preview?path=edu_videos%2Ftansuo%2Ft01_inside_a_chip&audio=1"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
os.environ["TMPDIR"] = str(OUT)
os.environ["TEMP"] = str(OUT)
os.environ["TMP"] = str(OUT)
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=CHROME)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    messages = []
    page.on("console", lambda m: messages.append({"type": m.type, "text": m.text}))
    page.on("pageerror", lambda e: messages.append({"type": "pageerror", "text": str(e)}))
    response = page.goto(URL, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(8000)
    info = page.evaluate("""() => ({
      title: document.title,
      lang: document.documentElement.lang,
      url: location.href,
      bodyText: document.body.innerText,
      media: Array.from(document.querySelectorAll('audio,video')).map((e,i) => ({
        i, tag:e.tagName, src:e.currentSrc || e.src, readyState:e.readyState,
        networkState:e.networkState, duration:e.duration, currentTime:e.currentTime,
        paused:e.paused, muted:e.muted, volume:e.volume, error:e.error ? {code:e.error.code,message:e.error.message}:null
      })),
      buttons: Array.from(document.querySelectorAll('button,[role=button]')).map((e,i) => ({
        i, text:e.innerText, aria:e.getAttribute('aria-label'), title:e.getAttribute('title'),
        cls:e.className, id:e.id
      })),
      elements: Array.from(document.querySelectorAll('[id],[class]')).filter(e => {
        const s = (e.id+' '+e.className).toLowerCase();
        return /subtitle|caption|segment|shot|timeline|audio|player|scene|chapter/.test(s);
      }).slice(0,150).map(e => ({tag:e.tagName,id:e.id,cls:e.className,text:e.innerText ? e.innerText.slice(0,500):''}))
    })""")
    info["httpStatus"] = response.status if response else None
    info["console"] = messages
    (OUT / "initial_inspection.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    page.screenshot(path=str(OUT / "initial_page.png"), full_page=True)
    print(json.dumps({"status": info["httpStatus"], "title": info["title"], "media": info["media"], "bodyText": info["bodyText"][:3000]}, ensure_ascii=False, indent=2))
    browser.close()
