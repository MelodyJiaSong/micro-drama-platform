'use strict';
const $=id=>document.getElementById(id);
const manifest='ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/reconciliation/navigation/gallery.json';
let sets, set, cam, direction=0, gallery=[], cursor=0;
const partNames={
 arrays_hero6:'第6尊守阵像',
 arrays_hero5:'第5尊守阵像',
 arrays_hero4:'第4尊守阵像',
 arrays_hero3:'第3尊守阵像',
 arrays_hero2:'第2尊守阵像',
 arrays_hero1:'第1尊守阵像',
 arrays_trigger:'踏板接缝',
 arrays_ferry:'赭叶边缘',
 arrays_start206:'存档 206 · 等角对照',
 arrays_upper206:'存档 206 · 叶路与短桩俯视',
 arrays_feet:'像脚与方石',
 arrays_face:'守阵像面部',
 course_step:'桥面踏步',
 course_pier:'桥基',
 course_pair:'桥南双像',
 course_letters:'石额阴文',
 course_arrival:'读字落点',
 course_grace:'造像近景',
 course_fork:'林径分岔',
 course_bark:'大桩树皮',
 course_root:'小桩与老根',course_portal:'石门洞口',course_gate_copper:'宫门东立像',course_gate_west:'宫门西立像',forecourt_high:'门前高位',shrine_whole:'殿宇全貌',shrine_open:'殿内全景',course_hall:'殿堂轴线',course_relic:'石座木匣',course_relic_side:'木匣侧面',course_bronze:'铜器',course_claw:'器足',course_shrine:'神龛',course_hand:'造像手势',course_cloth:'红毯与墙脚',course_pool:'池沿',course_pool_step:'池阶',course_vow:'床榻',vow_through:'内室视线',vow_lamp:'灯下',course_pill:'药室陈设',course_tomb:'碑与冢',wedding_candle:'喜烛',wedding_linen:'寝具',mounds_plan:'墓位俯视',cut_medicine:'取药',cut_enter:'入室',cut_outward:'向外',arrays_all:'全阵',arrays_cross:'踏板与叶路',arrays_west:'阵西',arrays_east:'阵东',arrays_cut:'洞天出口',arrays_inscription:'刻字',arrays_up:'升桩'};
const ways={front:'正向',side:'侧向',reverse:'反向',plan:'俯视',wide:'广角',top:'俯视',north:'北面'};
function caption(key) {
 const prefix={'+':'站位','-':'卧位','~':'倒地试位'}[key[0]];
 return prefix?prefix+' · '+(partNames[key.slice(1)]||ways[key.split('_').pop()]||key.slice(1)):(partNames[key]||key);
}
function imgUrl(rec){return '/api/media?'+new URLSearchParams({path:rec.path,v:rec.sha256})}
function warn(text){$('status').hidden=false;$('status').textContent=text}
function tile(parent,ref,title) {
 const i=gallery.length;
 gallery.push({ref,title});
 const b=document.createElement('button'), img=document.createElement('img');
 b.className='plate';b.type='button';b.dataset.sha=ref.sha256;b.setAttribute('aria-label','放大'+title);
 img.alt=title;img.decoding='async';
 img.onerror=()=>{if(img.isConnected)warn(title+' 暂时无法加载，请刷新后重试。')};
 if(parent===$('extras'))img.loading='lazy';
 img.src=imgUrl(ref);
 const cap=document.createElement('div'),txt=document.createElement('strong'),lab=document.createElement('small');
 cap.className='cap';txt.textContent=title;lab.className='data';
 lab.textContent=(ref.lens?ref.lens+' mm　':'')+ref.sha256.slice(0,10);
 cap.append(txt,lab);b.append(img,cap);b.onclick=()=>show(i);parent.append(b);
}
function show(i) {
 cursor=(i+gallery.length)%gallery.length;
 const {ref,title}=gallery[cursor];
 $('size').classList.remove('full');$('scale').textContent='原始尺寸';
 $('caption').textContent=title+'　'+(cursor+1)+' / '+gallery.length;
 $('big').alt=title;$('big').src=imgUrl(ref);
 $('meta').textContent=(ref.eye?'机位 ['+ref.eye.join(', ')+'] m　':'')+'SHA256 '+ref.sha256;
 if(!$('zoom').open)$('zoom').showModal();
}
$('next').onclick=()=>show(cursor+1);$('prev').onclick=()=>show(cursor-1);
$('close').onclick=()=>$('zoom').close();
$('scale').onclick=()=>{$('scale').textContent=$('size').classList.toggle('full')?'适合窗口':'原始尺寸'};
$('zoom').onkeydown=e=>{
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();show(cursor+(e.key==='ArrowLeft'?-1:1))}
};
function showPair(i) {
 direction=i;gallery=[];
 [...$('directions').children].forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
 const v=cam.pairs[i];$('pair').replaceChildren();$('extras').replaceChildren();
 tile($('pair'),v.photo,'定装原图 · '+v.label);tile($('pair'),v.render,'工程实渲 · '+v.label);
 for(const ref of cam.details)tile($('extras'),ref,caption(ref.key));
}
function updateCamera(){
 cam=set.cameras[$('cams').selectedIndex];$('camera').href=cam.url;
 $('take').textContent='第 '+cam.chapter+' 章　·　存档 '+cam.before+'　·　'+cam.details.length+' 张';
 $('directions').replaceChildren();
 cam.pairs.forEach((pair,i)=>{const b=document.createElement('button');b.textContent=pair.label;b.onclick=()=>showPair(i);$('directions').append(b)});
 showPair(direction);
}
function updateSet(){
 set=sets[$('sets').selectedIndex];$('instance').href=set.url;
 $('revision').textContent=set.version+'　·　工程 '+set.sha.slice(0,12);
 $('cams').replaceChildren(...set.cameras.map(c=>new Option(c.name.startsWith(c.room)?c.name:c.room+' · '+c.name,c.id)));
 updateCamera();
}
$('sets').onchange=updateSet;$('cams').onchange=updateCamera;
async function load(){
 const result=await fetch('/api/file?path='+encodeURIComponent(manifest),{cache:'no-store'});
 if(!result.ok)throw new Error('HTTP '+result.status);
 const data=JSON.parse((await result.json()).content);sets=data.groups;
 const cards=sets.flatMap(it=>it.cameras);
 if(sets.length!==13||cards.length!==42||cards.some(c=>c.pairs.length!==5))throw new Error('勘景清单不完整');
 $('sets').replaceChildren(...sets.map(it=>new Option(it.site+' · '+it.state,it.id)));
 $('count').textContent=sets.length+' 个状态工程　/　'+cards.length+' 组机位　/　'+cards.length*5+' 组同向对照　　更新于 '+data.updated;
 updateSet();$('desk').hidden=false;$('links').hidden=false;
}
load().catch(err=>{$('count').textContent='清单暂时无法显示';warn('读取勘景清单失败。请刷新后重试。 '+err.message)});
