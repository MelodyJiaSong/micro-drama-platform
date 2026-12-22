from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
import hashlib
import html
import json

ROOT = Path(__file__).resolve().parents[1]
TOPIC = ROOT.parent.parent / "02_topic/t08_buffett_after_handoff"
PORTRAIT = TOPIC / "assets/source/02_estate_execution/warren_buffett_npr_getty.webp"
REF = ROOT / "previews/references"

TEXT = {
    "zh": {
        "header": "热点相迎 · 巴菲特剩余表决权",
        "s1": ("执行人未披露", "先看11月这笔转换", "12月1日 · 巴菲特去世，96岁"),
        "s2": ("职位早已交接", "真正待披露：剩余表决权执行", "CEO与董事长不是12月1日才换"),
        "s3": ("1股A → 1,500股B", "股数变多 ≠ 财富增加", "11月16日 · 6,150 A → 9,225,000 B"),
        "s4": ("转换所得B股合计 = 0.15票", "单股A转B对应表决权重减少85%", "不是总表决权 · 不是死亡当天新降幅"),
        "s5": ("只是11月快照", "29.6%不是去世后的新答案", "先定位日期，再高亮表决权"),
        "s6": ("2034目标，7月已公开", "收股方 ≠ 当前执行人", "四个基金会只接收11月已捐B股"),
        "s7": ("捐出不等于卖出", "Form 4原文 → gift", "以后仍可能出售 · 回购也会改变控制权"),
        "s8": ("职位 / 股权 / 抛售", "别混成一件事", "执行待披露，继续追文件"),
    },
    "en": {
        "header": "Hotspot explainer · Buffett's remaining votes",
        "s1": ("No executor disclosed", "Start with this November conversion", "Dec. 1 · Buffett dies at 96"),
        "s2": ("The jobs already changed hands", "Still unknown: who exercises the remaining votes", "The CEO and chair did not change on Dec. 1"),
        "s3": ("1 A share → 1,500 B shares", "More shares ≠ more wealth", "Nov. 16 · 6,150 A → 9,225,000 B"),
        "s4": ("The converted B shares = 0.15 votes", "85% less voting weight per converted A share", "Not Buffett's total · Not a new drop on his death"),
        "s5": ("Just a November snapshot", "29.6% is not a new answer after his death", "Find the date, then highlight voting power"),
        "s6": ("The 2034 goal was public in July", "Recipients ≠ current executor", "Four foundations received November's B shares"),
        "s7": ("A gift is not a market sale", "Form 4 footnote → gift", "They could sell later · Buybacks also change control"),
        "s8": ("Leadership / ownership / selling", "Three different things", "Executor undisclosed. Follow the filings."),
    },
}

CSS = """
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1920px;background:#07111f;color:#f3f7fb;font-family:'Noto Sans SC','Noto Sans CJK SC',Arial,sans-serif}body{position:relative;overflow:hidden}.top{position:absolute;left:64px;right:64px;top:52px;display:flex;justify-content:space-between;align-items:center;color:#9cc4d9;font-size:25px;letter-spacing:1px}.top b{color:#63d4ff;font-weight:600}.stage{position:absolute;left:64px;right:64px;top:140px;height:1080px;border-radius:28px;overflow:hidden;background:#0d2235;border:1px solid #244158;padding:38px}.stage.photo{padding:0}.stage.photo img{width:100%;height:100%;object-fit:cover}.shade{position:absolute;inset:0;background:linear-gradient(180deg,transparent 48%,rgba(7,17,31,.9))}.caption{position:absolute;left:64px;right:64px;top:1280px}.caption h1{font-size:62px;line-height:1.18;margin:0 0 26px;font-weight:750;letter-spacing:-1px}.caption h1 em{color:#63d4ff;font-style:normal}.caption p{font-size:39px;line-height:1.45;margin:0 0 12px;color:#d7e5ef}.caption p.small{font-size:29px;color:#9fb9ca}.source{position:absolute;left:64px;right:64px;bottom:82px;font-size:25px;color:#a9c7da;line-height:1.5}.tag{display:inline-block;padding:8px 15px;border:1px solid #68869b;border-radius:999px;color:#c1d8e7;margin:0 8px 8px 0;background:#0b1c2bcc}.tag.amber{border-color:#b98637;color:#ffdaa0}.tag.green{border-color:#38856c;color:#9be4c7}.en .caption h1{font-size:54px}.en .caption p{font-size:34px}.en .caption p.small{font-size:27px}.badge{display:inline-block;padding:12px 18px;border-radius:12px;background:#102a40;color:#9cc4d9;font-size:27px}.roles{display:flex;flex-direction:column;gap:24px}.role{border-radius:24px;padding:28px 32px;background:linear-gradient(145deg,#173e59,#0e283d);border:1px solid #42647e;display:grid;grid-template-columns:1fr auto;align-items:center}.role h2{font-size:39px;margin:0 0 10px}.role p{font-size:28px;color:#b8cfdd;margin:0}.role .status{font-size:28px;color:#9be4c7}.role.pending{border-color:#d6a94d;background:#30230e}.role.pending .status{color:#ffd58a}.conversion{height:100%;display:grid;grid-template-columns:280px 70px 1fr;align-items:center;gap:20px}.share-a{height:280px;border-radius:28px;background:linear-gradient(145deg,#1f5875,#123047);border:3px solid #63d4ff;display:flex;align-items:center;justify-content:center;font-size:100px;font-weight:800;color:#bdefff}.arrow{font-size:72px;color:#ffc66d;text-align:center}.bgrid{display:grid;grid-template-columns:repeat(10,1fr);gap:7px}.bgrid i{aspect-ratio:1;background:#d6a94d;border-radius:4px;opacity:.9}.grid-note{position:absolute;left:420px;right:50px;bottom:55px;text-align:center;color:#c6d8e4;font-size:28px}.vote{display:flex;flex-direction:column;gap:44px;padding-top:45px}.vote-row{display:grid;grid-template-columns:290px 1fr 150px;gap:22px;align-items:center;font-size:31px}.bar{height:80px;background:#142c40;border-radius:16px;overflow:hidden}.bar i{display:block;height:100%;background:linear-gradient(90deg,#2d9dc5,#63d4ff)}.bar.b i{width:15%;background:linear-gradient(90deg,#d6a94d,#ffc66d)}.formula{text-align:center;padding:30px;border-radius:22px;background:#102a40;font-size:42px;color:#e5f4fb}.limit{text-align:center;font-size:35px;color:#ffdaa0;line-height:1.4}.big-number{text-align:center;font-size:220px;font-weight:800;color:#63d4ff;line-height:1;padding-top:150px}.date{text-align:center;font-size:42px;color:#d7e5ef;margin-top:35px}.snapshot-note{position:absolute;left:50px;right:50px;bottom:55px;padding:24px;border-radius:20px;background:#102a40;color:#9fb9ca;font-size:24px;line-height:1.5;display:flex;flex-direction:column;gap:16px;align-items:flex-start}.executor{border:1px solid #d6a94d;background:#30230e;color:#ffdaa0;border-radius:18px;padding:20px 24px;font-size:28px}.timeline{height:170px;border-bottom:5px solid #42647e;position:relative;margin:0 20px 45px}.timeline .t7,.timeline .t34{position:absolute;top:35px}.timeline .t7{left:0}.timeline .t34{right:0;text-align:right}.timeline b{display:block;font-size:44px;color:#ffc66d}.timeline span{font-size:26px;color:#a9c7da}.gift-source{font-size:28px;color:#c5d9e6;margin-bottom:20px}.foundations{display:grid;grid-template-columns:1fr 1fr;gap:18px}.foundation{padding:25px 20px;border-radius:18px;background:#173e59;border:1px solid #42647e;font-size:25px;line-height:1.35;min-height:120px;display:flex;align-items:center}.flow-label{font-size:26px;color:#9cc4d9;margin-bottom:18px}.split{display:grid;grid-template-columns:1fr 1fr;gap:24px;height:700px}.split .panel{border-radius:24px;padding:34px;background:#173e59;border:1px solid #42647e;display:flex;flex-direction:column;justify-content:center;text-align:center}.panel h2{font-size:42px;margin:0 0 30px}.panel .word{font-size:88px;font-weight:800;color:#9be4c7;margin-bottom:30px}.panel.future .word{font-size:56px;color:#ffdaa0}.panel p{font-size:29px;line-height:1.5;color:#c6d8e4}.three{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}.three .mini{border-radius:20px;background:#173e59;border:1px solid #42647e;padding:28px 16px;min-height:250px;text-align:center}.mini b{display:block;font-size:31px;margin-bottom:20px;color:#63d4ff}.mini span{font-size:25px;color:#c6d8e4;line-height:1.45}.tracking{margin-top:45px;display:flex;gap:16px}.tracking span{flex:1;padding:20px 12px;border-radius:16px;background:#102a40;text-align:center;font-size:25px;color:#d7e5ef}
.obit-float{position:absolute;right:34px;bottom:34px;width:430px;max-height:300px;object-fit:cover;border:3px solid #d6a94d;border-radius:14px;box-shadow:0 16px 45px #0009}.evidence-split{display:flex;flex-direction:column;gap:22px;height:100%}.doc-shot{height:520px;border-radius:20px;overflow:hidden;background:#f7f5ef;border:3px solid #d6a94d}.doc-shot img{width:100%;height:100%;object-fit:cover;object-position:top}.role-stack{display:grid;grid-template-columns:1fr 1fr;gap:18px}.role-stack .role{padding:22px;display:block}.role-stack .role.pending{grid-column:1/-1}.role-stack .role h2{font-size:26px}.role-stack .role p{font-size:24px;margin:10px 0}.role-stack .role .status{font-size:24px}.source-strip{position:absolute;left:38px;right:38px;bottom:38px;height:190px;width:calc(100% - 76px);object-fit:cover;object-position:center;border:3px solid #42647e;border-radius:18px;background:#f7f5ef}.source-top{position:absolute;left:38px;right:38px;top:38px;width:calc(100% - 76px);height:200px;object-fit:cover;object-position:center;border:3px solid #42647e;border-radius:18px;background:#f7f5ef}.mechanism .vote{padding-top:245px;gap:27px}.mechanism .bar{height:100px}.mechanism .formula{padding:26px}.sec-focus{height:100%;display:flex;flex-direction:column;gap:20px}.sec-focus>img{width:100%;height:650px;object-fit:cover;object-position:top;border:3px solid #63d4ff;border-radius:18px;background:#f7f5ef}.snapshot-callout{display:flex;align-items:center;justify-content:space-between;padding:18px 28px;border-left:10px solid #63d4ff;background:#102a40}.snapshot-callout b{font-size:94px;color:#63d4ff}.snapshot-callout span{font-size:34px;color:#d7e5ef}.sec-focus .executor{font-size:26px}.goal-doc{width:100%;height:410px;object-fit:cover;object-position:center;border:3px solid #d6a94d;border-radius:18px;background:#f7f5ef}.flow-chart{margin-top:26px}.flow-chart .gift-source{text-align:center;padding:15px;border-radius:14px;background:#173e59}.flow-arrow{text-align:center;font-size:52px;line-height:1.2;color:#ffc66d}.foundations{position:relative;border-top:5px solid #d6a94d;padding-top:20px}.foundations:before{content:"";position:absolute;left:50%;top:-25px;width:5px;height:22px;background:#d6a94d}.flow-chart .executor{margin-top:20px}.gift-doc{width:100%;height:390px;object-fit:cover;object-position:center;border:3px solid #63d4ff;border-radius:18px;background:#f7f5ef}.gift-conclusion{text-align:center;font-size:40px;color:#9be4c7;padding:25px}.branches{display:grid;grid-template-columns:1fr 1fr;gap:26px;position:relative;padding-top:36px}.branches:before{content:"";position:absolute;left:25%;right:25%;top:0;border-top:4px solid #d6a94d}.branch{border-top:5px solid #d6a94d;padding:22px 18px;text-align:center;font-size:29px;line-height:1.45;color:#ffdaa0;background:#30230e66}.endgrid{display:flex;flex-direction:column;gap:22px;height:100%}.endgrid>img{width:100%;height:430px;object-fit:cover;object-position:top;border-radius:20px;border:3px solid #42647e;background:#f7f5ef}.endgroups{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}.endgroup{padding:24px 10px;border-bottom:3px solid #42647e;text-align:center}.endgroup b{display:block;font-size:34px;color:#63d4ff;margin-bottom:12px}.endgroup span{font-size:24px;line-height:1.45;color:#d7e5ef}.endgroup.pending b{color:#ffdaa0}.en .endgroup span{font-size:22px;white-space:nowrap}.endtrack{margin-top:30px;font-size:26px;line-height:1.55;color:#a9c7da}
"""


def source(key, lang):
    if key == "s1":
        return '<span class="tag amber">历史现场照片 / NPR / Getty</span><span class="tag">伯克希尔讣告</span>' if lang == "zh" else '<span class="tag amber">Archival photo / NPR / Getty</span><span class="tag">Berkshire obituary</span>'
    labels = {
        "s2": ("伯克希尔9月交接公告", "Berkshire Sept. handoff release"),
        "s3": ("伯克希尔11月公告 · SEC Form 4", "Berkshire Nov. release · SEC Form 4"),
        "s4": ("2026 proxy · 第3/13页", "2026 proxy · pp. 3/13"),
        "s5": ("SEC 13D/A · 原始TXT本地打印", "SEC 13D/A · local print of raw TXT"),
        "s6": ("伯克希尔7月/11月公告", "Berkshire July/Nov. releases"),
        "s7": ("SEC Form 4 · gift", "SEC Form 4 · gift"),
        "s8": ("伯克希尔公告 · 资料截至12月2日", "Berkshire releases · As of Dec. 2"),
    }
    value = labels[key][0 if lang == "zh" else 1]
    return f'<span class="tag">{html.escape(value)}</span>'


def stage(key, lang):
    z = lang == "zh"
    if key == "s1":
        return f'<div class="stage photo"><img src="{PORTRAIT.as_uri()}"><div class="shade"></div><img class="obit-float" src="{(REF / "m02_obituary.png").as_uri()}"></div>'
    if key == "s2":
        roles = [
            ("CEO · Greg Abel", "1月1日" if z else "Jan. 1", "已交接" if z else "Completed", ""),
            ("董事长 · Howard Buffett" if z else "Chair · Howard Buffett", "9月18日" if z else "Sept. 18", "已交接" if z else "Completed", ""),
            ("剩余表决权执行" if z else "Remaining voting-power executor", "12月1日后" if z else "After Dec. 1", "待披露" if z else "Undisclosed", "pending"),
        ]
        cards = ''.join(f'<div class="role {cls}"><h2>{a}</h2><p>{b}</p><div class="status">{c}</div></div>' for a,b,c,cls in roles)
        return f'<div class="stage"><div class="evidence-split"><div class="doc-shot"><img src="{(REF / "m08_chair_handoff.png").as_uri()}"></div><div class="role-stack">{cards}</div></div></div>'
    if key == "s3":
        cells = ''.join('<i></i>' for _ in range(150))
        note = "150格 × 每格10股 = 1,500股B" if z else "150 cells × 10 shares = 1,500 B shares"
        return f'<div class="stage"><div class="conversion" style="height:660px"><div class="share-a">A</div><div class="arrow">→</div><div class="bgrid">{cells}</div></div><div class="grid-note" style="bottom:250px;left:120px;right:120px;text-align:center;font-size:25px;white-space:nowrap">{note}</div><img class="source-strip" src="{(REF / "m03_conversion.png").as_uri()}"></div>'
    if key == "s4":
        a = "1股A" if z else "1 A share"
        b = "转换所得1,500股B" if z else "1,500 converted B shares"
        limit = "仅指单股A转B机制" if z else "Per-share A→B conversion only"
        one_vote = "1票" if z else "1 vote"
        point_votes = "0.15票" if z else "0.15 votes"
        return f'<div class="stage mechanism"><img class="source-top" src="{(REF / "m04_voting.png").as_uri()}"><div class="vote"><div class="vote-row"><span>{a}</span><div class="bar"><i style="width:100%"></i></div><b>{one_vote}</b></div><div class="vote-row"><span>{b}</span><div class="bar b"><i></i></div><b>{point_votes}</b></div><div class="formula">1,500 × 1/10,000 = 0.15</div><div class="limit">−85% · {limit}</div></div></div>'
    if key == "s5":
        note = "182,140股A · 1,162股B · 12.9%经济权益" if z else "182,140 A · 1,162 B · 12.9% economic interest"
        pending = "当前法律行使人：待披露" if z else "Current legal executor: undisclosed"
        return f'<div class="stage"><div class="sec-focus"><img src="{(REF / "m05_snapshot.png").as_uri()}"><div class="snapshot-callout"><b>29.6%</b><span>2026-11-16</span></div><div class="executor">{pending}</div><div style="font-size:24px;color:#a9c7da">{note}</div></div></div>'
    if key == "s6":
        names = ["Susan Thompson Buffett Foundation", "Sherwood Foundation", "Howard G. Buffett Foundation", "NoVo Foundation"]
        flow = "11月已捐B股收股方" if z else "Recipients of November's donated B shares"
        pending = "死亡后剩余表决权执行：待披露" if z else "Remaining votes after death: executor undisclosed"
        gift_month = "11月" if z else "November"
        return f'<div class="stage"><img class="goal-doc" src="{(REF / "m07_2034_goal.png").as_uri()}"><div class="flow-chart"><div class="gift-source">{gift_month} · 9,225,000 B</div><div class="flow-arrow">↓</div><div class="flow-label">{flow}</div><div class="foundations">' + ''.join(f'<div class="foundation">{n}</div>' for n in names) + f'</div><div class="executor">{pending}</div></div></div>'
    if key == "s7":
        conclusion = "这笔 = 赠与 ≠ 当天市场卖出" if z else "This gift ≠ a market sale that day"
        later = "以后可能出售<br>持售仍未披露" if z else "Could sell later<br>Future holding undisclosed"
        buyback = "公司回购<br>也会改变控制权" if z else "Buybacks can also<br>change control"
        return f'<div class="stage"><img class="gift-doc" src="{(REF / "m06_gift.png").as_uri()}"><div class="gift-conclusion">{conclusion}</div><div class="branches"><div class="branch">{later}</div><div class="branch">{buyback}</div></div></div>'
    roles = [("职位", "已经交接", ""), ("股权", "执行仍待文件", "pending"), ("抛售", "赠与不等于卖出", "")] if z else [("Leadership", "Already changed hands", ""), ("Ownership", "Executor undisclosed", "pending"), ("Selling", "A gift is not a sale", "")]
    track = "追：法律文件 · SEC披露 · 基金会公告与年会消息" if z else "Follow: legal documents · SEC filings · foundation updates and the annual meeting"
    groups = ''.join(f'<div class="endgroup {cls}"><b>{a}</b><span>{b}</span></div>' for a,b,cls in roles)
    return f'<div class="stage"><div class="endgrid"><img src="{(REF / "m02_obituary.png").as_uri()}"><div><div class="endgroups">{groups}</div><div class="endtrack">{track}</div></div></div></div>'


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    for lang in ("zh", "en"):
        outdir = ROOT / "previews/design" / lang
        outdir.mkdir(parents=True, exist_ok=True)
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        for key in TEXT[lang]:
            if key == "header":
                continue
            title, line1, line2 = TEXT[lang][key]
            header = TEXT[lang]["header"]
            voice = "AI 配音 · 9:16 · 设计静帧" if lang == "zh" else "AI voice · 9:16 · Design still"
            content = f'<!doctype html><html class="{lang}"><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="top"><b>{header}</b><span>{key.upper()}</span></div>{stage(key, lang)}<div class="caption"><h1>{html.escape(title)}</h1><p>{html.escape(line1)}</p><p class="small">{html.escape(line2)}</p></div><div class="source">{source(key, lang)}<br>{voice}</div></body></html>'
            html_path = ROOT / "scenes" / f"{key}.{lang}.html"
            html_path.parent.mkdir(parents=True, exist_ok=True)
            html_path.write_text(content, encoding="utf-8")
            page.goto(html_path.as_uri(), wait_until="load")
            page.screenshot(path=str(outdir / f"{key}.png"), full_page=True)
        page.close()
    browser.close()

for lang in ("zh", "en"):
    sheet = Image.new("RGB", (1080, 960), "#e7edf2")
    for i in range(8):
        im = Image.open(ROOT / f"previews/design/{lang}/s{i+1}.png").convert("RGB")
        im.thumbnail((270, 480))
        sheet.paste(im, ((i % 4) * 270, (i // 4) * 480))
    sheet.save(ROOT / f"previews/design/{lang}_contact_sheet.jpg", quality=92)

files = []
for p in sorted((TOPIC / "assets/source").rglob("*")):
    if p.is_file():
        files.append({"path": p.as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "role": "module2 formal source"})
for p in sorted((ROOT / "previews/design").rglob("*.png")):
    files.append({"path": p.as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "role": "bilingual design still"})
for p in sorted((ROOT / "previews/references").rglob("*.png")):
    files.append({"path": p.as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "role": "verbatim source excerpt"})
refs = {"schema_version": 1, "files": files, "note": "Static design previews only; no video rendered. Actual motion and timing remain subject to final video review."}
(ROOT / "production/design_references.json").write_text(json.dumps(refs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Rendered 16 design stills and {len(files)} reference records")
