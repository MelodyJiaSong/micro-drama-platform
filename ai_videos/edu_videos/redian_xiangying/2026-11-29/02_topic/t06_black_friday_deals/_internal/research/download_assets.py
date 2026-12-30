from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import requests
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / "_internal" / "research"
DISCOUNT = ROOT / "assets" / "source" / "01_discount_strategy"
SHOPPER = ROOT / "assets" / "source" / "02_shopper_pressure_ai"
for directory in (DISCOUNT, SHOPPER):
    directory.mkdir(parents=True, exist_ok=True)

results: list[dict[str, object]] = []


def record(asset_id: str, status: str, **details: object) -> None:
    results.append({
        "id": asset_id,
        "status": status,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        **details,
    })


def download(asset_id: str, url: str, target: Path) -> None:
    if target.exists() and target.stat().st_size:
        record(asset_id, "existing", url=url, local=str(target.relative_to(ROOT)), bytes=target.stat().st_size)
        return
    try:
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        target.write_bytes(response.content)
        record(asset_id, "downloaded", url=url, local=str(target.relative_to(ROOT)), bytes=len(response.content))
    except Exception as error:
        record(asset_id, "failed", url=url, error=str(error))


def video(asset_id: str, url: str, target: Path) -> None:
    if target.exists() and target.stat().st_size:
        record(asset_id, "existing", url=url, local=str(target.relative_to(ROOT)), bytes=target.stat().st_size)
        return
    info_target = RESEARCH / f"{target.stem}.info.json"
    command = [
        "yt-dlp", url,
        "-f", "bv*[height<=720][vcodec^=avc1]+ba[ext=m4a]/b[height<=720][ext=mp4]/b[height<=720]",
        "--merge-output-format", "mp4",
        "--write-info-json",
        "-o", str(target),
    ]
    try:
        completed = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
        generated_info = target.with_suffix(".info.json")
        if generated_info.exists():
            generated_info.replace(info_target)
        record(asset_id, "downloaded" if completed.returncode == 0 and target.exists() else "failed", url=url, local=str(target.relative_to(ROOT)), returncode=completed.returncode, stdout=completed.stdout[-2000:], stderr=completed.stderr[-2000:])
    except Exception as error:
        record(asset_id, "failed", url=url, error=str(error))


download("M01", "https://www.explodingkittens.com/cdn/shop/files/01SMAS-COREAngled1400px.png?v=1784569706", DISCOUNT / "sell_me_a_sasquatch.png")
video("M04", "https://www.youtube.com/watch?v=I0gbBxO9wbs", DISCOUNT / "today_best_buy_ceo.mp4")
video("M05", "https://www.youtube.com/watch?v=Mk93cgAkRcs", SHOPPER / "nbc_black_friday_record.mp4")
video("M08", "https://www.youtube.com/watch?v=s1JhzvUKxcc", SHOPPER / "bloomberg_ai_shopping.mp4")

pages = [
    ("M02", "https://corporate.target.com/press/release/2026/11/target-announces-black-friday-deals-and-giveaways-to-help-families-save-big-on-gifts-they-ll-love-to", DISCOUNT / "target_black_friday_press.pdf"),
    ("M03", "https://www.npr.org/2026/11/27/nx-s1-6054055/the-strategy-behind-those-black-friday-deals", DISCOUNT / "npr_discount_transcript.pdf"),
    ("M06", "https://nrf.com/media-center/press-releases/183-million-consumers-expected-to-shop-during-thanksgiving-weekend", SHOPPER / "nrf_thanksgiving_survey.pdf"),
    ("M09", "https://www.cmswire.com/digital-experience/who-won-black-friday-conversions-ai-in-a-landslide/", SHOPPER / "cmswire_adobe_ai_figures.pdf"),
]
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True, executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe")
    for asset_id, url, target in pages:
        if target.exists() and target.stat().st_size:
            record(asset_id, "existing", url=url, local=str(target.relative_to(ROOT)), bytes=target.stat().st_size)
            continue
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        try:
            response = page.goto(url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(5000)
            try:
                page.get_by_role("button", name=re.compile(r"Accept All Cookies|Accept$", re.IGNORECASE)).first.click(timeout=2000)
                page.wait_for_timeout(500)
            except Exception:
                pass
            page.locator("#onetrust-consent-sdk, .onetrust-pc-dark-filter, [id*='cookie'], [class*='cookie']").evaluate_all("elements => elements.forEach(element => element.style.display = 'none')")
            page.emulate_media(media="print")
            page.pdf(path=str(target), format="A4", print_background=True, margin={"top": "12mm", "right": "10mm", "bottom": "12mm", "left": "10mm"})
            record(asset_id, "captured_pdf", url=url, local=str(target.relative_to(ROOT)), http_status=response.status if response else None, title=page.title(), bytes=target.stat().st_size)
        except Exception as error:
            record(asset_id, "failed", url=url, error=str(error))
        finally:
            page.close()
    browser.close()

(RESEARCH / "download_log.json").write_text(json.dumps({"results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(results, ensure_ascii=False, indent=2))
