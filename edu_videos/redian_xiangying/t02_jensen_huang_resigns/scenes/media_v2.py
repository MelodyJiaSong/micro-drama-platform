from __future__ import annotations

"""本期视觉v2：prepare生成双语画面计划与静态网页样张；render逐镜续渲并保留v1音轨。
成片入口为本脚本，scenes/web仅供逐句静态审阅，不能用edu_web重渲替代v2动态成片。
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import html
import json
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

TOPIC = Path(__file__).resolve().parents[1]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import edu_video as ev

W, H, HERO, FPS = 1920, 1080, 880, 30
WORK = TOPIC / 'renders/media_v2'
ARCHIVE = ROOT / '.audit/adhoc_agents/2026-11-15/jensen-media-v2/before'
FONT = ROOT / '.cache/fonts/misans/MiSans-Regular.ttf'
BOLD = ROOT / '.cache/fonts/misans/MiSans-Bold.ttf'
PLAN = '''
l01|M01,M14|33年的掌舵者，突然离场|After 33 years, a sudden exit|NVIDIA · 2026-11-12
l02|M04|CEO与董事职务，立即辞去|CEO and board member: out immediately|SEC 8-K · 2026-11-12
l03|M01,M14|33年。辞职原因：未公布|33 years. Reason for leaving: not given|SEC 8-K / NVIDIA
l04|M21|开盘约 −13%　收盘 −4.34%|Open: about −13%   Close: −4.34%|Yahoo Finance · 2026-11-12
l05|M19|他在信中承认：对妻子不忠|His letter: “I was unfaithful to my wife.”|NVIDIA · 2026-11-08
l06|M19|对象是谁，信里没有说|The letter did not say with whom|NVIDIA · 2026-11-08
l07|M14,M03|董事会、国会、外交部都出面|The board. Congress. China's Foreign Ministry.|NVIDIA / US Congress / 中国外交部
l08|M20|私事，进入国家安全视野|A private matter becomes national security|我们的判断 / Our take
l09|M01,M14|为什么辞职，公司没有说|Nvidia has not said why he left|SEC 8-K / NVIDIA
l10|M14|先分清：已证实，还是报道|First: confirmed, or just reported?|NVIDIA / SEC
l11|M19|已证实：本人承认不忠|Confirmed: his admission of infidelity|NVIDIA · 2026-11-08
l12|M14|已证实：董事会启动调查|Confirmed: the board opened an inquiry|NVIDIA board · 2026-11-08
l13|M18|董事会：暂无理由认为安全、机密受损|Board: no reason to believe security or secrets compromised|NVIDIA board · 2026-11-08
l14|M04|已证实：辞职。原因未公布|Confirmed: he resigned. No reason given.|SEC 8-K · 2026-11-12
l15|M19|两条匿名消息，尚未证实|Two reports from unnamed sources. Unconfirmed.|NYT · 匿名消息 / unnamed sources
l16|M01,M19|关于情报活动的说法，未证实|The intelligence allegation is unconfirmed|NYT · 匿名消息 / unnamed sources
l17|M17|一家新加坡公司，也是英伟达客户|A Singapore company. Also a Nvidia customer.|NYT / Singapore MHA
l18|M14|另一段感情：报道未获证实|Another alleged relationship. Not confirmed.|NYT · 匿名消息 / unnamed sources
l19|M20|中国外交部否认“间谍”说法|China rejects the spying allegation|中国外交部 / China's Foreign Ministry
l20|M17|新加坡：没因间谍嫌疑查过她|Singapore: she was not investigated for espionage|Singapore MHA · 2026-11-12
l21|M22|另查：采购服务器涉嫌虚报|A separate inquiry into server purchase declarations|Singapore MHA · 2026-11-12
l22|M17|对她证据不足，尚无人被起诉|Insufficient evidence against her. No charges.|Singapore MHA · 2026-11-12
l23|M19|两段说法是否指同一人？不知道|Do the accounts concern the same person? Unknown.|NVIDIA letter / NYT
l24|M01,M03|一个CEO，为什么惊动这么多机构？|Why did one CEO draw so many institutions in?|问题 / The question
l25|M05|关键在于：他卖的是AI芯片|The product matters: AI chips|NVIDIA FY2026 10-K
l26|M18|英伟达：实际上被排除在中国市场外|Nvidia: effectively excluded from China's market|NVIDIA FY2026 10-K · 数据中心 / data centers
l27|M06|美方担心：芯片绕道东南亚|The US concern: chips rerouted through Southeast Asia|出口管制背景 / Export-control context
l28|M16|对个人证据不足，公司仍在被查|Insufficient evidence against her; company inquiry continues|Singapore MHA · 2026-11-12
l29|M22|美方核查过，公司否认违规|US checks took place. The company denies wrongdoing.|Singapore MHA / 公司回应 / company response
l30|M18,M16|芯片 → 客户 → CEO身边的人|Chips → customer → someone close to the CEO|我们的判断 / Our take
l31|M20|私事，被放进国家安全的放大镜|A private matter under the national-security lens|我们的判断 / Our take
l32|M03|各方出手，都抓住同一个点|Different institutions, the same central concern|NVIDIA / US Congress / 中国外交部
l33|M14|董事会调查的起点：那条报道|The board's inquiry began with that report|NVIDIA board · 2026-11-08
l34|M07|国会要求闭门简报|Congress requests a closed briefing|US House committees · 2026-11
l35|M03|委员会主席：国家安全优先|Committee chair: national security must come first|John Moolenaar · 2026-11-12
l36|M03,M18|同时推动芯片出口立法|And a push for chip-export legislation|US House Select Committee on China
l37|M20|中方：别用“间谍叙事”为封锁找借口|China: don't use a spy narrative to justify restrictions|中国外交部 / China's Foreign Ministry
l38|M18|两边都指向：芯片|Both sides point to the chips|我们的判断 / Our take
l39|M03,M02|国会想收紧，白宫在放行|Congress tightens. The White House allows sales.|国会记录 / Congressional records
l40|M01,M02|黄仁勋站在白宫这一边|Huang stood on the White House's side|我们的判断 / Our take
l41|M03|77 : 20　参院通过限制条款|77 : 20   Senate vote for restrictions|US Senate · 2025-10
l42|M03|两党参议员联名，要求复审出口许可|Senators from both parties seek a license review|US Senate · 2026-03
l43|M02,M18|特朗普的条件：“给国家付钱”|Trump's condition: “pay the country”|Trump remarks · 2025-08
l44|M02,M01|特朗普仍在公开力挺他|Trump continued to defend him publicly|Trump remarks · 2026-11
l45|M09,M03|民主党追问：有人被要求别查吗？|Democrats ask: was anyone told not to investigate?|Chuck Schumer · 2026-11
l46|M07|共和党追商务部，也推管制法案|Republicans question Commerce and push restrictions|US congressional statements · 2026-11
l47|M13,M03|沃伦也支持共和党人的收紧法案|Warren also backs a Republican restrictions bill|Elizabeth Warren · 2026-11
l48|M09,M02|分歧：是否点特朗普的名|The divide: whether to name Trump|我们的判断 / Our take
l49|M01,M03|“两党斗争的牺牲品”？|“A casualty of party politics”?|中文舆论说法 / A circulating interpretation
l50|M03|胡锡进最初指向民主党与建制派|Hu Xijin first blamed Democrats and the establishment|香港01转述 / Reported by HK01 · 评论 / commentary
l51|M03|过一天，改说“两党恶斗”|A day later: a feud between both parties|香港01转述 / Reported by HK01 · 评论 / commentary
l52|M03|先说一党，再说两党|First one party. Then both.|香港01转述 / Reported by HK01 · 评论 / commentary
l53|M08,M03|公开叫他辞职的：共和党克雷默|The public call to quit: Republican Kevin Cramer|Politico / Reuters · 辞职前 / before resignation
l54|M02,M01|另一位共和党人，却一直力挺|Another Republican continued to defend him|Trump public remarks
l55|M10,M03|民主党领袖的赞同，发生在辞职后|The Democratic leader's approval came after he quit|Hakeem Jeffries · 2026-11-12
l56|M01,M03|没有记录证明，是某党逼他走|No record establishes a party forced him out|我们的判断 / Our take · 截至11-14 / as of Nov 14
l57|M14,M19|公司内部，也有足够重的问题|Serious issues existed inside the company too|我们的判断 / Our take · 辞职原因未公布 / reason not given
l58|M01,M20|卷入争斗 ≠ 因此下台|Caught in a conflict ≠ forced out by it|我们的判断 / Our take
l59|M14|反方：这只是公司内部的事|The counterargument: this was an internal matter|反方观点 / Counterargument
l60|M01,M14|下属感情见报，当天接受辞职|The report and acceptance of his resignation: same day|NYT / SEC 8-K · 2026-11-11
l61|M15|英特尔，2018年：公司内部的先例|Intel, 2018: an internal-governance precedent|Intel announcement · 2018-06-21
l62|M14,M15|直接原因，可能就在公司内部|The immediate reason may have been internal|我们的判断 / Our take · 非已知辞职原因 / not a confirmed cause
l63|M07|但为什么会闹到国会和外交部？|But why did it reach Congress and foreign affairs?|我们的问题 / Our question
l64|M18,M15|差别，也在公司卖什么|The difference also lies in what the company sells|我们的判断 / Our take
l65|M20|指控未证实，各方已按安全问题处理|Unproven allegation. A real national-security response.|我们的判断 / Our take
l66|M05|产品越关键，私事越容易成为公事|The more critical the product, the less private the leader|我们的判断 / Our take
l67|M18|说了算的：公司卖的东西|What the company sells shapes the boundary|我们的判断 / Our take
l68|M14|11月17日：关注下一份财报|November 17: the next earnings report|NVIDIA announcement · 2026-11-12
l69|M07|到国会的日期待定，调查未有结论|Congress date pending. Inquiries unresolved.|截至2026-11-14 / As of Nov 14, 2026
l70|M04|截至11月14日。后续，我们接着看|As of November 14. We'll keep watching.|非投资建议 / Not investment advice
'''


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))


def save(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def execute(args: list[str]) -> None:
    r = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        raise RuntimeError(r.stderr[-3000:])


def plan() -> dict:
    return {r[0]: {'media': r[1].split(','), 'zh': r[2], 'en': r[3], 'source': r[4]}
            for r in (line.split('|') for line in PLAN.strip().splitlines())}


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(BOLD if bold else FONT), size)


def fit_text(text: str, size: int, width: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    while size >= 24:
        f = font(size, bold)
        if f.getlength(text) <= width:
            return f
        size -= 1
    raise ValueError(f'文字过长，不得缩成小字：{text}')


def media_image(entry: dict) -> Image.Image:
    src = TOPIC / entry['local']
    if entry['kind'] == 'video':
        out = WORK / f"{entry['id']}_poster.jpg"
        if not out.exists():
            execute(['ffmpeg', '-v', 'error', '-y', '-ss', '1', '-i', str(src), '-frames:v', '1', str(out)])
        src = out
    return Image.open(src).convert('RGB')


def panels(entries: list[dict]) -> list[tuple[int, int, int, int]]:
    if len(entries) == 1:
        return [(0, 0, W, HERO)]
    portrait = [media_image(e).height > media_image(e).width for e in entries]
    cut = 640 if portrait == [True, False] else 1280 if portrait == [False, True] else W // 2
    return [(0, 0, cut, HERO), (cut, 0, W - cut, HERO)]


def layers(key: str, row: dict, lang: str, ledger: dict) -> tuple[Path, Path, list[dict]]:
    out = WORK / lang
    out.mkdir(parents=True, exist_ok=True)
    entries = [ledger[x] for x in row['media']]
    geometry = panels(entries)
    hero = Image.new('RGB', (W, HERO))
    for entry, (x, y, width, height) in zip(entries, geometry):
        im = media_image(entry)
        hero.paste(ImageOps.fit(im, (width, height), method=Image.Resampling.LANCZOS,
                               centering=(.5, .18 if im.height > im.width else .5)), (x, y))
    hero_path = out / f'{key}_hero.jpg'
    hero.save(hero_path, quality=95)
    overlay = Image.new('RGBA', (W, H))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle((0, HERO, W, H), fill=(17, 20, 24, 255))
    draw.rectangle((64, HERO + 16, 69, HERO + 59), fill=(235, 167, 64, 255))
    heading = row[lang]
    title_font = fit_text(heading, 36, 1770, True)
    draw.text((90, HERO + 16), heading, font=title_font, fill='white')
    types = set('AI模拟' if e['kind'] == 'video' else 'AI示意' if '/ai/' in e['local'] else '资料图片' for e in entries)
    label = ' / '.join(sorted(types)) if lang == 'zh' else ' / '.join({'AI模拟':'AI simulation', 'AI示意':'AI illustration', '资料图片':'Archive photo'}[t] for t in sorted(types))
    label += ' · ' + ('热点相迎' if lang == 'zh' else 'Behind the headline')
    label_font = font(24, True)
    draw.rounded_rectangle((58, 36, 86 + label_font.getlength(label), 88), radius=8, fill=(13, 17, 21, 210))
    draw.text((72, 46), label, font=label_font, fill='white')
    photo_credits = []
    for e in entries:
        if e['kind'] != 'image' or '/ai/' in e['local']:
            continue
        author = {'M01':'Anderseidesvik','M02':'Daniel Torok / White House','M03':'Architect of the Capitol / O.J.',
                  'M08':'US Senate','M09':'Jeff McEvoy / US Senate','M10':'Office of Hakeem Jeffries','M13':'US Senate',
                  'M14':'Coolcaesar','M15':'Coolcaesar','M16':'Dietmar Rabich','M17':'Benh LIEU SONG'}.get(e['id'], e['owner'])
        credit = author + ' · ' + ('CC BY-SA 4.0' if 'CC BY-SA' in e.get('license','') else 'Public domain')
        if credit not in photo_credits:
            photo_credits.append(credit)
    for i, credit in enumerate(photo_credits):
        credit_font=fit_text(credit,24,1000)
        width=credit_font.getlength(credit)
        y=42+i*37
        draw.rounded_rectangle((W-76-width,y-5,W-58,y+30),radius=5,fill=(13,17,21,190))
        draw.text((W-68-width,y),credit,font=credit_font,fill='white')
    source = row['source']
    source_font = fit_text(source, 24, 1780)
    draw.rectangle((0, HERO - 60, W, HERO), fill=(8, 12, 16, 175))
    draw.text((64, HERO - 47), source, font=source_font, fill=(235, 237, 240))
    overlay_path = out / f'{key}_overlay.png'
    overlay.save(overlay_path)
    preview = Image.new('RGB', (W, H), '#111418')
    preview.paste(hero, (0, 0)); preview.paste(overlay, (0, 0), overlay)
    preview.save(out / f'{key}_preview.jpg', quality=92)
    return hero_path, overlay_path, [{'media': e['id'], 'rect': list(g)} for e, g in zip(entries, geometry)]


def units(lang: str) -> list[dict]:
    tl = read_json(TOPIC / ('timeline.json' if lang == 'zh' else 'timeline.en.json'))
    rows = plan()
    pkg = read_json(TOPIC / 'package.json')
    result = []
    for sid, seg in tl['segments'].items():
        lines = list(seg['lines'])
        if not lines:
            cid = seg.get('card', '').partition(':')[2]
            entry = {'media': ['M01', 'M18'] if not cid else ['M14' if cid=='c1' else 'M18' if cid in ['c2','c6'] else 'M03' if cid in ['c3','c4'] else 'M15'],
                     'zh': pkg['chapters'][cid]['zh'] if cid else pkg['title']['zh'],
                     'en': pkg['chapters'][cid]['en'] if cid else pkg['title']['en'],
                     'source': '热点相迎 / Behind the headline · 2026-11-14'}
            result.append({'key':sid,'scene':sid,'start_frame':round(seg['offset']*FPS), 'frames':round(seg['duration']*FPS), **entry})
        else:
            for i, lid in enumerate(lines):
                start = 0 if i == 0 else round(seg['lines'][lid][0]*FPS)
                end = round(seg['lines'][lines[i+1]][0]*FPS) if i+1<len(lines) else round(seg['duration']*FPS)
                result.append({'key':lid,'scene':sid,'start_frame':round(seg['offset']*FPS)+start,'local_start':start/FPS,'frames':end-start,**rows[lid]})
    assert sum(x['frames'] for x in result)==round(tl['total']*FPS)
    return result


def prepare() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    ledger = {x['id']:x for x in read_json(TOPIC/'media_ledger.json')['items']}
    manifests = {}
    for lang in ('zh','en'):
        shots = units(lang)
        for row in shots:
            _, _, geometry = layers(row['key'], row, lang, ledger)
            row['panels'] = geometry
            row['media_area_ratio'] = sum(r['rect'][2]*r['rect'][3] for r in geometry)/(W*H)
            assert row['media_area_ratio'] >= .8
        manifests[lang] = shots
    save(TOPIC/'scenes/visual_plan_v2.json', {'version':2,'followup':'064','width':W,'height':H,'hero_height':HERO,
         'rule':'图片/视频占80%以上；现用81.48%，短标题与字幕底带；不更改讲稿、配音或事实口径','shots':manifests})
    image_assets = TOPIC/'assets/media_v2'; image_assets.mkdir(exist_ok=True)
    for lang, shots in manifests.items():
        for row in shots:
            for kind in ('hero.jpg','overlay.png'):
                shutil.copy2(WORK/lang/f"{row['key']}_{kind}", image_assets/f"{lang}_{row['key']}_{kind}")
    for sid in [f's{i}' for i in range(7)]:
        blocks, anim = [], []
        rows = [x for x in manifests['zh'] if x['scene']==sid]
        for row in rows:
            key=row['key']; start=f'EDU.t("{key}", 0)' if row['local_start'] else '0'
            blocks.append(f'<div class="media-shot" id="v2-{key}"><img class="hero" data-v2="{key}_hero.jpg"><img class="v2-overlay" data-v2="{key}_overlay.png"></div>')
            anim.append(f'EDU.tl.set("#v2-{key}", {{opacity:1}}, {start});')
            if row != rows[-1]:
                next_key=rows[rows.index(row)+1]['key'];anim.append(f'EDU.tl.set("#v2-{key}", {{opacity:0}}, EDU.t("{next_key}", 0));')
        style=f'.media-shot{{position:absolute;inset:0;opacity:0;background:#111418}}.hero{{position:absolute;left:0;top:0;width:{W}px;height:{HERO}px;object-fit:cover}}.v2-overlay{{position:absolute;inset:0;width:{W}px;height:{H}px}}'
        script='document.querySelectorAll("[data-v2]").forEach(e=>e.src="img/media_v2/"+EDU.lang+"_"+e.dataset.v2);\n'+'\n'.join(anim)
        (TOPIC/'scenes/web'/f'{sid}.html').write_text('<style>'+style+'</style>\n'+'\n'.join(blocks)+'\n<script>'+script+'</script>\n',encoding='utf-8')
    doc=read_json(TOPIC/'media_ledger.json')
    for entry in doc['items']:
        entry['used']=[{'version':2,'lang':lang,'scene':r['scene'],'line':r['key'],'start':r['start_frame']/FPS,'end':(r['start_frame']+r['frames'])/FPS} for lang, shots in manifests.items() for r in shots if entry['id'] in r['media']]
    save(TOPIC/'media_ledger.json',doc)
    print('Prepared 77 shots per language; image/video area 81.48%',flush=True)


def render_unit(row: dict, lang: str, ledger: dict) -> Path:
    out=WORK/lang/f"{row['key']}.mp4"
    hero=WORK/lang/f"{row['key']}_hero.jpg"; overlay=WORK/lang/f"{row['key']}_overlay.png"
    entry=ledger[row['media'][0]]
    fingerprint=hashlib.sha256(hero.read_bytes()+overlay.read_bytes()+json.dumps(row,sort_keys=True).encode()+b'v2-render-1').hexdigest()
    stamp=out.with_suffix('.sha256')
    if out.exists() and stamp.exists() and stamp.read_text()==fingerprint:
        return out
    frames=row['frames']
    args=['ffmpeg','-y','-v','error','-threads','2','-filter_complex_threads','2']
    if len(row['media'])==1 and entry['kind']=='video':
        args+=['-stream_loop','-1','-i',str(TOPIC/entry['local'])]
        motion=f'scale={W}:{HERO}:force_original_aspect_ratio=increase,crop={W}:{HERO},fps={FPS}'
    else:
        args+=['-loop','1','-framerate',str(FPS),'-i',str(hero)]
        motion=f"scale=2400:-1,zoompan=z='1+0.035*on/{max(frames-1,1)}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{HERO}:fps={FPS}"
    args+=['-loop','1','-framerate',str(FPS),'-i',str(overlay),'-filter_complex',f'[0:v]{motion},pad={W}:{H}:0:0:color=0x111418[bg];[bg][1:v]overlay=0:0:shortest=1,format=yuv420p[v]',
           '-map','[v]','-an','-frames:v',str(frames),'-c:v','libx264','-preset','veryfast','-crf','18','-threads','2','-movflags','+faststart',str(out.with_suffix('.tmp.mp4'))]
    execute(args);out.with_suffix('.tmp.mp4').replace(out);stamp.write_text(fingerprint)
    print(lang,row['key'],frames,flush=True)
    return out


def render(lang: str) -> None:
    ledger={x['id']:x for x in read_json(TOPIC/'media_ledger.json')['items']}
    shots=read_json(TOPIC/'scenes/visual_plan_v2.json')['shots'][lang]
    with ThreadPoolExecutor(max_workers=2) as pool:
        clips=list(pool.map(lambda row:render_unit(row,lang,ledger),shots))
    concat=WORK/lang/'concat.txt'
    concat.write_text(''.join(f"file '{p.as_posix()}'\n" for p in clips),encoding='utf-8')
    clean=WORK/lang/'visual.mp4'
    execute(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(concat),'-c','copy',str(clean)])
    suffix='' if lang=='zh' else '.en'; stem=TOPIC.name+suffix
    old=ARCHIVE/'final'/f'{stem}.mp4'
    srt=TOPIC/'final'/f'{stem}.srt'
    escaped=srt.as_posix().replace(':',r'\:'); fonts=(ROOT/'.cache/fonts/misans').as_posix().replace(':',r'\:')
    style='FontName=MiSans,FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H00181411,BorderStyle=1,Outline=0.5,Shadow=0,MarginV=22'
    out=TOPIC/'final'/f'{stem}.v2.tmp.mp4'
    execute(['ffmpeg','-y','-v','error','-threads','2','-i',str(clean),'-i',str(old),'-vf',f"subtitles='{escaped}':fontsdir='{fonts}':force_style='{style}'",'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','veryfast','-crf','18','-threads','4','-c:a','copy','-movflags','+faststart',str(out)])
    execute(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'])
    out.replace(TOPIC/'final'/f'{stem}.mp4')
    ev.cmd_preview(ev.Topic(TOPIC,lang))
    print(lang,'v2 final complete',flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','render']);ap.add_argument('--lang',choices=['zh','en'],default='zh');args=ap.parse_args()
    prepare() if args.command=='prepare' else render(args.lang)
