"""Capture only chapter and title stills from the channel's real template."""
from pathlib import Path
import json
import sys
import shutil
from playwright.sync_api import sync_playwright

topic = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(topic.parents[2] / "tools"))
import edu_package as pack

series, episode = pack.load(topic)
template = pack.TEMPLATE.read_text(encoding="utf8")
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    for lang in ("zh", "en"):
        target = topic / "renders/cards_engineering" / lang
        for name, source in pack.ASSETS.items():
            dest = target / "assets" / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not dest.exists() or source.stat().st_mtime_ns > dest.stat().st_mtime_ns:
                shutil.copy2(source, dest)
        for key in ["intro", *["chapter:" + key for key in episode["chapters"]]]:
            data = pack.card_data(series, episode, lang, key, None, None)
            path = target / (key.replace(":", "_") + ".html")
            path.write_text(template.replace('data-duration="4"', f'data-duration="{data["duration"]}"')
                            .replace("/*__PKG__*/", "window.PKG = " + json.dumps(data, ensure_ascii=False) + ";"),
                            encoding="utf8")
            page.goto(path.as_uri())
            page.evaluate("async () => {await document.fonts.ready; window.__timelines.main.seek(window.PKG.duration - 0.42, false);}")
            assert page.evaluate("document.body.innerText.trim().length") > 2
            bounds = page.evaluate("""() => Array.from(document.querySelectorAll('#stage *')).filter(e => e.innerText?.trim()).map(e => e.getBoundingClientRect()).filter(r => r.x < -1 || r.right > 1921 || r.y < -1 || r.bottom > 1081)""")
            assert not bounds, (key, bounds)
            page.screenshot(path=str(path.with_suffix(".png")))
            print(lang, key, data["duration"], page.locator("#stage").inner_text().replace("\n", " ")[:120])
    browser.close()
