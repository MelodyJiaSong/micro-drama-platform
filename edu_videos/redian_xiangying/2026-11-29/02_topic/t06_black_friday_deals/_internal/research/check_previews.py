from datetime import datetime, timezone
from pathlib import Path
from io import BytesIO
import json
import requests
from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
ledger = json.loads((ROOT / "_internal/media_ledger.json").read_text(encoding="utf-8"))["items"]
results = []
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True, executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe")
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    index = requests.get("http://127.0.0.1:18765/assets/index.md", timeout=15)
    results.append({"id": "INDEX", "http_status": index.status_code, "text_contains": "素材逐项预览" in index.text, "note": "Markdown content checked without rendering claim"})
    for item in ledger:
        url = "http://127.0.0.1:18765/" + item["local"]
        row = {"id": item["id"], "url": url, "local": item["local"], "checked_at": datetime.now(timezone.utc).isoformat()}
        response = page.goto(url, wait_until="load", timeout=30000)
        row["http_status"] = response.status if response else None
        suffix = Path(item["local"]).suffix.lower()
        if suffix in {".jpg", ".jpeg", ".png"}:
            metrics = page.evaluate("""() => { const im=document.querySelector('img'); if(!im) return {img:false}; return {img:true,naturalWidth:im.naturalWidth,naturalHeight:im.naturalHeight,complete:im.complete}; }""")
            row.update(metrics)
            row["passed"] = row["http_status"] == 200 and metrics.get("naturalWidth", 0) > 0 and metrics.get("complete") is True
        elif suffix == ".pdf":
            page.wait_for_timeout(1000)
            screenshot = page.screenshot()
            image = Image.open(BytesIO(screenshot)).convert("L")
            stat = ImageStat.Stat(image)
            metrics = {
                "content_type": response.headers.get("content-type", "") if response else "",
                "browser_pdf_pixels": True,
                "pixel_stddev": round(stat.stddev[0], 2),
                "pixel_range": image.getextrema()[1] - image.getextrema()[0],
            }
            row.update(metrics)
            row["passed"] = row["http_status"] == 200 and metrics["content_type"].startswith("application/pdf") and metrics["pixel_stddev"] > 10 and metrics["pixel_range"] > 100
        else:
            metrics = page.evaluate("""async () => { const v=document.querySelector('video'); if(!v) return {video:false}; v.muted=true; await new Promise((resolve,reject)=>{if(v.readyState>=2)return resolve(); const t=setTimeout(()=>reject(new Error('metadata timeout')),15000); v.onloadeddata=()=>{clearTimeout(t);resolve();}; v.onerror=()=>reject(new Error('media error'));}); const duration=v.duration; await v.play(); await new Promise(r=>setTimeout(r,500)); const played=v.currentTime; const target=Math.min(duration-0.1,Math.max(0,duration/2)); v.pause(); v.currentTime=target; for(let i=0;i<100 && Math.abs(v.currentTime-target)>=0.2;i++) await new Promise(r=>setTimeout(r,200)); return {video:true,duration,played,seeked:v.currentTime,seekTarget:target,paused:v.paused,error:v.error?String(v.error.code):null,readyState:v.readyState}; }""")
            row.update(metrics)
            row["passed"] = row["http_status"] == 200 and metrics.get("duration", 0) > 0 and metrics.get("played", 0) > 0 and abs(metrics.get("seeked", 0) - metrics.get("seekTarget", 1)) < 0.2 and not metrics.get("error")
        results.append(row)
    browser.close()
output = {
    "checked_at": datetime.now(timezone.utc).isoformat(),
    "method": "Playwright Chrome; direct HTTP; images natural dimensions; videos playback and midpoint seek; PDF content type and rendered browser screenshot pixels (current headless Chrome does not expose an embed element)",
    "scope": "all 8 formal assets plus index; separate local file inspection covers full video decode and PDF text/page rendering",
    "results": results,
    "all_formal_assets_passed": all(row.get("passed") for row in results if row["id"] != "INDEX"),
}
(ROOT / "_internal/research/preview_checks.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(output, ensure_ascii=False, indent=2))
