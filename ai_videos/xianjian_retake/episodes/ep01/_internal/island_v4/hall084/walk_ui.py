"""Walk the six permanent destinations and check all referenced media in headless Edge."""

from datetime import datetime, timedelta, timezone
from math import floor

from playwright.sync_api import expect, sync_playwright

from .segments import E, W, read, save

H = "http://127.0.0.1:8766"
root = E / "_internal/scene_shots"
index = read(root / "index.json")
batch = root / index["sha"][:12]
url = H + "/episode-preview?path=" + E.as_posix() + "&view=shots&scene="


def locator(s):
    return pg.locator(s)


def cut_time(frames):
    hundredths = floor(frames * 100 / index["fps"] + 0.5)
    return f"{hundredths / 100:.2f} 秒"


def recorded(t):
    stamp = datetime.fromisoformat(t["recorded"])
    if not stamp.tzinfo:
        stamp = stamp.replace(tzinfo=timezone(timedelta(hours=8)))
    return stamp.timestamp()


def check_usage(head, row, db):
    def sort_key(k):
        return recorded(db[k]), db[k]["submit"]

    by_submit = {db[k]["submit"]: k for k in row["used"] + row["other"]}
    order = sorted(
        (
            k
            for k in by_submit.values()
            if db[k].get("singleShot") == row["id"] and db[k].get("credits", 0) > 0
        ),
        key=sort_key,
    )
    outside = sorted((k for k in row["used"] if k not in order), key=sort_key)
    initial = next(
        (k for k in order if k in row["used"]), order[-1] if order else outside[0]
    )
    cost = sum(db[k]["credits"] for k in order)
    unused = sum(db[k]["credits"] for k in order if not db[k]["usedIn"])
    counts = [f"本镜扣费 {len(order)} 次", f"共 {cost:,} 积分"]
    if order:
        counts.append(f"本版未用 {unused:,} 积分")
    else:
        receipts = [db[k] for k in outside if db[k]["credits"] > 0]
        amount = sum(t["credits"] for t in receipts)
        counts = [f"原片扣费 {len(receipts)} 次", f"共 {amount:,} 积分"]
        if any(len(t["usedIn"]) > 1 for t in receipts):
            counts.append("同笔只计一次")
    labels = head.locator(".ss-durations [data-source]").all_text_contents()
    assert labels == [
        (
            f"{db[k]['generatedSeconds']} 秒 · {db[k]['credits']:,} 积分"
            if order
            else str(db[k]["generatedSeconds"])
        )
        for k in outside
    ], (row["id"], labels)
    assert head.locator(".ss-counts span").all_text_contents() == counts, row["id"]
    actual = head.locator("[data-version]").evaluate_all(
        """els=>els.map(e=>[e.dataset.version,Number(e.textContent),e.dataset.adopted,
                             getComputedStyle(e).color])"""
    )
    assert [t[:3] for t in actual] == [
        [k, db[k]["generatedSeconds"], str(k in row["used"]).lower()] for k in order
    ], (row["id"], actual, order)
    assert all(
        (color == "rgb(187, 36, 45)") == (k in row["used"]) for k, _, _, color in actual
    )
    before, after = [], []
    for k in row["used"]:
        sec = db[k]["generatedSeconds"]
        assert type(sec) is int and sec > 0, k
        before.append(f"{sec} 秒")
        after.append(
            cut_time(
                sum(
                    s["end"] - s["at"]
                    for s in row["spans"]
                    if not s.get("layer") and s["take"] == k
                )
            )
        )
    return before, after, order + outside, initial


def check_original(li, row, take):
    k = take["id"]
    raw = li.locator(".ss-raw video")
    expect(raw).to_have_attribute("data-take", k)
    pg.wait_for_function(
        """p=>{const v=document.querySelector(".ss-raw video");
        return v && v.readyState>=1 && !v.seeking && !v.error &&
          new URL(v.currentSrc).searchParams.get("path")===p}""",
        arg=take["video"],
    )
    m = meta(raw)
    assert m[0] == 0 and m[4] and m[2] == take["width"] and m[-1] == take["video"], (
        k,
        m,
    )
    assert abs(m[1] - take["generatedSeconds"]) < 0.12, (k, m)
    assert (
        raw.evaluate("v=>new URL(v.poster).searchParams.get('path')")
        == take["rawPoster"]
    )
    assert li.locator(".ss-raw a[download]").get_attribute("href") == raw.get_attribute(
        "src"
    )
    details = f"{take['generatedSeconds']} 秒 · {take['credits']:,} 积分"
    assert li.locator(".ss-original-actions span").text_content() == details
    assert li.locator(".ss-output b").text_content() == cut_time(
        row["end"] - row["start"]
    ).replace(".00 秒", " 秒")
    marked = li.locator(".ss-input-list .ss-used[data-version]").evaluate_all(
        "els=>els.map(e=>e.dataset.version)"
    )
    marked.extend(
        li.locator(".ss-insert[data-source]").evaluate_all(
            "els=>els.map(e=>e.dataset.source)"
        )
    )
    assert sorted(marked) == sorted(row["used"]), (row["id"], k, marked)
    expect(li.locator(".ss-original-list button[aria-pressed=true]")).to_have_attribute(
        "data-take", k
    )


def go(s, extra=""):
    assert pg.goto(url + s + extra, wait_until="domcontentloaded").ok
    try:
        locator(".ss-check,.ss-error").first.wait_for(timeout=18000)
    except:
        print(locator("body").inner_text()[-520:])
        raise
    if locator(".ss-error").count() > 0:
        print("ERR", locator(".ss-error").first.inner_text(), flush=True)
    locator(".ss-check").first.wait_for(timeout=5000)


def wait_players():
    pg.wait_for_function(
        """()=>document.querySelectorAll(".ss-players video").length===2 &&
           Array.from(document.querySelectorAll(".ss-players video")).every(v=>v.readyState>=1 && !v.error)""",
        timeout=15000,
    )


def meta(v):
    return v.evaluate(
        'v=>[v.currentTime,v.duration,v.videoWidth,v.readyState,v.paused,new URL(v.src).searchParams.get("path")]'
    )


def check_error(res):
    if res.status >= 400 and ("scene_shots" in res.url or "renders" in res.url):
        errors.append([res.status, res.url[:180]])


with sync_playwright() as pw:
    browser = pw.chromium.launch(
        channel="msedge",
        headless=True,
        args=["--autoplay-policy=no-user-gesture-required"],
    )
    pg = browser.new_page(viewport={"width": 1512, "height": 1000})
    errors = []
    pg.set_default_timeout(18000)
    pg.on("pageerror", lambda e: errors.append(str(e)[:180]))
    pg.on("response", check_error)
    receipts = []
    sources = set()
    boards = 0
    comparisons = 0
    backs = 0
    selections = 0
    ledger_selections = 0
    defaults = {}
    go("s2")
    nav = locator('[role=treeitem][data-path*="/shot-review/s"]')
    expect(nav).to_have_count(len(index["scenes"]))
    for chapter in index["scenes"]:
        sid = chapter["id"]
        doc = read(batch / (sid + ".json"))
        nav.filter(has_text=sid.upper() + " · ").click()
        expect(locator(".ss-top h1 span")).to_have_text(sid.upper())
        expect(
            locator(
                '[role=treeitem][aria-selected=true][data-path$="/shot-review/'
                + sid
                + '"]'
            )
        ).to_be_visible()
        rows = locator(".ss-rows li[data-shot]")
        expect(locator(".ss-listhead h2")).to_contain_text(
            f"{chapter['count']} 镜 · 正片 "
            + cut_time(chapter["end"] - chapter["start"])
        )
        bills = {t["submit"]: t for t in doc["takes"].values()}
        used_bills = {
            doc["takes"][k]["submit"] for r in doc["shots"] for k in r["used"]
        }
        total = sum(t["credits"] for t in bills.values())
        used_fees = sum(bills[s]["credits"] for s in used_bills)
        summary = locator(".ss-count-help summary")
        expect(summary).to_be_visible()
        expect(summary).to_have_text("查看本场全部原片")
        expect(locator(".ss-count-help")).to_contain_text(
            f"本场可查看 {chapter['takes']} 条原片，剪入 {chapter['used']} 条。"
            f"按提交编号去重，共 {total:,} 积分，本版未用 {total - used_fees:,} 积分"
        )
        assert not any(
            token in locator(".ss-shots").inner_text()
            for token in ("单独生成", "组内生成", "借用原片")
        )
        expect(rows).to_have_count(chapter["count"])
        assert rows.evaluate_all("els=>els.map(el=>el.dataset.shot)") == [
            r["id"] for r in doc["shots"]
        ]
        expect(locator(".ss-raw video")).to_have_count(1)
        expect(locator(".ss-players video")).to_have_count(0)
        if locator(".ss-background .ss-line button").count():
            locator(".ss-background .ss-line button").click()
        expect(locator(".ss-bggrid button")).to_have_count(len(doc["backgrounds"]))
        for n, back in enumerate(doc["backgrounds"]):
            locator(".ss-bggrid button").nth(n).click()
            expect(locator(".ss-modal[open] img")).to_be_visible()
            target = doc["takes"][back["take"]]["refs"][back["ref"]]
            pg.wait_for_function(
                "p=>{let v=document.querySelector('.ss-modal[open] img');return v&&v.naturalWidth>0&&new URL(v.src).searchParams.get('path')===p}",
                arg=target["snapshot"],
            )
            locator(".ss-modal[open]").get_by_text("关闭", exact=True).click()
            backs += 1
        for n, c in enumerate(doc["checks"]):
            locator(".ss-compare").nth(n).click()
            expect(locator(".ss-modal[open] h3")).to_have_text(c["title"])
            pg.wait_for_function(
                "()=>{let vs=Array.from(document.querySelectorAll('.ss-pair video'));return vs.length===2&&vs.every(v=>v.readyState>0&&!v.error)}"
            )
            locator(".ss-pair").get_by_text("定位关键帧", exact=True).click()
            pg.wait_for_function(
                "()=>Array.from(document.querySelectorAll('.ss-pair video')).every(v=>!v.seeking)"
            )
            for i, p in enumerate(c["pair"]):
                m = meta(locator(".ss-pair video").nth(i))
                assert (
                    m[2] > 0
                    and m[-1].endswith("/" + p["clip"])
                    and abs(m[0] * index["fps"] + p["start"] - p["focus"]) < 1
                ), (m, p)
            locator(".ss-pair").get_by_text("关闭", exact=True).click()
            comparisons += 1
        for n, row in enumerate(doc["shots"]):
            li = rows.nth(n)
            head = li.locator(".ss-rowhead")
            before, after, expected, initial = check_usage(li, row, doc["takes"])
            if head.get_attribute("aria-expanded") != "true":
                assert (
                    head.locator(".ss-thumbs img").evaluate(
                        "el=>new URL(el.src).searchParams.get('path')"
                    )
                    == doc["takes"][initial]["rawPoster"]
                )
                head.click()
            li.locator(".ss-raw video").scroll_into_view_if_needed()
            expect(li.locator(".ss-players video")).to_have_count(0)
            check_original(li, row, doc["takes"][initial])
            defaults[f"{sid}_{row['id']}"] = initial
            buttons = li.locator(".ss-original-list button")
            vals = buttons.evaluate_all("els=>els.map(e=>e.dataset.take)")
            assert vals == expected, (sid, row["id"], vals, expected)
            li.locator(".ss-cut-review summary").click()
            expect(li.locator(".ss-players video")).to_have_count(2)
            assert (
                li.locator(".ss-usage tbody td:nth-child(2)").all_text_contents()
                == before
            )
            assert li.locator(
                ".ss-usage tbody td:nth-child(3)"
            ).all_text_contents() == [
                f"{doc['takes'][k]['credits']:,} 积分" for k in row["used"]
            ]
            assert (
                li.locator(".ss-usage tbody td:last-child").all_text_contents() == after
            )
            head.scroll_into_view_if_needed()
            li.locator(".ss-players").scroll_into_view_if_needed()
            wait_players()
            left = meta(li.locator(".ss-players video").nth(1))
            assert left[2] == 1280 and left[-1].endswith("/" + row["clip"]), (n, left)
            for i in reversed(range(len(row["previews"]))):
                b = row["previews"][i]
                if i + 1 != len(row["previews"]):
                    li.locator('select[aria-label="选择预览版本"]').select_option(
                        str(i)
                    )
                pg.wait_for_function(
                    'p=>{const v=document.querySelector(".ss-players section:first-child video");return v&&v.readyState>=1&&v.videoWidth>0&&new URL(v.src).searchParams.get("path")===p}',
                    arg=b["clip"],
                )
                boards += 1
            for idx, k in enumerate(vals):
                t = doc["takes"][k]
                if idx or k != initial:
                    buttons.nth(idx).click()
                check_original(li, row, t)
                actual = [
                    (
                        r["id"],
                        sum(
                            p["end"] - p["at"]
                            for p in r["spans"]
                            if p["take"] == k and not p.get("layer")
                        ),
                    )
                    for r in doc["shots"]
                    if k in r["used"]
                ]
                if len(actual) > 1 or (actual and k not in row["used"]):
                    assert li.locator(".ss-shared b").text_content() == cut_time(
                        sum(v for _, v in actual)
                    )
                    assert li.locator(".ss-shared button").all_text_contents() == [
                        f"{key.upper()} · {cut_time(v)}" for key, v in actual
                    ]
                selections += 1
                assert (
                    li.locator(".ss-prompt").text_content().strip() == t["text"].strip()
                ), (
                    sid,
                    k,
                    row["id"],
                )
                assert li.locator(".ss-refs article").count() == len(t["refs"])
                paths = li.locator(".ss-refs article").evaluate_all(
                    """els=>els.map(el=>new URL(el.querySelector("img,audio,video").src).searchParams.get("path"))"""
                )
                assert paths == [x.get("thumb", x["snapshot"]) for x in t["refs"]]
                sources.add(k)
            receipts.append([sid, row["id"], row["used"], len(vals)])
            head.click()
        for k, t in doc["takes"].items():
            if k in sources:
                continue
            summary.click()
            locator(f'.ss-ledger button[data-receipt="{k}"]').click()
            li = locator("li[data-shot]:has(.ss-row.is-open)")
            expect(li).to_have_count(1)
            row = next(
                r for r in doc["shots"] if r["id"] == li.get_attribute("data-shot")
            )
            li.locator(".ss-raw video").scroll_into_view_if_needed()
            check_original(li, row, t)
            assert li.locator(".ss-prompt").text_content().strip() == t["text"].strip()
            assert li.locator(".ss-refs article").count() == len(t["refs"])
            assert li.locator(".ss-refs article").evaluate_all(
                """els=>els.map(el=>new URL(el.querySelector("img,audio,video").src).searchParams.get("path"))"""
            ) == [x.get("thumb", x["snapshot"]) for x in t["refs"]]
            ledger_selections += 1
            sources.add(k)
            li.locator(".ss-rowhead").click()
        print(
            sid,
            "OK",
            len(receipts),
            len(sources),
            boards,
            comparisons,
            backs,
            "errors",
            errors[:2],
            flush=True,
        )
        save(
            W / "active_ui_check.json",
            {
                "sha": index["sha"],
                "shots": receipts,
                "takes": sorted(sources),
                "time_and_counts": len(receipts),
                "credit_checks": len(sources),
                "source_selections": selections,
                "ledger_selections": ledger_selections,
                "original_defaults": defaults,
                "boards": boards,
                "pairs": comparisons,
                "backgrounds": backs,
                "errors": errors,
            },
        )
    assert (
        len(sources) == index["takes"]
        and len(receipts) == index["count"] == len(defaults)
        and not errors
    )
    assert selections == sum(row[3] for row in receipts)
    browser.close()
