"""Build the offline viewer using only the two local MP4s. No external resources needed."""
from pathlib import Path
import os,json,hashlib
here=Path(__file__).resolve().parent
main=here.parent
other=main.with_name(main.name+'_top')
a,b=[json.loads((folder/'preview.json').read_text(encoding='utf8')) for folder in (main,other)]
assert a['duration']==b['duration']==43 and [i['t'] for i in a['items']]==[i['t'] for i in b['items']]
sources=[]
for data,folder in [(a,main),(b,other)]:
    p=folder/Path(data['video']).name
    assert hashlib.sha256(p.read_bytes()).hexdigest()==data['sha256']
    sources.append(Path(os.path.relpath(p,main)).as_posix())
cues=[[round(i['t']*60),i['title'].split(' · ',1)[-1],i['note']] for i in a['items']]
chapters=[[round(i['t']*60),i['title']] for i in a['chapters']]
html="""<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark"><title>林道遇袭　·　动作复看</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#131313;color:#f3f3f3;font:14px/1.5 'Microsoft YaHei UI','PingFang SC',sans-serif}button,input{color:inherit;font:inherit;cursor:pointer}button{border:0;background:none;padding:8px 12px;white-space:nowrap;border-radius:6px;color:#c1c1c1;transition:background .12s}button:hover{background:#323232;color:white}button[aria-pressed=true],#play{background:#f0f0ed;color:#161616;font-weight:600}button:focus-visible{outline:2px solid white;outline-offset:2px}
main{width:min(1500px,calc(100% - 64px),calc((100dvh - 266px)*2 + 282px));min-width:min(930px,calc(100% - 32px));margin:0 auto}
header,.group,.HUD,footer,.line,.box,.action{display:flex;align-items:center;gap:8px}header{justify-content:space-between;height:79px}header b{font-size:22px;letter-spacing:.08em}header small{margin-left:10px;letter-spacing:.04em;color:#999}.mark{width:30px;height:30px;margin-right:5px}small{font-size:12px;color:#aaa}.num,time{font:13px/1.4 Consolas,monospace;font-variant-numeric:tabular-nums}nav,.box{color:#a8a8a8;border:1px solid #393939;border-radius:9px;background:#1b1b1b;padding:3px;gap:0}nav button{padding:6px 14px}.layout{display:grid;grid-template-columns:minmax(0,1fr) 250px;gap:24px}.panel{position:relative;min-width:0}.screen{aspect-ratio:2;background:#111;overflow:hidden;position:relative;border-radius:9px;cursor:pointer}
video{width:100%;height:100%;object-fit:contain;display:block;position:absolute;inset:0}video[hidden]{display:none}.screen:fullscreen{border-radius:0;background:#080808;display:grid;place-items:center}.screen:fullscreen video{width:100%;height:100%;inset:0}
.HUD{justify-content:space-between;flex-wrap:wrap;gap:9px;margin-top:5px}.HUD button{padding:7px 11px}.centered{display:flex;align-items:center;justify-content:center}svg{width:17px;height:17px;display:block}#play{padding:10px 17px}#next,#prev,#full{background:#272727;padding:10px}#current{font-size:16px}#counter{padding-left:7px;line-height:1.3}#counter .sub{font-size:11px;letter-spacing:.03em;color:#acacac}#rate button{font:14px Consolas,monospace;padding:7px 12px}.scrub{display:flex;align-items:center;position:relative;height:37px;isolation:isolate}
input[type=range]{appearance:none;width:100%;background:#555;height:5px;margin:0;border-radius:3px;accent-color:white;position:relative}
input[type=range]::-webkit-slider-thumb{appearance:none;width:13px;height:13px;border-radius:10px;background:#fafafa;box-shadow:0 0 2px #444}#mark{position:absolute;top:9px;left:0;right:0;pointer-events:none}#mark i{height:4px;width:1px;background:#6d6d6d;display:block;position:absolute}.action{margin-top:20px;align-items:flex-start;padding-top:17px;border-top:1px solid #343434;gap:11px}h2{font-size:17px;margin:0;font-weight:600}p{margin:5px 0 0;color:#bbb;line-height:1.62}#ix{border:1px solid #565656;border-radius:5px;color:#ddd;padding:3px 7px}.action #loop{margin-left:auto;border:1px solid #444}aside{position:relative;min-height:0}.rail{position:absolute;inset:0;display:flex;flex-direction:column;gap:8px}.line{justify-content:space-between;padding:0 8px 7px 10px;border-bottom:1px solid #373737}.line span{font-weight:600;font-size:15px}#list{overflow:auto;scrollbar-width:thin;scrollbar-color:#444 transparent;scroll-behavior:smooth;flex:1;padding-right:6px}#list button{display:grid;grid-template-columns:29px auto 56px;text-align:left;padding:9px 10px;width:100%;align-items:center;color:#ccc}#list time{font-size:12px;text-align:right;color:#999}#list .num{font-size:12px;color:#888}#list button[aria-current=true]{background:#eaeaea;color:#151515;font-weight:600}#list button[aria-current=true] :is(time,.num){color:#555}#list h3{font-weight:400;font-size:12px;margin:13px 9px 6px;letter-spacing:.09em;color:#909090}#list h3:first-child{margin-top:5px}
footer{flex-wrap:wrap;gap:18px;color:#919191;font-size:12px;padding:22px 0 19px}kbd{color:#bbb;font:12px Consolas,monospace;border-radius:4px;border:1px solid #434343;padding:2px 5px;margin-right:4px}#fail{padding:16px;line-height:2}
@media(max-width:960px){main{width:calc(100% - 30px)}.layout{grid-template-columns:100%}.rail{position:relative}#list{max-height:314px}header{height:65px}header small,footer{display:none}header b{font-size:18px}.HUD button{padding:7px 10px}nav button{padding:5px 10px}#rate button{padding:7px 9px}.action{margin-top:13px}.layout{gap:18px}.mark{display:none}}
@media(max-width:525px){#prev,#next,#full,#play{padding:8px}#rate button{font-size:12px;padding:6px}#current{font-size:13px}.HUD,.group{gap:4px}#counter{padding-left:3px}#counter .sub{font-size:10px}.action{display:grid;grid-template-columns:1fr auto}#ix{display:none}#loop{padding:6px}.HUD{gap:2px}nav button{font-size:13px}#rate{border:0;padding:1px}.action p{font-size:13px}}
</style>
<main>
<header><div class="group"><svg class="mark" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M2 29 10 21M5 16 16 27M9 20 25 3 29 3 29 7 12 23M11 21 25 7"/></svg><b>林道遇袭</b><small>白模动作复看　/　43 秒　/　60 fps　/　无声</small></div><nav aria-label="选择机位" class="group"><button id="a" aria-pressed="true">侧面跟拍</button><button id="b" aria-pressed="false">俯看走位</button></nav></header>
<div class="layout">
<section class="panel">
<div id="screen" class="screen"><video muted playsinline preload="auto" src="%%A%%" aria-label="侧面"></video><video hidden muted playsinline preload="auto" src="%%B%%" aria-label="俯看"></video></div>
<div id="fail" hidden>视频没有加载成功。请保留两个机位的 MP4 和原来的目录结构。</div>
<div class="scrub"><input id="bar" type="range" aria-label="定位到帧" min="0" max="2579" value="0" step="1"><span id="mark"></span></div>
<div class="HUD">
<div class="group"><button id="play" title="播放或暂停 · 空格" aria-label="播放"><svg viewBox="0 0 20 20"><path fill="currentColor" d="M4 2L18 10 4 18Z"/></svg></button>
<button id="prev" title="上一帧 · ←" aria-label="上一帧"><svg viewBox="0 0 20 20" fill="currentColor"><path d="M3 3H5V17H3ZM17 3 7 10 17 17Z"/></svg></button>
<button id="next" title="下一帧 · →" aria-label="下一帧"><svg viewBox="0 0 20 20" fill="currentColor"><path d="M15 3H17V17H15ZM3 3 13 10 3 17Z"/></svg></button>
<div class="num" id="counter"><div id="current">00.000 s</div><div class="sub">F <span id="frame">0001</span> / 2580</div></div></div>
<div class="group"><div class="box" id="rate" role="group" aria-label="播放速度"><button data-r=".25" aria-pressed="false">0.25×</button><button data-r=".5" aria-pressed="false">0.5×</button><button data-r="1" aria-pressed="true">1×</button></div>
<button id="full" aria-label="全屏" title="全屏 · F"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 7V2H7M13 2H18V7M18 13V18H13M7 18H2V13"/></svg></button></div>
</div>
<div class="action"><span class="num" id="ix">01</span><div><h2 id="name"></h2><p id="note"></p></div><button aria-pressed="false" id="loop">循环这招</button></div>
</section>
<aside><div class="rail"><div class="line"><span>动作节点</span><small>34 段 · 点击跳转</small></div><div id="list"></div></div></aside>
</div>
<footer><span><kbd>空格</kbd>播放 / 暂停</span><span><kbd>←</kbd><kbd>→</kbd>逐帧</span><span><kbd>Shift</kbd>+ <kbd>←</kbd><kbd>→</kbd>换招</span><span><kbd>A</kbd>切换机位</span><span><kbd>L</kbd>循环这招</span><span><kbd>F</kbd>全屏</span></footer>
</main>
<script>
const cues=%%CUES%%,chap=%%CHAP%%;
const $=s=>document.getElementById(s),vids=Array.from(document.querySelectorAll('video')),list=$('list'),bar=$('bar'),fps=60,frames=2580, bound=f=>Math.max(0,Math.min(f,frames-1)), digits=(n,p=2)=>(''+n).padStart(p,'0');
let v=vids[0], idx=-1, frame=0, speed=1, loop=-1, following=true, playing=false, drag=false, resume=false, token=0;
const tickTime=f=>(f/fps).toFixed(3).padStart(6,'0');
const show=(node,value)=>node.setAttribute('aria-pressed',String(value));
const steps=cues.map(([f,title,note],i)=>{
 const ch=chap.find(([n])=>n===f);
 if(ch){let h=document.createElement('h3');h.textContent=ch[1];list.append(h)}
 let b=document.createElement('button');
 b.innerHTML='<span class="num">'+digits(i+1)+'</span><span>'+title+'</span><time>'+(f/60).toFixed(2)+'</time>';
 b.onclick=()=>jump(i);
 b.title=note;list.append(b);
 if(i){let m=document.createElement('i');m.style.left=f/frames*100+'%';$('mark').append(m)}
 return b
});
function select(f,move=true){
 frame=bound(Math.round(f));let i=cues.findLastIndex(c=>c[0]<=frame);
 bar.value=String(frame);bar.style.background='linear-gradient(to right,#f5f5f5 0% '+100*frame/(frames-1)+'%,#505050 '+100*frame/(frames-1)+'% 100%)';
 $('frame').textContent=digits(frame+1,4);$('current').textContent=tickTime(frame)+' s';
 if(i===idx)return;
 if(idx!==-1)steps[idx].removeAttribute('aria-current');idx=i;
 $('ix').textContent=digits(i+1);$('name').textContent=cues[i][1];$('note').textContent=cues[i][2];steps[i].setAttribute('aria-current','true');
 if(move&&following){let b=steps[i],top=b.getBoundingClientRect().top-list.getBoundingClientRect().top;
 if(top<0||top+b.offsetHeight>list.clientHeight)list.scrollTop+=top-list.clientHeight*.37}
}
function state(want){
 playing=want;
 $('play').querySelector('path').setAttribute('d',want?'M4 3H8V17H4ZM12 3H16V17H12Z':'M4 2L18 10 4 18Z');
 $('play').setAttribute('aria-label',want?'暂停':'播放');
 if(want){if(v.ended||frame===frames-1)seek(loop<0?0:cues[loop][0]);let n=token;
 v.playbackRate=speed;v.play().catch(e=>{if(e.name!=='AbortError'&&n===token)state(false)})}else {v.pause();if(!v.ended&&!v.seeking&&v.readyState>1&&Math.floor(v.currentTime*fps)!==frame)v.currentTime=(frame+.05)/fps}
}
function seek(f){
 f=bound(f);select(f);v.currentTime=(f+.05)/fps;
}
function step(delta){state(false);loopOff();seek(frame+delta)}
function jump(i){
 i=Math.max(0,Math.min(cues.length-1,i));
 if(loop>=0)loop=i;seek(cues[i][0]);
}
function angle(j){
 if(v===vids[j])return;let prior=v,should=playing,n=++token;
 prior.pause();v=vids[j];v.pause();
 v.currentTime=(frame+.05)/fps;v.playbackRate=speed;
 show($('a'),j===0);show($('b'),j===1);
 function swap(){
  if(n!==token)return;
  vids.forEach(x=>x.hidden=x!==v);
  if(playing&&should)state(true);
 }
 if(!v.seeking&&v.readyState>1)swap();else v.addEventListener('seeked',swap,{once:true});
}
function loopOff(){loop=-1;show($('loop'),false);$('loop').textContent='循环这招'}
function toggleLoop(){
 if(loop!==-1){loopOff();return}
 loop=idx;show($('loop'),true);$('loop').textContent='取消循环';seek(cues[loop][0]);state(true)
}
function update(x,f){
 if(x!==v||v.seeking||drag||!playing)return;
 if(loop>=0&&f>=(cues[loop+1]?.[0]||frames)-1){select(f);seek(cues[loop][0]);return}
 select(f)
}
function full(){if(document.fullscreenElement)document.exitFullscreen();else $('screen').requestFullscreen()}
for(let x of vids){
 x.addEventListener('ended',()=>{if(v===x){if(loop>=0){seek(cues[loop][0]);state(true)}else{select(frames-1);state(false)}}});
 x.addEventListener('error',()=>$('fail').hidden=false);
 if(x.requestVideoFrameCallback){
  function cb(t,meta){update(x,Math.round(meta.mediaTime*fps));x.requestVideoFrameCallback(cb)}
  x.requestVideoFrameCallback(cb);
 }else x.ontimeupdate=()=>update(x,Math.floor(x.currentTime*fps))
}
$('play').onclick=$('screen').onclick=()=>state(!playing);
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
$('a').onclick=()=>angle(0);$('b').onclick=()=>angle(1);
$('loop').onclick=toggleLoop;$('full').onclick=full;
list.onmouseenter=()=>following=false;list.onmouseleave=()=>following=true;
document.querySelectorAll('[data-r]').forEach(b=>b.onclick=()=>{
 speed=+b.dataset.r;vids.forEach(x=>x.playbackRate=speed);
 document.querySelectorAll('[data-r]').forEach(c=>show(c,c===b))
});
bar.onpointerdown=()=>{drag=true;resume=playing;state(false)};
bar.oninput=()=>{loopOff();seek(+bar.value)};
window.addEventListener('pointerup',()=>{if(drag){drag=false;if(resume)state(true)}});
window.addEventListener('pointercancel',()=>drag=false);
window.addEventListener('resize',()=>{let i=idx;if(i>=0){steps[i].removeAttribute('aria-current');idx=-1;select(frame)}});
window.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.altKey||e.metaKey)return;
 let k=e.key.toLowerCase();if([' ','arrowleft','arrowright','a','f','l'].includes(k))e.preventDefault();else return;
 if(k===' ')state(!playing);
 else if(k==='a')angle(v===vids[0]?1:0);
 else if(k==='l')toggleLoop();
 else if(k==='f')full();
 else{let d=k==='arrowleft'?-1:1;if(e.shiftKey)jump(idx+d);else step(d)}
});
select(0);state(true);
</script>
</html>"""
out=html.replace('%%A%%',sources[0]).replace('%%B%%',sources[1]).replace('%%CUES%%',json.dumps(cues,ensure_ascii=False)).replace('%%CHAP%%',json.dumps(chapters,ensure_ascii=False))
(main/'review.html').write_text(out,encoding='utf8')
print((main/'review.html').as_uri())

def offline_zip():
    """Distribute both angles beside the player, so it works without the workspace."""
    from zipfile import ZipFile,ZIP_STORED
    dest=here/a['editVersion']/('duel_review_'+a['editVersion']+'.zip')
    compact=out.replace(sources[0],'side.mp4').replace(sources[1],'top.mp4')
    part=dest.with_suffix('.pending')
    with ZipFile(part,'w',compression=ZIP_STORED) as z:
        z.writestr('review.html',compact)
        for relative,name in zip(sources,['side.mp4','top.mp4']):
            z.write(main/relative,name)
    with ZipFile(part) as z:
        assert z.testzip() is None
        assert hashlib.sha256(z.read('side.mp4')).hexdigest()==a['sha256'] and hashlib.sha256(z.read('top.mp4')).hexdigest()==b['sha256']
    part.replace(dest)
    print('http://127.0.0.1:8766/api/media?path='+dest.relative_to(next(p for p in main.parents if (p/'ai_videos').is_dir())).as_posix())
if __name__=='__main__':offline_zip()
