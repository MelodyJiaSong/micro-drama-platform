"""Verify the published episode/scene register and the original video players on localhost."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from math import floor

from playwright.sync_api import expect, sync_playwright
from series_files import CACHE, ROOT, E, read, sha, write

HOST = "http://127.0.0.1:8766"
URL = HOST + "/episode-preview?path=" + E.as_posix() + "&view=shots&scene="
MENU = ROOT / "series.json"
ROW_DATA = """
rows => rows.map(row => ({
 id:row.dataset.shot,
 times:[...row.querySelectorAll('[data-version]')].map(n=>[n.dataset.version,Number(n.textContent),n.dataset.adopted]),
 sources:[...row.querySelectorAll('.ss-durations [data-source]')].map(n=>[n.dataset.source,n.textContent]),
 red:[...row.querySelectorAll('.ss-durations .ss-used')].map(n=>[n.dataset.version || n.dataset.source,getComputedStyle(n).color]),
 counts:[...row.querySelectorAll('.ss-counts span')].map(n=>n.textContent),
 post:row.querySelector('.ss-output b')?.textContent || null
}))
"""


def order_key(t):
    dt = datetime.fromisoformat(t["recorded"])
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone(timedelta(hours=8)))
    return dt.timestamp(), t["submit"]


def row_expectation(page, version, row):
    takes = page["takes"]
    billed = {}
    for k in row["used"] + row["other"]:
        t = takes[k]
        if t.get("singleShot") == row["id"] and t.get("credits", 0) > 0:
            billed[t["submit"]] = t
    ordered = sorted(billed.values(), key=order_key)
    unused = sum(t["credits"] for t in ordered if t["id"] not in version["adopted"])
    total = sum(t["credits"] for t in ordered)
    frames = sum(c["end"] - c["start"] for c in row["clips"])
    cost = [f"本镜扣费 {len(ordered)} 次", f"共 {total:,} 积分"]
    external = sorted(
        (takes[k] for k in row["used"] if takes[k]["submit"] not in billed),
        key=order_key,
    )
    if not ordered and not row["used"]:
        external = sorted(
            (takes[k] for k in row["other"] if takes[k]["credits"] > 0), key=order_key
        )
    if not ordered and external:
        paid = [t for t in external if t["credits"] > 0]
        amount = sum(t["credits"] for t in paid)
        cost = [f"原片扣费 {len(paid)} 次", f"共 {amount:,} 积分"]
        if any(sum(t["id"] in s["used"] for s in version["shots"]) > 1 for t in paid):
            cost.append("同笔只计一次")
    if ordered and version["reviewed"]:
        cost.append(f"本版未用 {unused:,} 积分")
    if not version["reviewed"]:
        cost.append("尚未剪辑")
    elif not frames:
        cost.append("本版未剪入")
    seconds = floor(frames * 100 / page["fps"] + 0.5) / 100
    return {
        "id": row["id"],
        "sources": [
            [
                t["id"],
                f"{t['generatedSeconds']} 秒 · {t['credits']:,} 积分"
                if ordered
                else str(t["generatedSeconds"]),
            ]
            for t in external
        ],
        "times": [
            [t["id"], t["generatedSeconds"], str(t["id"] in row["used"]).lower()]
            for t in ordered
        ],
        "red": sorted([[k, "rgb(187, 36, 45)"] for k in row["used"]]),
        "counts": cost,
        "post": f"{seconds:.2f} 秒".replace(".00 秒", " 秒") if frames else None,
    }


def check_source(browser, loc, k, t):
    loc(".ss-count-help summary").click()
    loc(f'[data-receipt="{k}"]').click()
    raw = loc(f'.ss-raw video[data-take="{k}"]')
    raw.scroll_into_view_if_needed()
    browser.wait_for_function(
        """k=>{
        const el=document.querySelector('.ss-raw video[data-take="'+k+'"]');
        return el && el.readyState>=1 && !el.seeking && !el.error && el.paused
    }""",
        arg=k,
    )
    meta = raw.evaluate("""v=>{
        const box=v.closest('.ss-body');
        const path=u=>new URL(u).searchParams.get("path");
        return [v.currentTime,v.duration,v.videoWidth,path(v.currentSrc),
            path(box.querySelector('a[download]').href),box.querySelector('.ss-prompt').textContent.trim(),
            [...box.querySelectorAll('.ss-refs article')].map(r=>path(r.querySelector('img,audio,video').src))];
    }""")
    assert (
        meta[0] == 0
        and abs(meta[1] - t["generatedSeconds"]) < 0.15
        and meta[2] == t["width"]
    ), (k, meta[:3])
    assert meta[3] == meta[4] == t["video"], (k, meta[3:5])
    assert meta[5] == t["text"].strip() and meta[6] == [
        r.get("thumb", r["snapshot"]) for r in t["refs"]
    ], k
    raw.locator("xpath=ancestor::li[@data-shot]").locator(".ss-rowhead").click()


def check_version(browser, page, v, seen):
    loc = browser.locator
    key = page["part"], page["id"], v["id"]
    if len(page["variants"]) > 1:
        box = browser.get_by_label("核对版本", exact=True)
        if box.input_value() != v["id"]:
            box.select_option(v["id"])
        expect(box).to_have_value(v["id"])
    rows = loc(".ss-rows > li[data-shot]")
    expect(rows).to_have_count(len(v["shots"]))
    expect(loc(".ss-check .ss-checks li")).to_have_count(len(v["checks"]))
    expect(loc(".ss-bggrid button").first).to_be_visible()
    for row, data in zip(v["shots"], rows.evaluate_all(ROW_DATA), strict=True):
        data["red"].sort()
        target = row_expectation(page, v, row)
        assert target == data, (key, row["id"], data, target)
    keys = {k for s in v["shots"] for k in s["used"] + s["other"]}
    ledger = loc(".ss-ledger button").evaluate_all("els=>els.map(b=>b.dataset.receipt)")
    assert len(keys) == len(ledger) and set(ledger) == keys, key
    # A borrowed source may already be open in another shot on this page.
    if keys - seen:
        for head in loc(".ss-row.is-open .ss-rowhead").all():
            head.click()
    for k in ledger:
        if k not in seen:
            check_source(browser, loc, k, page["takes"][k])
            seen.add(k)


def main():
    manifest = read(MENU)
    digest = sha(MENU)
    seen, available, errors = set(), set(), []
    rows = versions = 0
    checked = []
    with sync_playwright() as pw:
        edge = pw.chromium.launch(channel="msedge", headless=True)
        pg = edge.new_page(viewport={"width": 1512, "height": 1000})
        pg.set_default_timeout(15000)
        pg.on("pageerror", lambda e: errors.append(str(e)[:180]))
        pg.on(
            "response",
            lambda r: (
                errors.append([r.status, r.url[:200]])
                if r.status >= 400 and "/api/" in r.url
                else None
            ),
        )
        part = None
        for item in manifest["scenes"]:
            sid = item["id"]
            page = read(ROOT / "series" / f"{item['part']}_{sid}.json")
            assert item["revision"] == page["revision"]
            if part != item["part"]:
                part = item["part"]
                assert pg.goto(
                    URL + sid + "&part=" + part, wait_until="domcontentloaded"
                ).ok
            node = pg.locator(
                f'[role=treeitem][data-path$="/shot-review/{part}/{sid}"]'
            )
            node.click()
            expect(node).to_have_attribute("aria-selected", "true")
            expect(pg.locator(".ss-top h1 span")).to_have_text(sid.upper())
            expect(pg.locator(".ss-top h1")).to_contain_text(page["title"])
            available.update(page["takes"])
            for v in page["variants"]:
                check_version(pg, page, v, seen)
                versions += 1
                rows += len(v["shots"])
            checked.append(part + "/" + sid)
            result = {
                "index": digest,
                "pages": checked,
                "versions": versions,
                "rows": rows,
                "originals": sorted(seen),
                "errors": errors,
            }
            write(CACHE / "browser.json", result)
            if page["takes"] or len(checked) % 10 == 0:
                print(checked[-1], versions, rows, len(seen), errors[:1], flush=True)
        edge.close()
    assert not errors and seen == available and sha(MENU) == digest, (
        errors[:4],
        sorted(available - seen)[:4],
    )
    print("OK", len(checked), versions, rows, len(seen))


if __name__ == "__main__":
    main()
