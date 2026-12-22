import hashlib
import json
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
OUT = TOPIC / "reviews/revision223/storyboard_browser"
OUT.mkdir(parents=True, exist_ok=True)
URL = "http://127.0.0.1:5174/storyboard-preview?path=edu_videos%2Ftansuo%2Ft01_inside_a_chip"
board = json.loads((TOPIC / "storyboard/storyboard.json").read_text(encoding="utf-8"))
shots = [shot for scene in board["scenes"] for shot in scene["shots"]]
assert len(board["scenes"]) == 8 and len(shots) == 34
assert all(shot.get("image", {}).get("path") for shot in shots)
assert all(shot["id"] == "v7_34" or (ROOT / shot["framePrompt"]).is_file() for shot in shots)
expected_labels = [f"镜头 {shot['id']}" for shot in shots]
local_sha = {shot["id"]: hashlib.sha256((ROOT / shot["image"]["path"]).read_bytes()).hexdigest() for shot in shots}

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors = []
    failed_responses = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda response: failed_responses.append({"url": response.url, "status": response.status})
            if response.status >= 400 else None)
    page.goto(URL, wait_until="domcontentloaded", timeout=60000)
    cards = page.locator("li.storyboard-card")
    cards.first.wait_for(state="visible", timeout=30000)
    assert cards.count() == 34, cards.count()
    labels = [cards.nth(index).get_attribute("aria-label") for index in range(34)]
    assert labels == expected_labels, labels
    sources = {}
    for index, shot in enumerate(shots):
        card = cards.nth(index)
        card.scroll_into_view_if_needed()
        image = card.locator("img").first
        image.wait_for(state="visible", timeout=15000)
        handle = image.element_handle()
        page.wait_for_function("img => img.complete && img.naturalWidth > 0", arg=handle, timeout=30000)
        sources[shot["id"]] = image.get_attribute("src")
        source_path = urllib.parse.parse_qs(urllib.parse.urlparse(sources[shot["id"]]).query)["path"][0]
        assert source_path == shot["image"]["path"]
        if shot["id"] in {"v7_01", "v7_10b", "v7_25", "v7_36"}:
            card.screenshot(path=str(OUT / f"{shot['id']}.png"))
    assert not errors and not failed_responses, {"errors": errors, "responses": failed_responses}
    heading = page.locator(".storyboard-head").inner_text()
    assert "34 镜" in heading and "34/34" in heading
    prompt_href = cards.first.get_by_role("link", name="出图 prompt").get_attribute("href")
    prompt_response = page.request.get("http://127.0.0.1:5174" + prompt_href)
    assert prompt_response.status == 200
    browser.close()

result = {
    "url": URL, "verified_utc": datetime.now(timezone.utc).isoformat(),
    "scenes": 8, "shots": 34, "loaded_images": len(sources), "missing_or_broken_images": [],
    "labels": labels, "image_sha256": local_sha, "image_sources": sources,
    "prompt_link_http": prompt_response.status,
    "browser_errors": errors, "failed_responses": failed_responses,
    "scope": "34张故事板图片及整集页面的技术验证；独立视觉审查与用户审美验收另记"
}
(OUT / "verification.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"url": URL, "scenes": 8, "shots": 34, "loaded_images": len(sources),
                  "failed_responses": failed_responses, "browser_errors": errors}, ensure_ascii=False, indent=2))
