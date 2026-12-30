from pathlib import Path
import pymupdf
from playwright.sync_api import sync_playwright
import html

ROOT = Path(__file__).resolve().parents[1]
TOPIC = ROOT.parent.parent / "02_topic/t08_buffett_after_handoff"
OUT = ROOT / "previews/references"
OUT.mkdir(parents=True, exist_ok=True)


def crop_pdf(relative, page_index, terms, output, before=100, after=150):
    doc = pymupdf.open(TOPIC / relative)
    page = doc[page_index]
    rects = []
    for term in terms:
        rects.extend(page.search_for(term))
    if not rects:
        raise RuntimeError(f"Terms not found: {relative} {terms}")
    union = rects[0]
    for rect in rects[1:]:
        union |= rect
    clip = pymupdf.Rect(35, max(0, union.y0 - before), page.rect.width - 35, min(page.rect.height, union.y1 + after))
    pix = page.get_pixmap(matrix=pymupdf.Matrix(2.2, 2.2), clip=clip, alpha=False)
    pix.save(OUT / output)
    print(output, "page", page_index + 1, "clip", clip, "size", pix.width, pix.height)


crop_pdf("assets/source/02_estate_execution/berkshire_obituary_20261201.pdf", 0, ["passed away peacefully"], "m02_obituary.png", 180, 130)
crop_pdf("assets/source/02_estate_execution/berkshire_chair_handoff_20260918.pdf", 0, ["Howard G. Buffett"], "m08_chair_handoff.png", 210, 230)
crop_pdf("assets/source/01_share_conversion/berkshire_donation_20261116.pdf", 0, ["6,150"], "m03_conversion.png", 170, 190)
crop_pdf("assets/source/01_share_conversion/berkshire_proxy_2026.pdf", 2, ["one-ten-thousandth"], "m04_voting.png", 100, 130)
crop_pdf("assets/source/01_share_conversion/sec_13da_20261117.pdf", 2, ["29.6%"], "m05_snapshot.png", 120, 180)
crop_pdf("assets/source/02_estate_execution/berkshire_donation_2034_goal_20260714.pdf", 0, ["December 31, 2034"], "m07_2034_goal.png", 120, 160)

xml = (TOPIC / "assets/source/01_share_conversion/sec_form4_20261117.xml").read_text(encoding="utf-8")
needle = "Each of these reported transactions was a gift from Warren E. Buffett to a charitable organization."
assert needle in xml
content = "<transactionCode>G</transactionCode>\n\n" + needle
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1400, "height": 620})
    page.set_content(f'''<!doctype html><meta charset="utf-8"><style>body{{margin:0;background:#f7f5ef;color:#192735;font:32px Consolas,monospace}}pre{{white-space:pre-wrap;padding:48px;line-height:1.6}}mark{{background:#ffe19a;color:#7a4300;padding:4px 8px}}</style><pre>{html.escape(content).replace('gift', '<mark>gift</mark>')}</pre>''')
    page.screenshot(path=str(OUT / "m06_gift.png"), full_page=True)
    browser.close()
print("m06_gift.png exact Form 4 transaction code and footnote F1")
