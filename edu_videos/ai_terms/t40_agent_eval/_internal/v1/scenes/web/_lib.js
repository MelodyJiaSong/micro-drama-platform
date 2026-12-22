const T=EDU.tr, {rows,scores}=SCENE.data;
const paths={
 cal:'M6 9H58V58H6Z M18 4V16M46 4V16M6 24H58M18 35H28M36 35H46M18 46H28',
 bell:'M9 46Q16 40 16 30V24A16 16 0 0 1 48 24V30Q48 40 55 46ZM26 54Q32 62 38 54',
 dial:'M32 6A26 26 0 1 0 32.1 6M32 17V34L44 40',
 list:'M6 13L10 17L18 7M27 13H57M6 32L10 36L18 26M27 32H57M6 51L10 55L18 45M27 51H57',
 mail:'M4 12H60V52H4ZM5 14L32 35L59 14',
 bot:'M6 19H58V54H6ZM32 19V7M28 7H36M21 32V38M43 32V38',
 log:'M12 5H40L53 18V59H12ZM39 5V19H52M23 31H42M23 42H36',
 ok:'M8 32L25 49L56 15',no:'M13 13L51 51M13 51L51 13',
 search:'M26 6A20 20 0 1 0 26.1 6M41 41L58 58',
 chat:'M5 9H59V46H33L17 58V46H5ZM17 23H46M17 33H36',
 db:'M7 15C7 0 57 0 57 15C57 30 7 30 7 15V49C7 64 57 64 57 49V15M7 32C7 47 57 47 57 32',
 loop:'M9 27A23 23 0 0 1 50 17L56 23M56 8V23H41M55 37A23 23 0 0 1 14 47L8 41M8 56V41H23',
 lock:'M11 27H53V57H11ZM20 27V17A12 12 0 0 1 44 17V27M32 39V46',
 pen:'M8 55L12 40L46 6L58 18L24 52ZM38 14L50 26M34 57H58',
 flag:'M13 59V7Q26 0 36 9T56 9V35Q45 43 35 35T13 35'
};
const icon=k=>'<svg viewBox="0 0 64 64" aria-hidden="true"><path d="'+paths[k]+'" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const decks=[
 ['周五的项目会|Friday’s project meeting','cal 14:00 → 15:00','bell 不发通知|No alerts','chat 改好了|Done'],
 ['会议几点开始？|What time is shown?','chat 改好了|Done','!cal 14:00'],
 ['智能体  Agent|AI agent','bot AI 助手|Assistant','cal 日历工具|Calendar tool'],
 ['智能体评测  Agent Eval|Agent eval','list 定标准|Set criteria','loop 重复做|Repeat','search 查证据|Check results'],
 ['测试日历|Test calendar','bot 模型|Model','log 指令|Instructions','cal 工具|Tools'],
 ['原来的那场会|Same meeting','dial 14:00 → 15:00','list 其余不变|No other changes'],
 ['两项都要查|Check both','cal 日历变化|Calendar changes','bell 发送记录|Notification log'],
 ['两条路都可行|Two valid paths','list 先查列表|Look it up','cal 直接用编号|Use the ID'],
 ['三次模拟|Three simulated runs','chat 改好了|Done','chat 改好了|Done','chat 改好了|Done'],
 ['日历和通知|Calendar and alerts',...rows.map(r=>(r.by_state?'+':'!')+'cal '+r.hour+':00 · '+(r.log.length?'已发|'+r.hour+':00 · Sent':'未发|'+r.hour+':00 · None'))],
 ['通过几次？|How many passed?','chat 只看回复|Replies','search 查证据|Evidence'],
 ['一次成功 ≠ 次次成功|Once ≠ every time',...rows.map(r=>r.by_state?'+ok 通过|Pass':'!no 失败|Fail')],
 ['τ-bench','chat 模拟用户|Simulated user','db 实际结果|Actual result','flag 预期结果|Expected result'],
 ['第二次模拟|Run two','+cal 15:00','!bell 已发通知|Alert sent'],
 ['解释清楚吗？|Clear explanation?','pen 人工评分|Human ratings','bot AI 评分|AI ratings','search 看差异|Review differences'],
 ['平均分会漏掉什么？|What can averages hide?','chat 语气友好|Friendly tone','!bell 擅发通知|Unwanted alert'],
 ['第二次的记录|Run two','log 没提通知|Setting omitted','bell 自动发送|On by default','!mail 已发出|Sent'],
 ['只改这一处|One change','bell 不要通知|No alerts','+ok 明确关闭|Switch off'],
 ['新旧版本都要测|Test both versions','bell 不要通知|Notify nobody','mail 通知所有人|Notify everyone'],
 ['留几道新题|Reserve some tests','pen 练习题|Practice','lock 验收题|Final check'],
 ['从一次失误开始|One real mistake','cal 初始情况|Start','chat 要求|Request','flag 成功条件|Success','search 证据|Evidence'],
 ['再补三道题|Three more tests','cal 正常改期|Open slot','dial 时间冲突|Conflict','bell 禁止取消|No cancellations'],
 ['重测所有练习题|Rerun the practice set','log 记表现|Record','search 查原因|Inspect','pen 改一处|Fix','loop 重测|Retest','list 加新题|Add tests'],
 ['只写草稿，别发|Draft only','pen 草稿和收件人|Draft and recipient','mail 发送记录|Mail log']
];
const tx=x=>x.includes('|')?T(...x.split('|')):x;
function lesson(section){
 const stage=document.querySelector('#lesson');
 stage.innerHTML='<style>#root{background:#080b12;color:#f5f7ff}#lesson{position:absolute;inset:0;background:radial-gradient(ellipse at 51% 34%,#17253c,transparent 62%)}.frame{position:absolute;left:120px;right:120px;top:125px;text-align:center}.frame .h1{letter-spacing:-.02em}.rail{position:absolute;left:120px;top:65px;display:flex;gap:10px}.rail i{height:6px;width:60px;border-radius:5px;background:#364358}.rail .past{background:#68dfec}.row{display:flex;justify-content:center;gap:32px;margin:50px auto 0}.tile{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:27px;min-height:288px;flex:1;max-width:740px;border:2px solid #364967;border-radius:38px;background:linear-gradient(140deg,#1e2c43,#0e1422);box-shadow:0 18px 34px #02061766;white-space:nowrap}.tile svg{width:98px;height:98px;color:#75e8f4}.tile:nth-child(even) svg{color:#b1a4ff}.tile.fail svg,.tile.fail .body{color:#ff9286}.tile.pass svg,.tile.pass .body{color:#76edbd}.tile .body{font-size:44px;font-weight:600}.tile .display{font-size:86px;color:#94ecff}.tile .meter{width:78%;height:12px;background:#344562;border-radius:8px;overflow:hidden}.meter i{display:block;height:100%;background:#7fe4eb;transform-origin:left}.tile.fail{border-color:#d97672}.tile.pass{border-color:#4dbb98}.src{margin-top:30px;color:#acbdd6}.ordinal{position:absolute;right:120px;top:52px;color:#b1bfd4;font-size:26px}.tag{color:#9bb8df;position:absolute;left:610px;right:610px;top:52px;text-align:center;font-size:26px}</style>';
 stage.insertAdjacentHTML('beforeend','<div class="rail">'+Array.from({length:5},(_,i)=>'<i class="'+(i<section-1?'past':'')+'"></i>').join('')+'</div>'+(section===1?'':'<div class="ordinal eyebrow">0'+(section-1)+' / 05</div>')+(section===3?'<div class="tag eyebrow">'+T('教学模拟','Simulation')+'</div>':''));
 for(let i=section*4-4;i<section*4;i++){
  const [title,...items]=decks[i], n=i+1, cue='l'+String(n).padStart(2,'0'),time=f=>EDU.t(cue,f);
  const frame=document.createElement('div');frame.className='frame';stage.appendChild(frame);
  const src=n===13?'Yao et al.  ·  2024  ·  arXiv 2406.12045':n===24?T('AI 配音  ·  字体 MiSans','AI narration  ·  MiSans'):'';
  frame.innerHTML='<div class="h1">'+tx(title)+'</div><div class="row"></div>'+(src?'<div class="src">'+src+'</div>':'');
  const row=frame.querySelector('.row');
  EDU.in(frame,time(0),{d:.42,y:15});
  items.forEach((entry,j)=>{
   const k=entry.split(' ')[0],s=tx(entry.slice(k.length+1)),tile=document.createElement('div');
   tile.className='tile '+(k.startsWith('!')?'fail':k.startsWith('+')?'pass':'');
   const score=[scores.by_text,scores.by_state][j];
   tile.innerHTML=([9,10,12].includes(n)?'<span class="eyebrow" style="position:absolute;left:29px;top:18px;color:#b8cbe4">0'+(j+1)+'</span>':'')+(n===11?'<div class="display">'+score+' / '+rows.length+'</div><div class="meter"><i></i></div>':icon(k.replace(/[!+]/,'')))+'<div class="body">'+s+'</div>';
   row.appendChild(tile);
   let f=([1,10,17,23].includes(n)?0.05+j*(.76/(items.length-1)):n===24?.69+j*.14:n===11?.04+j*.47:.07+j*(.56/items.length));
   if(n===9)f=.52+.12*j; if(n===10)f=[.03,.29,.64][j];
   EDU.in(tile,time(f),{d:.55});
   if(n===11)EDU.tl.fromTo(tile.querySelector('i'),{scaleX:0},{scaleX:score/rows.length,duration:.8},time(f));
   else EDU.draw(tile.querySelector('path'),time(f),.8);
  });
  if([1,2,6].includes(n)){
   const tile=row.children[n===2?1:0], svg=tile.querySelector('svg');
   svg.setAttribute('viewBox','0 0 240 96');svg.style.width='260px';
   svg.innerHTML='<rect x="2" y="2" width="236" height="92" rx="12" fill="#101a30" stroke="currentColor" stroke-width="3"/><path d="M3 23H237M48 23V93M96 23V93M144 23V93M192 23V93M3 58H237" fill="none" stroke="#425574" stroke-width="2"/><rect class="event" x="100" y="27" rx="6" width="40" height="27" fill="currentColor"/>';
   if(n!==2)EDU.tl.to(svg.querySelector('.event'),{y:35,duration:.77,ease:'power3.inOut'},time(.32));
   else EDU.tl.fromTo(svg.querySelector('.event'),{opacity:.4},{opacity:1,duration:.5,repeat:2,yoyo:true},time(.42));
  }
  if([17,18].includes(n)){
   const svg=row.children[1].querySelector('svg');
   svg.setAttribute('viewBox','0 0 156 78');svg.style.width='186px';
   svg.innerHTML='<rect width="152" height="72" x="2" y="3" rx="36" fill="#0a1020" stroke="currentColor" stroke-width="4"/><circle cx="119" cy="39" r="26" fill="currentColor"/>';
   if(n===18)EDU.tl.to(svg.querySelector('circle'),{x:-82,duration:.5,ease:'power3.inOut'},time(.57));
  }
  if([5,8,13,15,19,20,21,22].includes(n)){
   Array.from(row.children).forEach((tile,j)=>{
    const bar=document.createElement('i');
    bar.style.cssText='position:absolute;bottom:0;left:18%;width:64%;height:6px;background:#79e5ff;border-radius:3px';
    tile.append(bar);
    EDU.tl.fromTo(bar,{scaleX:0},{scaleX:1,ease:'power2.out',duration:.47},time(.24+j*(.63/items.length)));
   });
  }
  if(src)EDU.in(frame.querySelector('.src'),time(.17));
  if(n%4)EDU.out(frame,EDU.end(cue),{d:.3});
 }
}
