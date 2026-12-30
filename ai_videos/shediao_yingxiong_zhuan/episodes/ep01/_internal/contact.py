from filmcut import *
import html
def local(q):return q.relative_to(E).as_posix()
rows=[];links=''
for r,sel in zip(TL,get(V/'selection.json')):
 k=r['n'];place=r['place'];hist=V/('%03d'%k)/'still.png'
 p=R/sel['source'];a=local(p);b=local(I/'sets'/place/'sample'/('%03d.jpg'%k));o=local(hist) if hist.exists() else b
 assert sha(p)==sel['sha256']
 rows.append(dict(k=k,title=r['scene'].upper()+' · '+r['id']+'　'+r['title'],where=r['location'],detail=r['action'] if k!=31 else '木板、门灯和雪地拖痕暗示救人经过。',speech=(r['speaker']+'　'+r['text']).strip(),image=a,origin=o,old=b,size=' × '.join(map(str,sel['size'])),line=r['line'],sec=f"{r['duration']:.2f}",t='%02d:%02d'%(int(r['start']//60),int(r['start']%60))))
 links+=f'<button data-i="{k-1}" aria-label="第{k}镜"><img loading="lazy" src="{a}"><span>{k:02}　{r["title"]}</span></button>'
page="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>风雪惊变　·　原幅审看</title>
<style>
body{color:#ede7dc;background:#121513;font:15px/1.6 "Microsoft YaHei",sans-serif;max-width:1690px;margin:auto;padding:1.6vw}button,a{color:inherit;cursor:pointer}button{border:1px solid #44443d;background:none;padding:8px 14px;border-radius:4px;font:inherit}button:hover,a:hover,.sel{border-color:#dcb582;color:#efc286}h1{font:32px KaiTi;margin:0}header,nav,section,footer{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}nav{justify-content:flex-start}small,#origin{color:#beb5a6}main{position:relative;display:grid;grid-template-columns:1fr;margin:14px 0}main img{width:100%;max-height:65vh;object-fit:contain;background:#090b0a;display:block}main.both{grid-template-columns:1fr 1fr;gap:8px}aside{display:flex;overflow:auto;gap:8px;padding:8px 0}aside button{min-width:154px;width:154px;flex-shrink:0;padding:3px;font-size:12px;text-align:left}aside img{width:100%;aspect-ratio:16/9;object-fit:contain}h2{margin:0;font-size:19px;color:#f4cd99}p{margin:6px 0}#dlg{color:#f3ce94}footer{margin-top:1em;border-top:1px solid #4c463e;padding-top:8px}@media(max-width:740px){main.both{grid-template-columns:1fr}main.both img{max-height:32vh}h1{font-size:23px}button{padding:5px}}
</style><header><h1>风雪惊变　<small>第一集 · 原幅审看</small></h1><nav><button id="prev">← 上一镜</button><button id="next">下一镜 →</button><button id="compare">对照旧预演</button><button id="first">对照首轮图</button><a id="save" download>下载原图</a></nav></header>
<main id="show"></main><section><h2 id="title"></h2><span id="origin"></span></section><p id="txt"></p><p id="dlg"></p><aside id="strip">STRIP</aside>
<footer><small>左右键切镜 · 并排时左旧右新 · 人物与置景仍在复核 · 本页为静帧对照</small><a href="LINK">管理页连续播放 ↗</a></footer>
<script>
const rows=ROWS, el=id=>document.getElementById(id);let ix=0,mode="";
function set(i){ix=(i+rows.length)%rows.length;const x=rows[ix];el("title").textContent=x.t+"   /   "+x.title+"　"+x.where;el("origin").textContent=x.sec+" 秒　·　第一回 L"+x.line+"　·　"+x.size+"　·　"+x.k+" / "+rows.length;el("txt").textContent=x.detail;el("dlg").textContent=x.speech;const layer=el("show");layer.className=mode?"both":"";layer.replaceChildren();for(const file of mode?[x[mode],x.image]:[x.image]){let a=document.createElement("a");a.href=file;a.target="_blank";const im=new Image();im.src=file;im.alt=x.title;a.append(im);layer.append(a)}el("save").href=x.image;el("save").download=String(x.k).padStart(3,"0")+"_"+x.title+".png";document.querySelectorAll("aside button").forEach((b,n)=>b.classList.toggle("sel",n==ix));el("strip").querySelector(".sel").scrollIntoView({block:"nearest",inline:"center"});for(const [id,key] of [["first","origin"],["compare","old"]])el(id).classList.toggle("sel",mode==key);el("first").disabled=x.origin===x.old}
el("prev").onclick=()=>set(ix-1);el("next").onclick=()=>set(ix+1);el("compare").onclick=()=>{mode=mode==="old"?"":"old";set(ix)};el("first").onclick=()=>{mode=mode==="origin"?"":"origin";set(ix)};document.querySelectorAll("aside button").forEach((b,n)=>b.onclick=()=>set(n));onkeydown=e=>{if(e.key==="ArrowLeft")set(ix-1);if(e.key==="ArrowRight")set(ix+1)};set(0)
</script></html>"""
page=page.replace('STRIP',links).replace('ROWS',json.dumps(rows,ensure_ascii=False)).replace('LINK','http://127.0.0.1:8766/episode-preview?path='+rel(fp('board').parent))
(E/'原幅对照.html').write_text(page,'utf8')
