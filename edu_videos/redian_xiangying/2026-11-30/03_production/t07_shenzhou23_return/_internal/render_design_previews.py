from pathlib import Path
from playwright.sync_api import sync_playwright
import html

ROOT = Path(__file__).resolve().parents[1]
TOPIC = ROOT.parent.parent / "02_topic/t07_shenzhou23_return"
M01 = TOPIC / "assets/source/01_crew_rotation/return_zeeshan_cctv.jpg"
M12 = TOPIC / "assets/source/02_joint_experiments/shenzhou24_emergency_training.jpg"
M13 = TOPIC / "assets/source/02_joint_experiments/zeeshan_station_training.jpg"
M02 = TOPIC / "assets/source/01_crew_rotation/six_astronauts_cmsa.jpg"
M4 = ROOT / "previews/references/s4_seedance_keyframe.png"
M5 = ROOT / "previews/references/s5_seedance_keyframe.png"

TEXT = {
    "zh": {
        "s1": ("人回来了，实验继续", ["神舟二十三号返回舱落地", "三名航天员安全出舱"]),
        "s2": ("这次返回", ["05:21着陆 / 06:13出舱", "在轨5天 · 首次中外联合飞行"]),
        "s3": ("五天和七个月", ["5天在轨 / 约7个月准备", "安装样品与装置 · 四项中巴合作实验"]),
        "s4": ("石墨烯和铝", ["石墨烯 × 等面积密度铝参考", "一年舱外暴露 · 回收后比较"]),
        "s5": ("划痕能不能修复", ["预置划痕 × 无划痕参考", "近一年暴露 · 检验修复效率"]),
        "s6": ("实验任务顺利完成", ["各项既定任务圆满完成", "实验任务成功，值得庆祝"]),
        "s7": ("祝贺神舟二十三号", ["祝贺中巴合作 · 欢迎回家"]),
    },
    "en": {
        "s1": ("Back, and the experiments continue", ["Shenzhou 23 has landed", "All three astronauts are safely out"]),
        "s2": ("The return", ["05:21 landing / 06:13 egress", "Five days in orbit · First joint mission"]),
        "s3": ("Five days, seven months", ["5 days in orbit / ~7 months preparing", "Samples and equipment · Four joint experiments"]),
        "s4": ("Graphene and aluminium", ["Graphene × aluminium reference", "One year outside · Compare after recovery"]),
        "s5": ("Can the scratch heal?", ["Pre-scratched × unscratched reference", "Nearly a year · Measure healing"]),
        "s6": ("A successful experiment mission", ["All assigned tasks completed", "A result worth celebrating"]),
        "s7": ("Congratulations, Shenzhou 23", ["Congratulations to both teams · Welcome home"]),
    },
}

CSS = """
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1920px;background:#07111f;color:#f3f7fb;font-family:'Noto Sans SC','Noto Sans CJK SC',Arial,sans-serif}body{position:relative;overflow:hidden}.top{position:absolute;left:64px;right:64px;top:54px;display:flex;justify-content:space-between;align-items:center;color:#9cc4d9;font-size:26px;letter-spacing:1px}.top b{color:#63d4ff;font-weight:600}.media{position:absolute;left:64px;right:64px;top:140px;height:1080px;border-radius:28px;overflow:hidden;background:#0d2235;border:1px solid #244158}.media img{width:100%;height:100%;object-fit:cover}.media.contain img{object-fit:contain;background:#07111f}.media.two img{width:50%;height:100%;border-radius:24px;border:1px solid #244158}.shade{position:absolute;inset:0;background:linear-gradient(180deg,transparent 60%,rgba(7,17,31,.82))}.caption{position:absolute;left:64px;right:64px;top:1270px}.caption h1{font-size:66px;line-height:1.18;margin:0 0 30px;font-weight:750;letter-spacing:-1px}.caption h1 em{color:#63d4ff;font-style:normal}.caption p{font-size:41px;line-height:1.5;margin:0;color:#d7e5ef}.source{position:absolute;left:64px;right:64px;bottom:110px;font-size:28px;color:#a9c7da;line-height:1.45}.tag{display:inline-block;padding:9px 17px;border:1px solid #68869b;border-radius:999px;color:#c1d8e7;margin-right:10px;background:#0b1c2bcc}.compare{display:grid;grid-template-columns:1fr 1fr;gap:20px;height:690px;padding:28px}.card{border-radius:24px;padding:30px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;background:linear-gradient(145deg,#173e59,#0e283d);border:1px solid #42647e}.card.al{background:linear-gradient(145deg,#575e68,#2f3943)}.card h2{font-size:44px;line-height:1.25;margin:0 0 22px}.card p{font-size:29px;line-height:1.45;color:#c4d6e3;margin:0}.material-icon{font-size:104px;line-height:1;color:#63d4ff;margin-bottom:30px}.al .material-icon{color:#d0d7de}.timeline{position:absolute;left:64px;right:64px;top:900px;padding:34px 0;color:#c2d7e5;font-size:31px;line-height:1.55}.timeline b{color:#ffc66d}.scratchboard{position:absolute;left:64px;right:64px;top:140px;height:880px;display:flex;flex-direction:column;gap:24px}.scratchboard~.timeline{top:1040px}.strip{flex:1;border-radius:26px;padding:36px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;background:linear-gradient(145deg,#173e59,#0e283d);border:1px solid #42647e}.strip.alt{background:linear-gradient(145deg,#575e68,#2f3943)}.strip h2{font-size:48px;margin:0 0 18px}.strip p{font-size:30px;color:#c4d6e3;margin:0}.scratch-mark{font-size:118px;color:#ffc66d;transform:rotate(-18deg);line-height:1}.timeline.final{top:860px;text-align:center;font-size:48px;line-height:1.45;color:#e3f2fb}.timeline.final b{display:block;font-size:38px;margin-top:20px}.statement{position:absolute;left:36px;right:36px;bottom:36px;display:flex;flex-direction:column;gap:24px}.statement .line{padding:30px;border-radius:22px;background:#102a40ee;border-left:8px solid #63d4ff;font-size:43px;line-height:1.3}.statement .line.warn{border-left-color:#ffc66d;color:#ffe2a6}.en .caption h1{font-size:60px}.en .caption p{font-size:36px}.en .card h2{font-size:38px}.en .card p{font-size:26px}.en .strip h2{font-size:42px}.en .strip p{font-size:27px}.caption p{max-width:900px}.space-sim{background:radial-gradient(circle at 72% 22%,#35698a 0,#122c46 20%,#050b18 62%);overflow:hidden}.space-sim:before{content:"";position:absolute;width:1200px;height:620px;border-radius:50%;left:-70px;bottom:-300px;background:linear-gradient(160deg,#4aa5d0,#123c71 48%,#08162c 70%);box-shadow:0 -12px 50px #63d4ff88}.rig{position:absolute;left:120px;right:120px;top:310px;height:390px;border:18px solid #63788b;border-radius:24px;background:#101c28cc;display:flex;align-items:center;justify-content:center;gap:70px;box-shadow:0 30px 80px #0009}.sample{width:280px;height:280px;border-radius:16px;border:10px solid #a9bac7;background:repeating-linear-gradient(45deg,#142d3a 0 8px,#244d5d 8px 16px);box-shadow:inset 0 0 50px #63d4ff66,0 0 45px #63d4ff44}.sample.al{background:repeating-linear-gradient(90deg,#737e89 0 3px,#c2cbd3 3px 5px);box-shadow:inset 0 0 40px #fff5}.sample.scratch:after{content:"";display:block;width:240px;height:12px;background:#ffc66d;transform:translate(5px,125px) rotate(-28deg);box-shadow:0 0 22px #ffc66d}.scan{position:absolute;left:80px;right:80px;top:270px;height:5px;background:#63d4ff;box-shadow:0 0 30px 12px #63d4ff88;transform:rotate(-8deg)}.particles{position:absolute;inset:0;background:repeating-linear-gradient(118deg,transparent 0 90px,#8ee8ff55 92px 94px,transparent 96px 170px);opacity:.65}.success .media{border-color:#d6a94d;box-shadow:0 0 60px #d6a94d33}.success .shade{background:linear-gradient(180deg,#3c250033,transparent 45%,#07111fe6)}.success .statement .line{border-left-color:#ffc66d;color:#fff0c2;background:#30230eee}.success .caption h1{color:#ffe08a}
"""

def img(path):
    return Path(path).as_uri()

def media(key, lang):
    if key == "s1":
        return f'<div class="media"><img src="{img(M01)}"><div class="shade"></div></div>'
    if key == "s2":
        return f'<div class="media contain"><img src="{img(M02)}"><div class="shade"></div></div>'
    if key == "s3":
        return f'<div class="media two"><img src="{img(M13)}"><img src="{img(M12)}"></div>'
    if key == "s4":
        return f'<div class="media"><img src="{img(M4)}"><div class="shade"></div></div>'
    if key == "s5":
        return f'<div class="media"><img src="{img(M5)}"><div class="shade"></div></div>'
    if key == "s6":
        a = "各项既定任务圆满完成" if lang == "zh" else "All assigned tasks completed"
        b = "实验任务成功" if lang == "zh" else "Experiment mission success"
        return f'<div class="media"><img src="{img(M01)}"><div class="shade"></div><div class="statement"><div class="line">{a}</div><div class="line warn">{b}</div></div></div>'
    if key == "s7":
        return f'<div class="media"><img src="{img(M01)}"><div class="shade"></div></div>'
    return ""

def source(key, lang):
    if key == "s2":
        return '<span class="tag">CCTV 在轨合影</span><span class="tag">不是模拟画面</span>' if lang == "zh" else '<span class="tag">CCTV in-orbit footage</span><span class="tag">Not a simulation</span>'
    if key in {"s1", "s6", "s7"}:
        return '<span class="tag">CCTV 返回/出舱现场</span><span class="tag">不是模拟画面</span>' if lang == "zh" else '<span class="tag">CCTV return footage</span><span class="tag">Not a simulation</span>'
    if key == "s3":
        return '<span class="tag">地面训练</span><span class="tag">不是在轨实验</span>' if lang == "zh" else '<span class="tag">Ground training</span><span class="tag">Not in-orbit experiments</span>'
    return '<span class="tag">Seedance科学模拟 · 非样品实拍</span>' if lang == "zh" else '<span class="tag">Seedance simulation · Not sample footage</span>'

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe")
    for lang in ("zh", "en"):
        outdir = ROOT / "previews/design" / lang
        outdir.mkdir(parents=True, exist_ok=True)
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        for key, (title, lines) in TEXT[lang].items():
            wrapped = "<br>".join(lines)
            header = "热点相迎 · 神舟二十三号返回" if lang == "zh" else "Hotspot explainer · Shenzhou 23 returns"
            voice = "AI 配音 · 9:16" if lang == "zh" else "AI voice · 9:16"
            body_class = "success" if key in {"s6", "s7"} else ""
            content = f'<!doctype html><html class="{lang}"><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{body_class}"><div class="top"><b>{header}</b><span>{key.upper()}</span></div>{media(key, lang)}<div class="caption"><h1>{html.escape(title)}</h1><p>{wrapped}</p></div><div class="source">{source(key, lang)}<br>{voice}</div></body></html>'
            html_path = ROOT / "scenes" / f"{key}.{lang}.html"
            html_path.parent.mkdir(parents=True, exist_ok=True)
            html_path.write_text(content, encoding="utf-8")
            page.goto(html_path.as_uri(), wait_until="load")
            page.screenshot(path=str(outdir / f"{key}.png"), full_page=True)
        page.close()
    browser.close()
