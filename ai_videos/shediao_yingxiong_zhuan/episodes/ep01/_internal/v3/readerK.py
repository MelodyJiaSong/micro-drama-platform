"""从已发布的本地审看片读回镜号、原图、对应机位和可编辑场地。无网络依赖。"""
from edition import *
from masterK import title as dest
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
def selected_clips(timing):
 bank={}
 for mode,folder in [('film','negatives'),('python','prints')]:
  file=V/'drawing'/('mount-'+mode+'.json')
  if not file.is_file():continue
  picks=get(file)
  for q in timing:
   sid=q['sid']
   if sid not in picks:continue
   row=picks[sid]
   ref=V/'photography'/'releaseJ'/folder/'final'/row['revision']/f"{q['n']:03d}_{sid}"
   record=get(ref/'receipt.json')
   assert record['binding']['key']==q['key'] and record['binding']['model']==row['model']
   assert record['binding']['start']==q['frame'] and record['grade']['frames']==q['frames']
   clip=ref/'grade.mp4'
   assert record['grade']['file']==rel(clip) and sha(clip)==row['grade']==record['grade']['sha256']
   bank.setdefault(sid,{})[mode]=epfile(clip)
 return bank
def plan(pack):
 o=get(P/'board_review/preview.json')
 clips=get(V/('inputs'+pack+'.json'))
 selected=get(V/'selectionK.json');timing=get(V/'timelineJ.json')
 assert len(o['items'])==len(clips)==len(timing)==len(selected)==215
 views=[]
 for role,label in [('board','故事板'),('film','Blender 彩色'),('python','Python 水墨')]:
  where=dest(role)
  if role=='python' and not (where/'preview.json').is_file():
   where=P/'python_ink_j'
   label='Python 水墨初剪'
  if not (where/'preview.json').is_file():continue
  known=get(where/'preview.json')
  assert known['sha256']==sha(R/known['video'])and len(known['items'])==len(timing)
  assert all(a['key']==b['key'] and abs(a['t']-b['start'])<.0001 for a,b in zip(known['items'],timing))
  views.append([label,epfile(known['video']),public(where)])
 white=P/'board_review'/next(x['file']for x in o['downloads']if '白模'in x['label'])
 views.append(['白模 · 无声',epfile(white),public(white.parent)+'&view=geometry'])
 checked=set();links=[]
 voices=get(E/'cue/_internal/v3/studio5/solo.json')['sources']
 cinema_report=get(V/'qc/film-J-reel.json') if (dest('film')/'preview.json').exists()else None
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
  beats=[]
  for r in sel['beats']:
   name=epfile(r['source']);assert sha(R/r['source'])==r['sha256']
   beats.append([r['frame'],r['length'],name,r.get('moment',''),r['size'][0],r['size'][1]])
  assert beats[0][0]==q['frame'] and sum(x[1]for x in beats)==q['frames']
  old=sel.get('previous',sel.get('baseline'))
  if old and old!=sel['source'] and (R/old).is_file() and old not in [r['source']for r in sel['beats']]:
   assets.append(['对照旧稿',epfile(old),'先前版本'])
  recordings=[]
  for s in voices:
   if s['key']==q['key']:
    assert s['model']=='seed_audio_1.5'and sha(R/s['file'])==s['sha256']
    recordings.append([s['role'],s['line'],epfile(s['file']),round(s['first']*24)])
  assert len(recordings)==len(q['cues'])
  cinema=None
  if cinema_report:
   tr=cinema_report['shots'][q['n']-1]
   if tr.get('portrait'):
    src=R/tr['portrait']['modelFile']
    cinema=epfile(src)
    if str(src)not in checked:
     assert sha(src)==tr['portrait']['model']
     checked.add(str(src))
  prompt=epfile(g['promptPath'])
  row=[q['sid'],q['heading'],it['title'].split('　')[-1],q['scene'],q['id'],moment(q['start']),q['frame'],q['frames'],original,q['text'],q['location'],q['time'],actions[q['sid']],foo,assets,q['line'],beats,recordings,cinema,prompt]
  links.append(row)
 assert sum(y[7]for y in links)==18025
 return dict(clips=views,shots=links,takes=selected_clips(timing),prelim=pack=='F',name='风雪惊变',white=epfile(white))
FORMAT=r'''<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>风雪惊变　第一集 · 逐镜审看</title>
<style>
*{box-sizing:border-box}html{color-scheme:dark;--ink:#e9e3d6;--gold:#dec091;--hair:#333632;--muted:#b0b1a9;--sea:#8eb6b1}html,body{margin:0;background:#111411;color:var(--ink);font:15px/1.6 "Microsoft YaHei",sans-serif}body{max-width:1920px;margin:auto;padding:0 clamp(14px,3.3vw,66px) 50px}header,.bar,nav,.line,.tools,.stack{display:flex;align-items:center;gap:12px;flex-wrap:wrap}header,.bar,.line{justify-content:space-between}header{padding:22px 0 18px;border-bottom:1px solid var(--hair)}h1,h2,p,figure{margin:0}h1,h2{font-family:STSong,SimSun,serif}h1{font-size:clamp(24px,2.2vw,38px);letter-spacing:.09em;line-height:1.15}h2{font-weight:500;font-size:24px}small{font-size:13px;color:var(--muted)}.brand{display:flex;align-items:center;gap:18px}.mark{font-family:STSong,SimSun,serif;border:1px solid #c7745e;padding:2px 5px;letter-spacing:2px;writing-mode:vertical-rl;text-orientation:upright;background:#963f2b;color:#f4e4c9;font-size:16px;line-height:1.25}button,a,select,input{font:inherit;cursor:pointer;transition:background .17s}a{color:var(--gold);text-decoration:none}a:hover{text-decoration:underline}button,select,input{padding:.4em .9em;border:1px solid #494d47;border-radius:4px;background:#191d19;color:var(--ink)}button:hover,select:hover{background:#303830}button.selected{color:#161713;background:var(--gold);border-color:var(--gold)}button:disabled{opacity:.35;cursor:default}:focus-visible{outline:2px solid #dca45d;outline-offset:3px}button svg{vertical-align:middle}main{display:grid;grid-template-columns:minmax(0,1fr) clamp(286px,24vw,387px);gap:clamp(18px,2.2vw,42px);margin-top:18px}.stack{gap:7px}#modes{flex:1}#modes button{font-size:14px}.bar{padding-bottom:13px}.tc{font:13px/1.5 Consolas,monospace;letter-spacing:.04em;color:var(--gold)}.tc b{color:var(--sea);margin-right:12px}figure{background:#060807;position:relative;border-radius:5px;overflow:hidden;aspect-ratio:16/9;display:grid;place-items:center;box-shadow:0 8px 40px #03070445}figure img,figure video{width:100%;height:100%;object-fit:contain;position:absolute;inset:0}figure img{cursor:zoom-in}#preview{font-size:14px}.line{margin:14px 0 8px}.line .tools{gap:6px}.tools button{padding:.18em .64em;min-width:32px}#word{font-size:18px;margin-top:10px;color:#efe2c6}#story{color:var(--muted);font-size:15px;max-width:52em;margin:8px 0}#mark{color:var(--sea);font-size:13px}.dim{color:var(--muted);font-size:13px}.assets{display:flex;gap:8px;flex-wrap:wrap;margin-top:9px}.assets button,.assets a{padding:4px 11px;border:1px solid var(--hair);border-radius:4px;background:#1b211f;color:var(--sea);font-size:14px}.assets button:hover,.assets a:hover{background:#29413a}details{margin-top:16px;padding:12px 0;border-top:1px solid var(--hair)}summary{cursor:pointer;color:var(--muted)}aside{display:flex;flex-direction:column;min-width:0}.filters{display:flex;flex-wrap:wrap;gap:9px;margin-bottom:10px}select,input{min-width:0;width:100%;font-size:14px}input{cursor:text}#rail{overflow-y:auto;overscroll-behavior:contain;scrollbar-color:#6c7266 transparent;padding-right:5px;max-height:calc(100vh - 268px);min-height:250px}#rail button{display:flex;width:100%;gap:13px;align-items:center;border-radius:5px;background:none;border:1px solid transparent;text-align:left;padding:7px}#rail img{width:34%;height:auto;aspect-ratio:16/9;object-fit:cover;background:#080a08}#rail span{min-width:0;display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}#rail small{display:block;font:12px/1.8 Consolas,monospace;color:#9aa597}#rail button:hover{background:#212722}#rail button[aria-current=true]{border-color:#a48351;background:#29271e;color:#f0cc93}#rail button[aria-current=true] small{color:#d6b984}#summary{margin:0 0 7px}.foot{display:flex;gap:12px;flex-wrap:wrap;justify-content:space-between;border-top:1px solid var(--hair);padding:14px 0;color:var(--muted);font-size:13px;margin-top:18px}.guide{max-width:77em;line-height:1.96}dialog{background:#101310;padding:0;width:94vw;height:94vh;border:1px solid #514e43;max-width:none;max-height:none}dialog::backdrop{background:#050604eb}dialog .tools{height:54px;padding:0 12px;justify-content:space-between}dialog img{margin:auto;display:block;max-width:100%;max-height:100%;object-fit:contain;cursor:zoom-in}#holder{height:calc(100% - 54px);overflow:auto;display:grid;place-items:center}#holder.native{display:block}#holder.native img{max-width:none;max-height:none;cursor:zoom-out}[hidden]{display:none!important}
@media(max-width:980px){body{padding:0 16px 30px}main{display:block}.brand{gap:11px}.mark{font-size:15px}header{padding-top:16px}nav{font-size:14px}aside{margin-top:25px}.filters>*{flex:1}#rail{max-height:54vh}#rail img{max-width:168px}.line{gap:7px}.line h2{font-size:21px}#modes button{padding:.39em .65em}}
@media(max-width:590px){header{gap:11px}small{font-size:12px}#modes{flex-basis:100%}#rail img{width:36%}.tc{font-size:12px}#word{font-size:16px}#story{font-size:14px}.guide{font-size:13px}.bar{gap:8px}#rail{min-height:270px}.assets button,.assets a{font-size:13px}dialog .tools{font-size:12px}}
#moments{display:flex;gap:.6em;flex-flow:row wrap;margin:10px 0 3px}#moments:empty,#lines:empty{display:none}
#moments button{text-align:left;flex:1 1 11em;display:grid;grid-template-columns:80px 1fr;align-items:center;padding:5px;gap:10px;background:#171b19;border:1px solid #3a3c36;border-radius:7px}
#moments img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;border-radius:3px}#moments small{font-size:11px;display:block}
#moments [aria-current=true]{border-color:var(--gold);background:#28261f;color:var(--gold)}
#lines{display:flex;flex-flow:column;gap:5px;margin:5px 0 9px}#lines button{text-align:left;color:var(--ink);font-weight:400;background:#171d1b;border:0;border-left:2px solid #74654e;white-space:normal;line-height:1.55;padding:8px 11px;min-height:37px}
#lines strong{font-size:14px;color:var(--gold);margin-right:12px;font-weight:500}#lines button[aria-pressed=true]{background:#293732}
#annotate{margin:.5em 0;border-top:1px solid var(--hair);border-bottom:1px solid var(--hair);padding:.45em 0}#memo{color:var(--ink);width:100%;resize:vertical;background:#1b1e1b;border:1px solid #4f5147;border-radius:5px;min-height:70px;margin:.8em 0 .25em;font:inherit;padding:10px}
#howmany{font-size:12px}.pending .review-dot{color:#eac189;font-weight:500}.review-dot{padding-right:6px}#savehint{font-size:12px;color:#a9b6ab}#rail button.pending{box-shadow:inset 3px 0 #cda269}
@media(max-width:520px){#moments button{flex-basis:100%}#moments{gap:4px}#lines button{font-size:14px}#lines strong{margin-right:5px}}
#watchTakes{color:var(--gold);border-color:#896d42;font-size:14px}
#takes{height:auto;max-height:94vh;padding:clamp(10px,1.8vw,28px);border-radius:8px;color:var(--ink)}
#takes .line{margin-top:0}#takes .tools{height:auto;padding:0;justify-content:flex-start;gap:8px}
#takes .tools button{padding:.35em .75em}
#takes select{width:auto;flex:1}#takeChoices{margin:12px 0;display:flex;gap:10px;flex-wrap:wrap}
#takeChoices select{min-width:min(100%,210px)}
#takePair{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:12px;margin:10px 0}
#takePair video{background:#070807;width:100%;max-height:59vh;aspect-ratio:16/9;display:block;object-fit:contain}
#takePair small{display:block;color:var(--sea);margin-bottom:5px}
#takeSeek{flex:1;min-width:100px;accent-color:var(--gold);cursor:pointer;padding:0}
#takeBar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:14px 0 4px}
#takeBar button{min-width:66px}#takeAt{font-variant-numeric:tabular-nums}
@media(max-width:950px){#takePair video{max-height:24vh}#takes h2{font-size:19px}#takes .tools button{font-size:13px}#takeAt{font-size:12px}}
</style></head><body><header><div class="brand"><span class="mark">第一集</span><div><h1>风雪惊变</h1><small>射雕英雄传　/　精剪　·　12 分 31 秒　·　215 镜　·　227 幅原画</small></div></div><nav><button id="watchTakes" hidden>精修单镜对看</button><a href="第三版分场.md">分场初稿</a><a href="改编研究.md">改编依据</a><a href="cue/精剪配音审听.html">配音审听</a><a id="preview" target="_blank" rel="noopener">打开本机审看页 ↗</a></nav></header>
<main><section>
<div class="bar"><div id="modes" class="stack"></div><div class="tc" id="tc"></div></div>
<figure><img id="picture" alt="本镜原图"><video id="video" controls preload="none" playsinline hidden></video></figure><div id="moments"></div>
<div class="line"><h2 id="title"></h2><div class="tools"><button id="prev" aria-label="上一镜">←</button><span id="counter" class="tc"></span><button id="next" aria-label="下一镜">→</button></div></div>
<div id="mark"></div><div id="lines"></div><audio id="solo" preload="none"></audio><p id="word" hidden></p><p id="story"></p>
<div class="stack"><a id="source" target="_blank">打开原图 ↗</a><span class="dim" id="dims"></span><button id="loop" hidden>循环本镜</button></div>
<details open><summary>同镜参考与场地工程</summary><div id="assets" class="assets"></div></details>
<details id="annotate"><summary>逐镜意见　<span id="howmany"></span></summary>
<textarea id="memo" placeholder="记下这一镜的意见，可写具体台词或动作" aria-label="本镜意见"></textarea>
<div class="tools"><button id="nextNote">跳到下一条</button><button id="downloadNotes">导出意见</button><span id="savehint">只存在当前浏览器，导出后可发给制作人员。</span></div></details>
<small class="guide" id="hint"></small>
</section><aside><div class="filters"><select aria-label="场次" id="scene"></select><input id="find" placeholder="查台词、场地或镜号" type="search" aria-label="查台词、场地或镜号"></div><small id="summary"></small><div id="rail"></div></aside></main>
<div class="foot"><span>← / → 换镜　·　点图放大　·　24 帧 / 秒　·　点台词单听　·　意见仅本地保存</span><span>本地审看　/　未送 Seedance</span></div>
<dialog id="box"><div class="tools"><span id="caption"></span><a id="full" target="_blank" rel="noopener">原件 ↗</a><button id="close">关闭</button></div><div id="holder"><img id="big" alt=""></div></dialog>
<dialog id="takes" aria-labelledby="takeTitle">
<div class="line"><h2 id="takeTitle">精修单镜对看</h2><button id="takeClose">关闭</button></div>
<small>逐镜审看 · 原片无声 · 循环播放当前一镜。要听对白，可回到水墨初剪的同一位置。</small>
<div id="takeChoices"><select id="takeKind" aria-label="筛选已选镜头"></select><select id="takeList" aria-label="选择精修镜头"></select></div>
<div class="tools"><button id="takePrev">← 上一镜</button><button id="takeNext">下一镜 →</button><button id="takeWhole">回到水墨初剪同一镜</button></div>
<div id="takePair"></div>
<div id="takeBar"><button id="takePlay">播放</button><input id="takeSeek" type="range" min="0" step="1" value="0" aria-label="定位本镜画面"><span class="tc" id="takeAt"></span></div>
<small id="takeText"></small>
</dialog>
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
const memo=by('memo'),memoKey='ep01.review.K.1',solo=by('solo')
let notes={},beat=0,active=-1
try{let o=JSON.parse(localStorage.getItem(memoKey)||'{}');if(o&&typeof o==='object')notes=o}catch{}
const framecode=n=>[pad(Math.floor(n/1440),2),pad(Math.floor(n/24)%60,2),pad(n%24,2)].join(':')
function note(n){return notes[rows[n][0]]||''}
function countReview(){
 let count=rows.filter((_,n)=>note(n).trim()).length
 by('howmany').textContent=count+' 镜有意见'
 by('downloadNotes').disabled=!count
 by('nextNote').disabled=!count
}
function addNotes(){
 let n=cur;notes[rows[n][0]]=memo.value
 if(!memo.value.trim())delete notes[rows[n][0]]
 try{localStorage.setItem(memoKey,JSON.stringify(notes));by('savehint').textContent='仅保存在本机当前浏览器，换设备前请导出。'}catch{by('savehint').textContent='浏览器不支持保存，请在关闭前导出。'}
 if(mappings.get(n))mappings.get(n).classList.toggle('pending',!!note(n).trim())
 countReview()
}
memo.addEventListener('input',addNotes)
by('downloadNotes').onclick=()=>{
 let list=['# 风雪惊变 · 第一集审看意见','','剪辑 K　24 帧 / 秒','']
 rows.forEach((r,n)=>{if(note(n).trim())list.push('## '+index(n)+'　'+r[3]+' · '+r[4]+'　'+r[5]+'　'+r[2],'',note(n).trim(),'')})
 let file=new Blob(['\ufeff',list.join('\n')],{type:'text/markdown;charset=utf-8'})
 let a=document.createElement('a');a.download='风雪惊变-第一集审看意见.md';a.href=URL.createObjectURL(file)
 document.body.append(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},2000)
}
by('nextNote').onclick=()=>{
 for(let x=1;x<=rows.length;x++){let n=(cur+x)%rows.length;if(note(n).trim()){by('find').value='';sel.value='';list();openShot(n);break}}
}
function singleLabel(n){
 let item=rows[cur][16][n]
 return item[4]+' × '+item[5]
}
function newBeat(n,seek=false){
 let r=rows[cur],item=r[16][n];beat=n
 if(mode<0)img.src=item[2]
 if(seek&&mode>=0)v.currentTime=(item[0]+.03)/24
 by('source').href=item[2];by('dims').textContent='Codex 独幅　'+singleLabel(n)
 Array.from(by('moments').children).forEach((p,j)=>p.setAttribute('aria-current',String(j===n)))
}
function stills(r){
 let items=by('moments');items.replaceChildren()
 if(r[16].length>1)r[16].forEach(([start,len,path,label],i)=>{
  const b=tap(items,'',()=>newBeat(i,true));b.dataset.id=i
  const thumb=put(b,'img','');thumb.alt='';thumb.src=path
  const text=put(b,'span',label||('画面 '+(i+1)))
  put(text,'small',framecode(start)+'　'+len+' 帧')
 })
 newBeat(0)
}
function silence(){
 if(!solo.paused)solo.pause()
 active=-1
 for(let b of by('lines').children)b.setAttribute('aria-pressed','false')
}
function speak(r){
 let target=by('lines');target.replaceChildren()
 r[17].forEach(([role,line,path,frame],i)=>{
  let b=tap(target,'',()=>{
   if(active===i&&!solo.paused){silence();return}
   v.pause();silence();active=i;b.setAttribute('aria-pressed','true')
   solo.src=path;solo.play().catch(silence)
  })
  put(b,'strong','▶　'+role);b.append(line);b.title='单听这句 · '+framecode(frame)
  b.setAttribute('aria-pressed','false');b.setAttribute('aria-label','单听'+role+'　'+line)
 })
}
v.addEventListener('play',silence);solo.addEventListener('ended',silence)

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
  b.classList.toggle('pending',!!note(n).trim());let thumb=document.createElement('img');thumb.alt='';thumb.loading='lazy';thumb.decoding='async';thumb.src=r[8];b.append(thumb)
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
 silence();cur=n;let r=rows[n];memo.value=note(n);countReview()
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
 stills(r);speak(r)
 by('preview').href=data.clips[Math.max(0,mode)][2]+'&scene='+r[3]+'&shot='+r[4]
 let a=by('assets');a.replaceChildren()
 for(const [label,url,d] of r[14])tap(a,label,()=>light(label,url,d))
 let g=put(a,'a','机位与白模工程 ↗');g.href=r[13];g.title=r[13]
 if(r[18]){let f=put(a,'a','彩色表演工程 ↗');f.href=r[18];f.title=r[18]}
 let w=put(a,'a','本镜提示词 ↗');w.href=r[19];w.target='_blank'
 railfocus()
}
function seekHere(play=false,which=0){
 let f=rows[cur][16][which][0]/24, stamp=++token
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
 let keep=!v.paused,at=v.currentTime,selBeat=beat
 let moving=mode>=0
 token++;v.pause()
 mode=j;img.hidden=j>=0;v.hidden=j<0
 by('loop').hidden=j<0
 for(let [i,e] of Array.from(by('modes').children).entries()){e.classList.toggle('selected',j===i-1);e.setAttribute('aria-pressed',j===i-1)}
 show(cur,true)
 if(j<0){newBeat(selBeat);v.removeAttribute('src');v.load();seeking=false;return}
 v.src=data.clips[j][1];v.preload='metadata';v.load()
 if(moving&&at>0){
  let stamp=++token;seeking=true
  v.addEventListener('loadedmetadata',()=>{if(stamp!==token)return;v.currentTime=at;if(keep)v.play().catch(()=>{})},{once:true})
 }else{seeking=true;seekHere(keep,selBeat)}
}
function tick(){
 if(mode<0||v.seeking||seeking||!v.readyState)return
 const f=Math.floor(v.currentTime*24+.00001)
 const r=rows[cur]
 if(single&&!v.paused&&f>=r[6]+r[7]){seekHere(true);return}
 if(f>=r[6]&&f<r[6]+r[7]){let x=r[16].findIndex(b=>b[0]<=f&&b[0]+b[1]>f);if(x>=0&&x!==beat)newBeat(x);return}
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
img.onclick=()=>light(rows[cur][2],rows[cur][16][beat][2],singleLabel(beat))
by('close').onclick=()=>box.close()
by('big').onclick=()=>by('holder').classList.toggle('native')
by('prev').onclick=()=>openShot(cur-1)
by('next').onclick=()=>openShot(cur+1)
sel.onchange=list;by('find').oninput=list
window.addEventListener('hashchange',()=>{let n=rows.findIndex(r=>r[0]===location.hash.slice(1));if(n!==-1)openShot(n)})
window.addEventListener('keydown',e=>{
 if(box.open||by('takes').open||['INPUT','SELECT','TEXTAREA','VIDEO'].includes(e.target.tagName)||e.altKey||e.ctrlKey)return
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
 e.preventDefault();openShot(cur+(e.key==='ArrowRight'?1:-1))}
})
by('hint').textContent=(data.prelim?'本页采用更新后的动作说明，播放器附件和 13 处白模场地仍待替换。':'白模可查看机位与走位，彩色和手绘风格使用不同的着色方法。')+' 原图和三维场地分别制作，按时间与镜号对应。图中的演员、光线、服饰和空间可能存在差异。广角展示场地全貌，同位空景取该镜中段。工程保留动作供检查。'
tap(by('modes'),'原图',()=>choose(-1)).className='selected'
data.clips.forEach(([k],i)=>tap(by('modes'),k,()=>choose(i)))
const takes=by('takes'),kinds=by('takeKind'),selected=by('takeList'),pair=by('takePair'),seek=by('takeSeek')
const inkMode=data.clips.findIndex(([k])=>k.startsWith('Python'))
by('takeWhole').hidden=inkMode<0
const available=Object.keys(data.takes)
for(const [key,label] of [['film','有 Blender 精修'],['python','有 Python 精修'],['both','两版都有']]){
 const count=available.filter(id=>matches(data.takes[id],key)).length
 if(count)kinds.add(new Option(label+' · '+count+' 镜',key))
}
function matches(t,key){return t&&(key==='both'?t.film&&t.python:t[key])}
function chooseTake(n){
 selected.replaceChildren()
 rows.forEach((r,i)=>{if(matches(data.takes[r[0]],kinds.value))selected.add(new Option(index(i)+'　'+r[1]+' · '+r[2],i))})
 if(Array.from(selected.options).some(o=>Number(o.value)===n))selected.value=String(n)
 loadTake()
}
function stopTake(){
 for(const clip of pair.querySelectorAll('video')){clip.pause();clip.removeAttribute('src');clip.load()}
 pair.replaceChildren()
}
function loadTake(){
 stopTake()
 const r=rows[Number(selected.value)],files=data.takes[r[0]]
 by('takePrev').disabled=selected.selectedIndex===0
 by('takeNext').disabled=selected.selectedIndex===selected.options.length-1
 by('takeText').textContent=r[9]||r[12]
 seek.max=r[7]-1;seek.value=0
 const players=[]
 for(const [key,label] of [['film','Blender 彩色'],['python','Python 水墨']]){
  if(!files[key])continue
  const panel=put(pair,'div','')
  put(panel,'small',label+'　·　'+r[5])
  const clip=put(panel,'video','')
  clip.src=files[key];clip.muted=true;clip.playsInline=true;clip.preload='auto'
  players.push(clip)
 }
 const [lead,other]=players
 const frame=()=>Math.min(r[7]-1,Math.floor(lead.currentTime*24+.0001))
 function paint(){
  if(!lead.isConnected)return
  seek.value=frame();by('takeAt').textContent=(frame()+1)+' / '+r[7]+' 帧'
  if(!lead.paused){
   if(other&&!other.seeking&&Math.abs(other.currentTime-lead.currentTime)>1/24)other.currentTime=lead.currentTime
   requestAnimationFrame(paint)
  }
 }
 function play(){for(const clip of players)clip.play().catch(()=>{if(lead.isConnected)by('takePlay').textContent='播放'})}
 function pause(){players.forEach(clip=>clip.pause())}
 lead.onplay=()=>{by('takePlay').textContent='暂停';paint()}
 lead.onpause=()=>{if(lead.isConnected)by('takePlay').textContent='播放'}
 lead.onended=()=>{if(takes.open&&lead.isConnected){for(const clip of players)clip.currentTime=0;play()}}
 by('takePlay').onclick=()=>lead.paused?play():pause()
 seek.oninput=()=>{pause();for(const clip of players)clip.currentTime=Number(seek.value)/24+.001;paint()}
 paint();play()
}
by('watchTakes').hidden=!available.length
by('watchTakes').onclick=()=>{
 v.pause();silence();takes.showModal()
 kinds.value=data.takes[rows[cur][0]]?.film?'film':data.takes[rows[cur][0]]?.python?'python':kinds.options[0].value
 chooseTake(cur)
}
kinds.onchange=()=>chooseTake(Number(selected.value))
selected.onchange=loadTake
by('takePrev').onclick=()=>{selected.selectedIndex--;loadTake()}
by('takeNext').onclick=()=>{selected.selectedIndex++;loadTake()}
by('takeClose').onclick=()=>takes.close()
takes.onclose=stopTake
by('takeWhole').onclick=()=>{takes.close();choose(-1);openShot(Number(selected.value));choose(inkMode)}
list();show(cur,true)
</script></body></html>'''
def build(pk):
 data=plan(pk)
 html=FORMAT.replace('@@DATA@@',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
 page=E/'精剪逐镜审看.html'
 write(page,html)
 print('逐镜',sha(page),len(data['shots']),[u[0]for u in data['clips']],sum(any(v[0]=='对照旧稿'for v in q[14])for q in data['shots']))
if __name__=='__main__':build(sys.argv[1])
