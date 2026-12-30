"""从已发布的本地审看片读回镜号、原图、对应机位和可编辑场地。无网络依赖。"""
from edition import *
import os,sys,html
def epfile(p):
 q=p if isinstance(p,Path)else R/p
 assert q.is_file()and q.stat().st_size>0,q
 return q.relative_to(E).as_posix()
def moment(sec):
 f=round(sec*24)
 return '%02d:%02d:%02d'%(f//1440,f//24%60,f%24)
def public(p):
 return 'http://127.0.0.1:8766/episode-preview?path='+rel(p)
def plan(pack):
 o=get(P/'board_v3/preview.json')
 clips=get(V/('inputs'+pack+'.json'))
 selected=get(V/'selection.json');timing=get(V/'timeline.json')
 assert len(o['items'])==len(clips)==len(timing)==len(selected)==215
 views=[]
 for role,label in [('board','故事板'),('film','Blender 彩色'),('python','Python 绘制')]:
  where=P/(role+'_v3')
  if not (where/'preview.json').is_file():continue
  known=get(where/'preview.json')
  assert known['sha256']==sha(R/known['video'])and len(known['items'])==len(timing)
  assert all(a['key']==b['key'] and abs(a['t']-b['start'])<.0001 for a,b in zip(known['items'],timing))
  views.append([label,epfile(known['video']),public(where)])
 white=P/'board_v3'/next(x['file']for x in o['downloads']if '白模'in x['label'])
 views.append(['白模 · 无声',epfile(white),public(white.parent)+'&view=geometry'])
 links=[]
 actions=dict(l.split(' ',1)for l in (V/'actionM.notes').read_text('utf8').splitlines())
 for q,sel,g,it in zip(timing,selected,clips,o['items']):
  assert q['n']==sel['n']==g['shots'][0]['item']
  assert sel['key']==q['key']==it['key']and sel['source']==it['image']
  x=g['inputs'];foo=epfile(g['space']['layout'])
  assert x[0]['width']==3200 and x[1]['width']==2560 and x[-1]['kind']=='video'
  assets=[]
  for row in x[:2]+x[2:-1]:
   role=row['role'].replace('场景主图 · 广角','场地广角').replace('白模视频 · 走位','白模走位')
   assets.append([role,epfile(row['path']),str(row['width'])+' × '+str(row['height'])])
  original=epfile(sel['source'])
  # Include a prior take only when a different, readable file is actually available.
  old=sel.get('baseline')
  if old and old!=sel['source'] and (R/old).is_file()and sha(R/old)!=sel['sha256']:
   assets.append(['对照旧稿',epfile(old),'先前版本'])
  # The text in the catalogue is editorial. Dialogue comes from this exact revision.
  row=[q['sid'],q['heading'],it['title'].split('　')[-1],q['scene'],q['id'],moment(q['start']),q['frame'],q['frames'],original,q['text'],q['location'],q['time'],actions[q['sid']],foo,assets,q['line']]
  links.append(row)
 assert sum(y[7]for y in links)==18025
 return dict(clips=views,shots=links,prelim=pack=='F',name='风雪惊变',white=epfile(white))
FORMAT=r'''<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>风雪惊变　第一集 · 逐镜审看</title>
<style>
*{box-sizing:border-box}html{color-scheme:dark;--ink:#e9e3d6;--gold:#dec091;--hair:#333632;--muted:#b0b1a9;--sea:#8eb6b1}html,body{margin:0;background:#111411;color:var(--ink);font:15px/1.6 "Microsoft YaHei",sans-serif}body{max-width:1920px;margin:auto;padding:0 clamp(14px,3.3vw,66px) 50px}header,.bar,nav,.line,.tools,.stack{display:flex;align-items:center;gap:12px;flex-wrap:wrap}header,.bar,.line{justify-content:space-between}header{padding:22px 0 18px;border-bottom:1px solid var(--hair)}h1,h2,p,figure{margin:0}h1,h2{font-family:STSong,SimSun,serif}h1{font-size:clamp(24px,2.2vw,38px);letter-spacing:.09em;line-height:1.15}h2{font-weight:500;font-size:24px}small{font-size:13px;color:var(--muted)}.brand{display:flex;align-items:center;gap:18px}.mark{font-family:STSong,SimSun,serif;border:1px solid #c7745e;padding:2px 5px;letter-spacing:2px;writing-mode:vertical-rl;text-orientation:upright;background:#963f2b;color:#f4e4c9;font-size:16px;line-height:1.25}button,a,select,input{font:inherit;cursor:pointer;transition:background .17s}a{color:var(--gold);text-decoration:none}a:hover{text-decoration:underline}button,select,input{padding:.4em .9em;border:1px solid #494d47;border-radius:4px;background:#191d19;color:var(--ink)}button:hover,select:hover{background:#303830}button.selected{color:#161713;background:var(--gold);border-color:var(--gold)}button:disabled{opacity:.35;cursor:default}:focus-visible{outline:2px solid #dca45d;outline-offset:3px}button svg{vertical-align:middle}main{display:grid;grid-template-columns:minmax(0,1fr) clamp(286px,24vw,387px);gap:clamp(18px,2.2vw,42px);margin-top:18px}.stack{gap:7px}#modes{flex:1}#modes button{font-size:14px}.bar{padding-bottom:13px}.tc{font:13px/1.5 Consolas,monospace;letter-spacing:.04em;color:var(--gold)}.tc b{color:var(--sea);margin-right:12px}figure{background:#060807;position:relative;border-radius:5px;overflow:hidden;aspect-ratio:16/9;display:grid;place-items:center;box-shadow:0 8px 40px #03070445}figure img,figure video{width:100%;height:100%;object-fit:contain;position:absolute;inset:0}figure img{cursor:zoom-in}#preview{font-size:14px}.line{margin:14px 0 8px}.line .tools{gap:6px}.tools button{padding:.18em .64em;min-width:32px}#word{font-size:18px;margin-top:10px;color:#efe2c6}#story{color:var(--muted);font-size:15px;max-width:52em;margin:8px 0}#mark{color:var(--sea);font-size:13px}.dim{color:var(--muted);font-size:13px}.assets{display:flex;gap:8px;flex-wrap:wrap;margin-top:9px}.assets button,.assets a{padding:4px 11px;border:1px solid var(--hair);border-radius:4px;background:#1b211f;color:var(--sea);font-size:14px}.assets button:hover,.assets a:hover{background:#29413a}details{margin-top:16px;padding:12px 0;border-top:1px solid var(--hair)}summary{cursor:pointer;color:var(--muted)}aside{display:flex;flex-direction:column;min-width:0}.filters{display:flex;flex-wrap:wrap;gap:9px;margin-bottom:10px}select,input{min-width:0;width:100%;font-size:14px}input{cursor:text}#rail{overflow-y:auto;overscroll-behavior:contain;scrollbar-color:#6c7266 transparent;padding-right:5px;max-height:calc(100vh - 268px);min-height:250px}#rail button{display:flex;width:100%;gap:13px;align-items:center;border-radius:5px;background:none;border:1px solid transparent;text-align:left;padding:7px}#rail img{width:34%;height:auto;aspect-ratio:16/9;object-fit:cover;background:#080a08}#rail span{min-width:0;display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}#rail small{display:block;font:12px/1.8 Consolas,monospace;color:#9aa597}#rail button:hover{background:#212722}#rail button[aria-current=true]{border-color:#a48351;background:#29271e;color:#f0cc93}#rail button[aria-current=true] small{color:#d6b984}#summary{margin:0 0 7px}.foot{display:flex;gap:12px;flex-wrap:wrap;justify-content:space-between;border-top:1px solid var(--hair);padding:14px 0;color:var(--muted);font-size:13px;margin-top:18px}.guide{max-width:77em;line-height:1.96}dialog{background:#101310;padding:0;width:94vw;height:94vh;border:1px solid #514e43;max-width:none;max-height:none}dialog::backdrop{background:#050604eb}dialog .tools{height:54px;padding:0 12px;justify-content:space-between}dialog img{margin:auto;display:block;max-width:100%;max-height:100%;object-fit:contain;cursor:zoom-in}#holder{height:calc(100% - 54px);overflow:auto;display:grid;place-items:center}#holder.native{display:block}#holder.native img{max-width:none;max-height:none;cursor:zoom-out}[hidden]{display:none!important}
@media(max-width:980px){body{padding:0 16px 30px}main{display:block}.brand{gap:11px}.mark{font-size:15px}header{padding-top:16px}nav{font-size:14px}aside{margin-top:25px}.filters>*{flex:1}#rail{max-height:54vh}#rail img{max-width:168px}.line{gap:7px}.line h2{font-size:21px}#modes button{padding:.39em .65em}}
@media(max-width:590px){header{gap:11px}small{font-size:12px}#modes{flex-basis:100%}#rail img{width:36%}.tc{font-size:12px}#word{font-size:16px}#story{font-size:14px}.guide{font-size:13px}.bar{gap:8px}#rail{min-height:270px}.assets button,.assets a{font-size:13px}dialog .tools{font-size:12px}}
</style></head><body><header><div class="brand"><span class="mark">第一集</span><div><h1>风雪惊变</h1><small>射雕英雄传　/　第三剪　·　12 分 31 秒　·　215 镜</small></div></div><nav><a href="第三版分场.md">分场</a><a href="改编研究.md">改编依据</a><a href="cue/声音审看与出处.md">声音</a><a id="preview" target="_blank" rel="noopener">打开本机审看页 ↗</a></nav></header>
<main><section>
<div class="bar"><div id="modes" class="stack"></div><div class="tc" id="tc"></div></div>
<figure><img id="picture" alt="本镜原图"><video id="video" controls preload="none" playsinline hidden></video></figure>
<div class="line"><h2 id="title"></h2><div class="tools"><button id="prev" aria-label="上一镜">←</button><span id="counter" class="tc"></span><button id="next" aria-label="下一镜">→</button></div></div>
<div id="mark"></div><p id="word"></p><p id="story"></p>
<div class="stack"><a id="source" target="_blank">打开原图 ↗</a><span class="dim" id="dims"></span><button id="loop" hidden>循环本镜</button></div>
<details open><summary>同镜参考与场地工程</summary><div id="assets" class="assets"></div></details>
<small class="guide" id="hint"></small>
</section><aside><div class="filters"><select aria-label="场次" id="scene"></select><input id="find" placeholder="查台词、场地或镜号" type="search" aria-label="查台词、场地或镜号"></div><small id="summary"></small><div id="rail"></div></aside></main>
<div class="foot"><span>← / → 换镜　·　点图放大　·　24 帧 / 秒　·　人物对白暂以字幕呈现</span><span>本地审看　/　未送 Seedance</span></div>
<dialog id="box"><div class="tools"><span id="caption"></span><a id="full" target="_blank" rel="noopener">原件 ↗</a><button id="close">关闭</button></div><div id="holder"><img id="big" alt=""></div></dialog>
<script type="application/json" id="content">@@DATA@@</script>
<script>
const by=id=>document.getElementById(id)
const data=JSON.parse(by('content').textContent), rows=data.shots
const rail=by('rail'),v=by('video'),img=by('picture'),box=by('box'),sel=by('scene')
let cur=Math.max(0,rows.findIndex(r=>r[0]===location.hash.slice(1))),mode=-1,single=false,seeking=false,token=0,mappings=new Map()
const pad=(n,k=3)=>String(n).padStart(k,'0')
const put=(p,t,x,cls)=>{let a=document.createElement(t);a.textContent=x;if(cls)a.className=cls;p.append(a);return a}
const tap=(p,n,f)=>{const a=put(p,'button',n);a.onclick=f;return a}
const index=(n)=>'G'+pad(n+1)
sel.add(new Option('全部场次　/　31',''))
for(let r of rows)if(!sel.querySelector('option[value="'+r[3]+'"]'))sel.add(new Option(pad(r[3].slice(1),2)+'　'+r[1],r[3]))
function railfocus(){
  for(let [k,e] of mappings)e.setAttribute('aria-current',k===cur?'true':'false')
  let b=mappings.get(cur)
  if(!b)return
  let dy=b.getBoundingClientRect().top-rail.getBoundingClientRect().top
  if(dy<1||dy+b.offsetHeight>rail.clientHeight)rail.scrollTop+=dy-rail.clientHeight*.4
}
function list(){
 let k=by('find').value.trim().toLowerCase()
 rail.replaceChildren();mappings.clear()
 rows.forEach((r,n)=>{
  if(sel.value&&sel.value!==r[3])return
  if(k&&![r[0],index(n),r[1],r[2],r[9],r[10],r[12],r[3]+'_'+r[4],r[3]+' '+r[4],...r[14].map(x=>x[0])].join(' ').toLowerCase().includes(k))return
  let b=tap(rail,'',()=>openShot(n))
  let thumb=document.createElement('img');thumb.alt='';thumb.loading='lazy';thumb.decoding='async';thumb.src=r[8];b.append(thumb)
  let txt=put(b,'span',r[2]);put(txt,'small',index(n)+'  ·  '+r[5].slice(0,5));mappings.set(n,b)
 })
 by('summary').textContent=mappings.size?mappings.size+' 镜　·　点击定位':'未找到匹配镜头'
 railfocus()
}
function light(label,url,description){
 by('big').src=url;by('big').alt=label;by('full').href=url;by('caption').textContent=label+'　'+description
 by('holder').className='';box.showModal()
}
function show(n,first=false){
 n=Math.max(0,Math.min(rows.length-1,n))
 if(!first&&n===cur)return
 cur=n;let r=rows[n]
 if(location.hash.slice(1)!==r[0]){try{history.replaceState(null,'','#'+r[0])}catch{}}
 document.title=index(n)+' '+r[2]+'　·　风雪惊变'
 if(mode<0)img.src=r[8]
 img.alt=r[2]+'　'+r[10]
 by('title').textContent=r[2]
 by('counter').textContent=pad(n+1)+' / 215'
 by('tc').replaceChildren();put(by('tc'),'b',index(n));by('tc').append(r[5]+'  +'+r[7]+'f')
 by('prev').disabled=n===0;by('next').disabled=n===rows.length-1
 by('mark').textContent='第 '+r[3].slice(1)+' 场　'+r[1]+'　/　'+r[10]+' · '+r[11]
 by('word').textContent=r[9]?'「'+r[9].split(' / ').join('」　「')+'」':''
 by('story').textContent=r[12]
 by('source').href=r[8];by('dims').textContent='Codex 独幅　1672 × 941'
 by('preview').href=data.clips[Math.max(0,mode)][2]+'&scene='+r[3]+'&shot='+r[4]
 let a=by('assets');a.replaceChildren()
 for(const [label,url,d] of r[14])tap(a,label,()=>light(label,url,d))
 let g=put(a,'a','Blender 工程 ↗');g.href=r[13];g.title=r[13]
 railfocus()
}
function seekHere(play=false){
 let f=rows[cur][6]/24, stamp=++token
 let go=()=>{
  if(stamp!==token||mode<0)return
  seeking=true;v.currentTime=f+.001
  if(play)v.play().catch(()=>{})
  if(!v.seeking)seeking=false
 }
 if(v.readyState>0)go();else v.addEventListener('loadedmetadata',go,{once:true})
}
function openShot(n){
 const resume=!v.paused
 show(n)
 if(mode>=0)seekHere(resume)
}
function choose(j){
 if(j===mode)return
 let keep=!v.paused,at=v.currentTime
 let moving=mode>=0
 token++;v.pause()
 mode=j;img.hidden=j>=0;v.hidden=j<0
 by('loop').hidden=j<0
 for(let [i,e] of Array.from(by('modes').children).entries()){e.classList.toggle('selected',j===i-1);e.setAttribute('aria-pressed',j===i-1)}
 show(cur,true)
 if(j<0){v.removeAttribute('src');v.load();seeking=false;return}
 v.src=data.clips[j][1];v.preload='metadata';v.load()
 if(moving&&at>0){
  let stamp=++token;seeking=true
  v.addEventListener('loadedmetadata',()=>{if(stamp!==token)return;v.currentTime=at;if(keep)v.play().catch(()=>{})},{once:true})
 }else{seeking=true;seekHere(keep)}
}
function tick(){
 if(mode<0||v.seeking||seeking||!v.readyState)return
 const f=Math.floor(v.currentTime*24+.00001)
 const r=rows[cur]
 if(single&&!v.paused&&f>=r[6]+r[7]){seekHere(true);return}
 if(f>=r[6]&&f<r[6]+r[7])return
 let lo=0,hi=rows.length
 while(hi-lo>1){let m=(lo+hi)>>1;if(rows[m][6]<=f)lo=m;else hi=m}
 show(lo)
}
function step(){if(v.paused)return;tick();requestAnimationFrame(step)}
v.addEventListener('play',step)
v.addEventListener('seeked',()=>{seeking=false;tick()})
v.addEventListener('timeupdate',tick)
v.addEventListener('ended',()=>{if(single)seekHere(true)})
by('loop').onclick=()=>{single=!single;by('loop').classList.toggle('selected',single);by('loop').textContent=single?'取消循环':'循环本镜';if(single)seekHere(true)}
img.onclick=()=>light(rows[cur][2],rows[cur][8],'1672 × 941')
by('close').onclick=()=>box.close()
by('big').onclick=()=>by('holder').classList.toggle('native')
by('prev').onclick=()=>openShot(cur-1)
by('next').onclick=()=>openShot(cur+1)
sel.onchange=list;by('find').oninput=list
window.addEventListener('hashchange',()=>{let n=rows.findIndex(r=>r[0]===location.hash.slice(1));if(n!==-1)openShot(n)})
window.addEventListener('keydown',e=>{
 if(box.open||['INPUT','SELECT','TEXTAREA','VIDEO'].includes(e.target.tagName)||e.altKey||e.ctrlKey)return
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
 e.preventDefault();openShot(cur+(e.key==='ArrowRight'?1:-1))}
})
by('hint').textContent=(data.prelim?'本页采用更新后的动作说明，播放器附件和 13 处白模场地仍待替换。':'白模可查看机位与走位，彩色和手绘风格使用不同的着色方法。')+' 原图和三维场地分别制作，按时间与镜号对应。图中的演员、光线、服饰和空间可能存在差异。广角展示场地全貌，同位空景取该镜中段。工程保留动作供检查。'
tap(by('modes'),'原图',()=>choose(-1)).className='selected'
data.clips.forEach(([k],i)=>tap(by('modes'),k,()=>choose(i)))
list();show(cur,true)
</script></body></html>'''
def build(pk):
 data=plan(pk)
 html=FORMAT.replace('@@DATA@@',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
 page=E/'逐镜审看.html'
 write(page,html)
 print('逐镜',sha(page),len(data['shots']),[u[0]for u in data['clips']],sum(any(v[0]=='对照旧稿'for v in q[14])for q in data['shots']))
if __name__=='__main__':build(sys.argv[1])
