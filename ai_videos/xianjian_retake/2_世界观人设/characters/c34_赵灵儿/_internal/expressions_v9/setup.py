from pathlib import Path
folder=Path(__file__).resolve().parent
src=folder.parent/'expressions_v8'
def read(n):return (src/n).read_text(encoding='utf8')
def write(n,s):(folder/n).write_text(s,encoding='utf8')
write('publish.py',read('publish.py').replace('41,51','51,61').replace('linger4','linger5'))
write('savepick.py',read('savepick.py').replace('第四轮','第五轮').replace("'base37.png','base39.png'","'base43.png','base45.png','base48.png'"))
html=read('gallery.html').split('</style>')[0].replace('蓝白定妆','三款衍生试镜')+"""
#wall article{order:0!important}article[hidden]{display:none}.comparebase{font-size:12px;padding:1px 5px;margin-left:6px;border:0;color:#416261;text-decoration:underline}
#scenes button[aria-pressed=true]{color:white;background:#224777}
#wall.filtered{grid-template-columns:repeat(4,minmax(0,1fr))}
#wall article.base .frame{outline:2px solid #ae9563;outline-offset:2px}
#wall article.base .desc{color:#855c19}
@media(max-width:1050px){#wall.filtered{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:700px){#wall.filtered{grid-template-columns:repeat(2,minmax(0,1fr))}body.four #wall{grid-template-columns:1fr}.comparebase{margin:2px 0 0 0;display:block;padding:0}#wall article figcaption{gap:2px}.bar{position:static}}
</style>
<main>
<header><div><small>仙剑奇侠传　／　选角手记　　ZL51 — ZL60</small><h1>赵灵儿 · 三款衍生试镜</h1><p>从 ZL43、ZL45、ZL48 各延伸三款，最后一款融合三张参考。</p></div><aside><a class="box" href="faces.jpg" target="_blank">十张正脸 ↗</a><a class="box" href="lineup.jpg" target="_blank">四十格总览 ↗</a><a class="box" href="linger.zip" download>下载十张原图 ↓</a></aside></header>
<div class="bar"><nav id="modes"></nav><aside><span id="picked"></span><button id="compare" disabled>并排看两款</button><button id="clear" hidden>清空</button></aside></div>
<nav id="scenes"><span>按底图查看</span></nav>
<div id="wall"></div>
<footer>点图可放大四格，点「对比」任选两款并排看。原图保留上轮的场景和动作。新图从左上到右下依次为正脸、惊喜、偷笑和大笑。</footer>
</main>
<dialog id="light"><nav><b id="caption"></b><aside><button id="back">上一款</button><button id="next">下一款</button><button id="close">关闭 ×</button></aside></nav><div id="stage"></div></dialog>
<script>
const $=s=>document.querySelector(s),titles=NAMES,desc=DESCRIPTIONS,wall=$('#wall'),dialog=$('#light'),stage=$('#stage'),picked=new Set();
const base=[43,45,48],old={43:'夜阑',45:'春信',48:'星河'},all=titles.map((_,i)=>51+i),groups=[0,...base,60],q=new URLSearchParams(location.search);
let focus=51,shown=all,group=0;
const source=i=>base[Math.floor((i-51)/3)],path=i=>(old[i]?'base':'ZL')+i+'.png',title=i=>'ZL'+i+'　'+(old[i]||titles[i-51]);
function mode(k){
 document.body.classList.toggle('four',k===4);
 document.body.style.setProperty('--x',k%2?'-100%':'0%');
 document.body.style.setProperty('--y',k>1?'-100%':'0%');
 document.querySelectorAll('#modes button').forEach((b,i)=>b.setAttribute('aria-pressed',i===k));
}
function selection(){
 document.querySelectorAll('figcaption button').forEach(b=>{let i=+b.dataset.i;b.setAttribute('aria-pressed',picked.has(i));b.textContent=picked.has(i)?'已选':'对比';b.disabled=picked.size===2&&!picked.has(i)});
 $('#compare').disabled=picked.size!==2;$('#clear').hidden=!picked.size;$('#picked').textContent=[...picked].map(i=>'ZL'+i).join(' / ');
}
function pop(indices){
 stage.replaceChildren();stage.classList.toggle('pair',indices.length>1);
 focus=indices[0];$('#back').hidden=$('#next').hidden=indices.length>1;
 $('#caption').textContent=indices.map(title).join('　·　');
 indices.forEach(i=>{const f=document.createElement('figure');
 f.innerHTML='<a href="'+path(i)+'" target="_blank"><img src="'+path(i)+'" alt="查看原图">'+title(i)+' ↗</a>';stage.append(f)});
 if(!dialog.open)dialog.showModal();
}
function show(g){
 group=g;shown=g===0?all:g===60?[...base,60]:[g,...all.filter(i=>source(i)===g)];
 document.querySelectorAll('#scenes button').forEach((b,i)=>b.setAttribute('aria-pressed',groups[i]===g));
 wall.classList.toggle('filtered',g!==0);
 wall.querySelectorAll('article').forEach(a=>a.hidden=!shown.includes(+a.dataset.i));
 picked.clear();selection();
 const u=new URL(location.href);u.searchParams.delete('pair');if(g)u.searchParams.set('base',g);else u.searchParams.delete('base');
 if(location.protocol.startsWith('http'))history.replaceState(null,'',u);
}
['正脸','惊喜','偷笑','大笑','完整四格'].forEach((v,i)=>{let b=document.createElement('button');b.textContent=v;b.onclick=()=>mode(i);$('#modes').append(b)});
groups.forEach(g=>{let b=document.createElement('button');b.textContent=g===0?'十款':g===60?'融合款':'ZL'+g;b.onclick=()=>show(g);$('#scenes').append(b)});
[...base,...all].forEach(i=>{
 let a=document.createElement('article');a.dataset.i=i;if(old[i])a.className='base';
 a.innerHTML='<figure><a class="frame" href="'+path(i)+'"><img src="'+path(i)+'" alt="'+title(i)+'"></a><figcaption><b><em>ZL'+i+'</em>'+(old[i]||titles[i-51])+'</b><button data-i="'+i+'">对比</button></figcaption></figure>';
 const label=document.createElement('div');label.className='desc';label.textContent=old[i]?'上轮原图':i===60?'43 + 45 + 48':'ZL'+desc[i-51];a.append(label);
 if(!old[i]){const b=document.createElement('button');b.className='comparebase';b.textContent=i===60?'看三张底图':'与底图对照';b.onclick=()=>i===60?show(60):pop([source(i),i]);label.append(b)}
 a.querySelector('a').onclick=e=>{e.preventDefault();pop([i])};
 a.querySelector('figcaption button').onclick=()=>{if(picked.has(i))picked.delete(i);else picked.add(i);selection()};wall.append(a);
});
$('#close').onclick=()=>dialog.close();function jump(step){pop([shown[(shown.indexOf(focus)+step+shown.length)%shown.length]])}
$('#back').onclick=()=>jump(-1);$('#next').onclick=()=>jump(1);
$('#compare').onclick=()=>pop([...picked]);$('#clear').onclick=()=>{picked.clear();selection()};
dialog.addEventListener('keydown',e=>{if(!$('#back').hidden){if(e.key==='ArrowLeft')$('#back').click();if(e.key==='ArrowRight')$('#next').click()}});
mode(Math.max(0,Math.min(4,Number(q.get('view'))||0)));
show(groups.includes(+q.get('base'))?+q.get('base'):0);
const pair=(q.get('pair')||'').split(',').map(Number).filter(i=>[...all,...base].includes(i));
if(pair.length===2&&pair[0]!==pair[1])pop(pair);
</script></html>"""
write('gallery.html',html)

