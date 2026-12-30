const T=EDU.tr, {records,grades,scores,matrix}=SCENE.data;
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
 ['为什么没过？|Why did it fail?', '+cal 接口成功|API success','+db 库中 15:00|Database · 15:00','!no 测试失败|Test failed'],
 ['别通知任何人|No notifications','cal 14:00 → 15:00','!bell 已发给 A、B|Sent to A and B'],
 ['智能体  Agent|AI agent','bot 选工具|Pick a tool','log 填参数|Set arguments','cal 调接口|Call the API'],
 ['智能体评测  Agent Eval|Agent eval','flag 定条件|Define success','loop 重复跑|Repeat','search 逐次验收|Grade each run'],
 ['每轮重置|Reset each run','db 日历快照|Calendar snapshot','log 空日志|Empty log'],
 ['核对整个日历|Compare the whole calendar','cal ID 17 → 15:00','db after == expected'],
 ['检查副作用|Check side effects','mail 发送记录|Send log','log sent == []'],
 ['两条路都可行|Two valid paths','list 先查列表|Look up first','cal 直接修改|Update directly'],
 ['先测打分程序|Test the grader', ...records.map(r=>'chat '+(r.reply==='Done'?'改好了|Done':r.reply))],
 ['时间与通知|Time and alerts',...records.map((r,i)=>(grades[i].passed?'+':'!')+'cal '+r.after[17].hour+':00 · '+(r.sent.length?'已发|'+r.after[17].hour+':00 · Sent':'未发|'+r.after[17].hour+':00 · None'))],
 ['同一批记录|Calendar and log checks','chat 回复|Reply','cal 日历|Calendar','search 日历和日志|Both'],
 ['成功一次就够吗？|Is one success enough?','loop 同题重跑|Repeat the task','log 比较结果|Compare outcomes'],
 ['τ-bench','chat 模拟用户|Simulated user','db 实际结果|Actual state','flag 预期结果|Expected state'],
 ['执行轨迹  Trace|Execution trace','chat 用户请求|Request','log 工具调用|Tool call','db 返回结果|Response'],
 ['第 2 次运行|Run 02','cal id=17, hour=15','!bell 未传 notify|notify omitted'],
 ['换个假设|What if?','log notify=False','!bell 仍然发出|Still sent','search 单独测工具|Test the tool'],
 ['一律不发|Force alerts off','log notify=False','+ok 不通知这题通过|No-alert test passes'],
 ['各过一道|Both pass 1 of 2'],
 ['按要求传参，两题都过|User choice passes both tests'],
 ['测完整链路|Test the whole agent','bot 模型决策|Let the model choose','loop 新旧版重跑|Rerun both','search 逐题比较|Compare by task'],
 ['一条脱敏记录|Anonymize one failed run','db 初始状态|Initial state','chat 需求|Request','flag 断言|Assertions'],
 ['分开评分|Separate checks','!bell 误发次数|Unwanted alerts','pen 清晰度 · 人机对照|Clarity · Human vs AI ratings'],
 ['何时测试？|When to test','loop 每次改动 · 跑回归|Every change · Regression tests','lock 上线前 · 测预留题|Before release · Held-out tasks'],
 ['只写草稿，别发|Draft only','pen 草稿和收件人|Draft and recipient','mail 发送记录|Send log']
];
const tx=x=>x.includes('|')?T(...x.split('|')):x;
function lesson(section){
 const stage=document.querySelector('#lesson');
 stage.innerHTML='<style>#root{background:#080b12;color:#f5f7ff}#lesson{position:absolute;inset:0;background:radial-gradient(ellipse at 51% 34%,#17253c,transparent 62%)}.frame{position:absolute;left:120px;right:120px;top:125px;text-align:center}.frame .h1{letter-spacing:-.02em}.rail{position:absolute;left:120px;top:65px;display:flex;gap:10px}.rail i{height:6px;width:60px;border-radius:5px;background:#364358}.rail .past{background:#68dfec}.row{display:flex;justify-content:center;gap:32px;margin:50px auto 0}.tile{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:27px;min-height:288px;flex:1;max-width:740px;border:2px solid #364967;border-radius:38px;background:linear-gradient(140deg,#1e2c43,#0e1422);box-shadow:0 18px 34px #02061766;white-space:nowrap}.tile svg{width:98px;height:98px;color:#75e8f4}.tile:nth-child(even) svg{color:#b1a4ff}.tile.fail svg,.tile.fail .body{color:#ff9286}.tile.pass svg,.tile.pass .body{color:#76edbd}.tile .body{font-size:42px;font-weight:600}.tile .display{font-size:86px;color:#94ecff}.tile .meter{width:78%;height:12px;background:#344562;border-radius:8px;overflow:hidden}.meter i{display:block;height:100%;background:#7fe4eb;transform-origin:left}.tile.fail{border-color:#d97672}.tile.pass{border-color:#4dbb98}.src{margin-top:30px;color:#acbdd6}.ordinal{position:absolute;right:120px;top:52px;color:#b1bfd4;font-size:26px}.tag{color:#9bb8df;position:absolute;left:610px;right:610px;top:52px;text-align:center;font-size:26px}</style>';
 stage.insertAdjacentHTML('beforeend','<div class="rail">'+Array.from({length:5},(_,i)=>'<i class="'+(i<section-1?'past':'')+'"></i>').join('')+'</div>'+(section===1?'':'<div class="ordinal eyebrow">0'+(section-1)+' / 05</div>')+([3,5].includes(section)?'<div class="tag eyebrow">'+T('教学模拟','Simulation')+'</div>':''));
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
   const score=scores[j];
   tile.innerHTML=([9,10].includes(n)?'<span class="eyebrow" style="position:absolute;left:29px;top:18px;color:#b8cbe4">0'+(j+1)+'</span>':'')+(n===11?'<div class="display">'+score+' / '+records.length+'</div><div class="meter"><i></i></div>':icon(k.replace(/[!+]/,'')))+'<div class="body">'+s+'</div>';
   row.appendChild(tile);
   let f=([1,10,17,23].includes(n)?0.05+j*(.76/(items.length-1)):n===24?.69+j*.14:n===11?.04+j*.31:.07+j*(.56/items.length));
   if(n===9)f=.42+.14*j; if(n===10)f=[.03,.29,.64][j];
   EDU.in(tile,time(f),{d:.55});
   if(n===11)EDU.tl.fromTo(tile.querySelector('i'),{scaleX:0},{scaleX:score/records.length,duration:.8},time(f));
   else EDU.draw(tile.querySelector('path'),time(f),.8);
  });
  if(n===2){
   const tile=row.children[0], svg=tile.querySelector('svg');
   svg.setAttribute('viewBox','0 0 240 96');svg.style.width='260px';
   svg.innerHTML='<rect x="2" y="2" width="236" height="92" rx="12" fill="#101a30" stroke="currentColor" stroke-width="3"/><path d="M3 23H237M48 23V93M96 23V93M144 23V93M192 23V93M3 58H237" fill="none" stroke="#425574" stroke-width="2"/><rect class="event" x="100" y="27" rx="6" width="40" height="27" fill="currentColor"/>';
   EDU.tl.to(svg.querySelector('.event'),{y:35,duration:.77,ease:'power3.inOut'},time(.32));
  }
  if([5,8,13,14,15,20,21,22].includes(n)){
   Array.from(row.children).forEach((tile,j)=>{
    const bar=document.createElement('i');
    bar.style.cssText='position:absolute;bottom:0;left:18%;width:64%;height:6px;background:#79e5ff;border-radius:3px';
    tile.append(bar);
    EDU.tl.fromTo(bar,{scaleX:0},{scaleX:1,ease:'power2.out',duration:.47},time(.24+j*(.63/items.length)));
   });
  }
  if(n===18||n===19){
   const modes=n===18?['omit','mute']:['omit','mute','forward'];
   const names={omit:T('默认','Default'),mute:T('全关','Off'),forward:T('按需','User choice')};
   const table=document.createElement('div');
   table.className='results';
   table.style.cssText='display:grid;grid-template-columns:repeat('+(1+modes.length)+',1fr);gap:4px;width:1300px;font-size:49px;font-weight:600;margin-top:26px';
   row.append(table);
   const cell=(s,j,color='#f2f6ff')=>{
    const el=document.createElement('div');el.style.cssText='color:'+color+';background:#142137;padding:18px;border-radius:12px;line-height:1.3';
    el.textContent=s;table.appendChild(el);EDU.in(el,time(j),{d:.38});
   };
   cell(T('通知','Alerts'),.04);
   modes.forEach(m=>cell(names[m],.04,'#8ee5ff'));
   [T('不发','None'),T('各 1 条','One each')].forEach((s,i)=>{
    cell(s,.12+i*.2);
    modes.forEach((m,k)=>{const ok=matrix[m][i];cell(ok?'✓':'×',.13+i*.2+k*.07,ok?'#79efbd':'#ff9483')});
   });
  }
  if(src)EDU.in(frame.querySelector('.src'),time(.17));
  if(n%4)EDU.out(frame,EDU.end(cue),{d:.3});
 }
}
