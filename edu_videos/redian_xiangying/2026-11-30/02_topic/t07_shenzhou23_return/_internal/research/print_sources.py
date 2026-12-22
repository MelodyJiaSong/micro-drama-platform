from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SOURCES = [
    ("https://news.cctv.com/2026/11/30/ARTIFMbdmDuyCB4SFf1jRa7U261130.shtml", "assets/source/01_crew_rotation/cctv_return_report.pdf"),
    ("https://www.news.cn/20261124/68af4be6941d400eb6376fddc94da43e/c.html", "assets/source/01_crew_rotation/xinhua_year_mission.pdf"),
    ("https://www.cmse.gov.cn/xwzx/202611/t20261128_57909.html", "assets/source/01_crew_rotation/cmse_handover.pdf"),
    ("https://www.space.com/space-exploration/human-spaceflight/pakistan-astronaut-returns-earth-from-tiangong-space-station-china-shenzhou-23-mission", "assets/source/01_crew_rotation/spacecom_return.pdf"),
    ("https://www.nasa.gov/news-release/nasa-astronaut-scott-kelly-returns-safely-to-earth-after-one-year-mission/", "assets/source/01_crew_rotation/nasa_one_year_mission.pdf"),
    ("https://www.chinanews.com.cn/gn/2026/11-25/10737311.shtml", "assets/source/02_joint_experiments/chinanews_four_experiments.pdf"),
    ("https://www.chinanews.com.cn/gn/2026/11-24/10736775.shtml", "assets/source/02_joint_experiments/chinanews_zeeshan_tasks.pdf"),
]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe")
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    for url, relative in SOURCES:
        target = ROOT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            page.emulate_media(media="screen")
            page.pdf(path=str(target), format="A4", print_background=True)
            print(f"OK {relative} {target.stat().st_size}", flush=True)
        except Exception as exc:
            print(f"FAIL {relative} {exc!r}", flush=True)
    browser.close()
