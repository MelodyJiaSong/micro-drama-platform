"""Static layout boards only. No generated footage or audio."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
import re

topic = Path(__file__).resolve().parents[1]
out = topic/'renders'/'fx-boards'
out.mkdir(parents=True,exist_ok=True)
defs="""<defs>
<pattern id="grid" width="42" height="42" patternUnits="userSpaceOnUse"><path d="M0 0h42v42" fill="none" stroke="#65a3c4" stroke-opacity=".13" stroke-width="1.7"/></pattern>
<linearGradient id="glass" x2=".85" y2="1"><stop stop-color="#437491"/><stop offset=".18" stop-color="#1a3850"/><stop offset=".69" stop-color="#102236"/><stop offset="1" stop-color="#26516a"/></linearGradient>
<linearGradient id="lit" x2="1" y2=".9"><stop stop-color="#f6ffff"/><stop offset=".4" stop-color="#77f0ff"/><stop offset="1" stop-color="#16b9df"/></linearGradient>
<linearGradient id="gold" x2=".3" y2="1"><stop stop-color="#fff3ba"/><stop offset=".7" stop-color="#ffb852"/><stop offset="1" stop-color="#ed7036"/></linearGradient>
<filter id="glow" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>"""
def box(x,y,w,h,c="glass",r=18,depth=12):
    stroke={"glass":"#7ba8c7","lit":"#bdfff9","gold":"#fff1ac"}[c]
    return f'<rect x="{x}" y="{y+depth}" width="{w}" height="{h}" rx="{r}" fill="#07101a" stroke="#3c6a87" stroke-width="3"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#{c})" stroke="{stroke}" stroke-width="3"/>'
def calendar(x,y,row):
    s=box(x,y,390,268)
    for i in range(5):
        for j in range(3):
            a,b=x+18+i*72,y+55+j*65
            if i==3 and j==row:s+=box(a,b,65,53,'lit',8,4)
            else:s+=f'<rect x="{a}" y="{b}" width="65" height="53" rx="7" fill="#081a2a" stroke="#426787" stroke-width="2"/>'
    return s+''.join(box(x+k,y-12,15,44,'glass',7,3) for k in range(44,373,71))
def phone(x,y):
    return box(x,y,164,285,'glass',30)+f'<rect x="{x+10}" y="{y+10}" width="144" height="265" rx="24" fill="#101b27"/><rect x="{x+54}" y="{y+15}" width="56" height="14" rx="7" fill="#010709"/><g filter="url(#glow)">'+box(x+38,y+109,88,62,'gold',10,3)+f'<path d="M{x+39} {y+115}l43 32 43 -32" fill="none" stroke="#9d5921" stroke-width="5"/></g>'
def path(d):
    return f'<path d="{d}" fill="none" stroke="#ffbc67" stroke-width="7" stroke-linecap="round" filter="url(#glow)"/>'
def board(n):
    if n==2:
        return calendar(206,105,2)+path("M596 243H947 M780 243V55H1300V104")+phone(947,106)+phone(1220,106)
    if n==5:
        return calendar(155,108,1)+'<path d="M585 242H806M761 203L806 242 761 281" fill="none" stroke="#82edff" stroke-width="11"/>'+calendar(860,108,1)+box(1284,108,148,268)+''.join(f'<path d="M1305 {i}h106" stroke="#8daec4" stroke-width="3"/>' for i in range(148,360,34))
    return (box(166,116,675,256)+''.join(box(x,155,160,169,'glass',15,8) for x in (222,421,620))+
            ''.join(box(x,55,131,232,'lit',14,6) for x in (236,435))+
            '<rect x="634" y="61" width="131" height="226" rx="14" fill="#0e1a29" stroke="#ffcd72" stroke-width="4" stroke-dasharray="12 10"/>'+
            path('M700 307V338H1050V200H1195 M1050 305H1195')+
            box(1180,111,244,278)+box(1216,166,161,54,'gold',10,3)+box(1216,271,161,54,'gold',10,3))
def page(n,title,l,r):
    eyebrow = {2:'',5:'01 / 05',15:'03 / 05'}[n]
    return f"""<!doctype html><meta charset="utf-8"><style>
    body{{margin:0;background:radial-gradient(ellipse at 50% 40%,#142e46,#080c14 70%);color:white;font:600 76px 'Microsoft YaHei',sans-serif;text-align:center}}
    h1{{font-size:76px;margin:84px 0 0}}svg{{width:1630px;height:488px;display:block;margin:0 auto}}
    .labels{{display:flex;width:1480px;margin:-40px auto 0;font-size:46px;justify-content:space-around;color:#98ebff}}span{{width:50%}}
    </style><div style="position:absolute;right:120px;top:52px;color:#b1bfd4;font-size:26px">{eyebrow}</div><h1>{title}</h1><svg viewBox="0 0 1600 480">{defs}<rect width="1600" height="480" fill="url(#grid)"/><g transform="translate(102,10) skewX(-11) scale(1,.92)">{board(n)}</g></svg>
    <div class="labels"><span>{l}</span><span style="color:{'#ffbf72' if n!=5 else '#b4b7ff'}">{r}</span></div>"""
with sync_playwright() as w:
    browser=w.chromium.launch(channel="chrome")
    pg=browser.new_page(viewport={'width':1920,'height':1080})
    for lang in ['zh','en']:
        src=(topic/f'_internal/reviews/engineering_r3/materials/screen_{lang}.md').read_text('utf8')
        for n in [2,5,15]:
            section=src.split(f'### l{n:02}（')[1].split('###')[0]
            words=re.findall(r'^- \[(?:h1|body) \d+px\] (.+?)（\d+',section,re.M)
            assert len(words)==3,words
            pg.set_content(page(n,*words))
            pg.screenshot(path=str(out/f'{lang}_{n}.png'))
    browser.close()
