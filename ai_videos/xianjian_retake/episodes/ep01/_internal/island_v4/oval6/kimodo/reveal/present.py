from pathlib import Path
import cv2,json,subprocess,sys
from playwright.sync_api import sync_playwright
K=Path(__file__).absolute().parent
R=json.loads((K/'cue.json').read_text('utf8'))
freeze=4
def stamp(t):return f'{int(t//60):02d}:{t%60:05.2f}'
def phase(i):return next(s for limit,s in [(11,'双怪夹击'),(23,'换边反击'),(26,'石后现身'),(36,'藤鞭虚招'),(42,'避开风柱'),(60,'抢入破绽')] if i<=limit)
def foot(r):
 if not r['foot']:return '没有新的落脚'
 f,=r['foot'];return '第 %02d 次落脚　%s脚移了 %.2f 米'%(f['seq'],'左右'[f['leg']],f['distance'])
def span(r):return f"{stamp(r['f0']/48)} – {stamp(r['f1']/48)}"
def layout(r):
 i=r['id']
 key='绿线为大叶怪走过的路线' if 24<=i<=26 else '同脚位移　● 起点　◎ 落点'
 return """<!doctype html><meta charset=utf-8><style>
 *{box-sizing:border-box}body{margin:0;color:#edf2f0;background:#101d23;font-family:'Microsoft YaHei';font-size:27px}
 header,footer{height:70px;display:flex;align-items:center;gap:32px;padding:0 34px;background:#132329}
 header{border-bottom:4px solid #294047}
 strong{color:#f9d490}header b{font-size:31px}small{font-size:22px;color:#b5c9ca}
 .end{margin-left:auto}aside{position:absolute;top:421px;right:0;width:624px;padding:20px 30px 0;background:#16262d;height:459px}
 h2{margin:0 0 18px;font-size:32px;color:white;display:flex;align-items:center;gap:14px} h2 i{background:#a7e7da;color:#17332d;border-radius:6px;font-size:24px;padding:3px 12px;font-style:normal}
 section{display:grid;grid-template-columns:84px auto;gap:13px;line-height:1.48;height:116px;padding:13px 0;border-top:1px solid #364b52}
 section div{text-wrap:balance}section b{font-size:22px;margin-top:4px;color:#a6c1c1}
 section:last-child b{color:#ffcf84}section:last-child{color:#ffe5b3}
 footer{position:absolute;bottom:0;left:0;width:100%;height:80px;gap:18px;font-size:24px}
 footer b{color:#95dfcf}footer .end{color:#ffe5b3;font-size:26px}
 </style>"""+f"""<header><b>林战　/　{phase(i)}</b><strong>{i:02d} <small>/ 60</small></strong><small>连看时间　{span(r)}</small><small class="end">左图看走位　　右图看动作</small></header>
 <aside><h2><i>{r['kind']}</i>{r['label']}</h2>"""+''.join(f"<section><b>{title}</b><div>{r[key]}</div></section>" for title,key in [('观察','signal'),('动作','move'),('理由','why')])+f"""</aside>
 <footer><small>按进林方向</small> <b>↑ 左侧　 ↓ 右侧　 → 前方</b> <span class="end">{foot(r)}</span><small>{key}</small></footer>
 <div style="position:absolute;top:66px;height:4px;background:#96dbc9;width:{i/60*100}%"></div>"""
def panels():
 with sync_playwright()as pw:
  b=pw.chromium.launch(channel='chrome',headless=True)
  p=b.new_page(viewport=dict(width=1680,height=960))
  for r in R:
   p.set_content(layout(r))
   assert p.evaluate("""()=>Array.from(document.querySelectorAll('section div')).every(x=>x.offsetHeight<91)&&document.querySelector('aside section:last-child').getBoundingClientRect().bottom<=880"""),r
   p.screenshot(path=str(K/f"board{r['id']}.png"))
  b.close()
from plot import draw
def encode():
 expr="setpts='PTS+"+str(48*freeze)+"*("+"+".join("gt(N,%d)"%r['sample'] for r in R)+")',fps=fps=48:round=near"
 p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr24','-s','1680x960','-framerate','48','-i','pipe:0','-vf',expr,'-c:v','libx264','-threads','12','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-g','48','-movflags','+faststart','-an',str(K/'guide.mp4')],stdin=subprocess.PIPE)
 for r in R:
  bg=cv2.imread(str(K/f"board{r['id']}.png"))
  assert r['f0']<=r['sample']<r['f1']
  for i in range(r['f0'],r['f1']):
   nm=f'x{i+1:04d}.jpg'
   bg[70:880,:1056]=cv2.imread(str(K/'side'/nm))
   bg[70:421,1056:]=cv2.resize(cv2.imread(str(K/'main'/nm)),(624,351),interpolation=cv2.INTER_AREA)
   draw(bg,i,r)
   if i==r['sample']:cv2.imwrite(str(K/f"s{r['id']}.jpg"),bg)
   p.stdin.write(bg.tobytes())
  if r['id']%10==0:print(r['id'],flush=True)
 p.stdin.close()
 assert not p.wait()
if __name__=='__main__':
 if 'redo' not in sys.argv:panels()
 encode()
