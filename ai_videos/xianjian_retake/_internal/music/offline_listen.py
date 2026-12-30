from pathlib import Path
from html import escape
from hashlib import sha256
import json,shutil,sys

source=Path(__file__).resolve().parent/'themes'
destination=Path(sys.argv[1])/'仙剑音乐试听'
destination.mkdir(exist_ok=True)
cards=[]
for i,s in enumerate(json.loads((source/'listening.json').read_text(encoding='utf-8'))):
    role="主题曲" if s['code'].startswith('op') else "片尾曲"
    more="独立器乐 · 乐团采样" if s['code']=='op0' else "Suno · 087 原曲改编" if s['code']=='ed0' else "第一轮 · 文字小样"
    body=""
    for t in s['takes']:
        v=t['version']
        folder=source/('adapted/ed2' if s['code']=='ed0' else s['code'])
        f=source/'overture/music.wav' if s['code']=='op0' else folder/(v+'.mp3')
        label=s['title']+(' '+v if len(s['takes'])>1 else '')
        out=destination/(f"{i+1:02} "+label+f.suffix)
        assert sha256(f.read_bytes()).hexdigest()==t['sha256']
        if not out.exists():shutil.copyfile(f,out)
        assert sha256(out.read_bytes()).hexdigest()==t['sha256']
        cue='主题再现' if i==0 else '人声' if i==1 else '副歌'
        body+=f'<div><b>{v}</b><audio aria-label="{escape(label)}" controls preload="metadata" src="{escape(out.name)}"></audio><button data-time="{t["hook"]}">听{cue}</button></div>'
    cards.append(f'<article><small>{role}　/　{more}</small><h2>{escape(s["title"])}</h2><p>{escape(s["story"])}</p>{body}<details><summary>{"乐段" if i==0 else "歌词原稿"}与取材</summary><p>{escape(s["sources"])}</p><section>{escape(s["lyrics"])}</section></details></article>')
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>仙剑奇侠传 · 离线试听</title>
<style>
*{box-sizing:border-box}body{background:#f6f5ef;color:#183d36;font:16px/1.7 "Microsoft YaHei",sans-serif;margin:4vh auto;padding:0 4%;max-width:1260px}
h1,h2{font:600 32px/1.4 "Songti SC",SimSun,serif;margin:5px 0}h2{font-size:26px}p,small{color:#536b63;font-size:14px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,445px),1fr));gap:20px;align-items:start}
article{background:#fff;padding:22px;border-radius:12px;border-top:3px solid #347767}article:nth-child(even){border-color:#ad8142}div{display:flex;align-items:center;gap:8px;margin:12px 0;flex-wrap:wrap}audio{flex:1;min-width:165px;height:42px}button,summary{color:#135a49;cursor:pointer}button{padding:7px 9px;border:1px solid #b0d3c8;background:#fff;border-radius:7px}button:hover{background:#ebf7f1}section{white-space:pre-line}summary{font-size:14px}
</style><body><small>仙剑奇侠传　/　离线试听</small><h1>主题曲与片尾曲</h1><p>6 首作品，11 个版本。点播放即可试听。请把网页和音频放在同一个文件夹里。</p><main>"""+''.join(cards)+"""</main><script>
document.addEventListener('play',event=>document.querySelectorAll('audio').forEach(a=>{if(a!==event.target)a.pause()}),true);
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{const a=b.previousElementSibling;a.currentTime=Number(b.dataset.time);a.play().catch(()=>b.textContent='请点播放')})
</script></body></html>"""
(destination/"开始试听.html").write_text(page,encoding="utf-8")
print(destination,len(list(destination.iterdir())))
