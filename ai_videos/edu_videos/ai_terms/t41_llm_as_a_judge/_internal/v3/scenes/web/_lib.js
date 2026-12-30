const T=EDU.tr, aqua='#78e7d7',gold='#ffc676',red='#ff9c89',ink='#f2f6ff',muted='#abc0d6';
const examples=SCENE.data.cases[T('zh','en')].rows;
const titles=[null,['谁来评审 AI？','Who reviews the AI?'],['改完提示词呢？','After each prompt change'],['大模型当裁判','LLM as a Judge'],['缺了什么？','What’s missing?'],['今天有多少人登录？','How many people logged in?'],['三次登录，几个人？','Three logins. How many people?'],['跑一下 SQL','Run the SQL'],['单元测试','Unit test'],['评论讲清楚了吗？','Did the review explain it?'],['八分够吗？','Eight out of ten?'],['裁判看什么？','What does the judge see?'],['评分标准  Rubric','The rubric'],['两点都要说清','Both points matter'],['判定和原话','Verdict and quote'],['搜关键词就够了？','Just look for a keyword?'],['提到了，意思却反了','Right word, wrong meaning'],['没提，也讲清了','No keyword needed'],['留一批新题','Set aside fresh cases'],['跟工程师对照','Compare with engineers'],['比较新旧版本','Compare both versions']];
const facts={3:'Zheng et al. · MT-Bench · §3',7:'SQLite · Built-in Aggregate Functions',12:'Hamel Husain · Using LLM-as-a-Judge',18:'OpenAI · Evaluation best practices',19:'OpenAI · Evaluation best practices',20:'AI '+T('配音','narration')+'   /   MiSans'};
const box=(x,y,w,h,c='#30475b',fill='#102032',r=22)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+fill+'" stroke="'+c+'" stroke-width="3"/>';
const path=(d,c=muted,w=5)=>'<path d="'+d+'" stroke="'+c+'" stroke-width="'+w+'" fill="none" stroke-linecap="round" stroke-linejoin="round"/>';
const dot=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>';
const word=(x,y,s,c=ink,size=48,anchor='middle')=>'<text x="'+x+'" y="'+y+'" font-weight="650" font-size="'+size+'" fill="'+c+'" text-anchor="'+anchor+'">'+s+'</text>';
const beat=s=>'<g class="beat">'+s+'</g>';
const arrow=(x,y,d=112)=>path('M'+x+' '+y+'h'+d+'l-17 -15m17 15l-17 15');
const mark=(x,y,ok)=>dot(x,y,41,ok?'#174033':'#4f282b')+path(ok?'M'+(x-17)+' '+y+'l11 11 24 -24':'M'+(x-13)+' '+(y-13)+'l26 26m0 -26l-26 26',ok?aqua:red,8);
function person(x,y,model=false){
 const c=model?aqua:gold;
 return model?box(x-51,y-45,102,90,c,'#0d302e',25)+dot(x-19,y,8,aqua)+dot(x+19,y,8,aqua)+path('M'+x+' '+(y-45)+'v-22',c)+dot(x,y-68,7,c):dot(x,y-28,26,c)+path('M'+(x-48)+' '+(y+48)+'q3 -49 48 -49t48 49',c,11);
}
function ticket(x,y,c){
 return box(x,y,155,92,c,'#132336',12)+dot(x+22,y+26,7,c)+path('M'+(x+46)+' '+(y+26)+'h86m-111 23h94m-94 19h71',c,5);
}
function pair(a,b,c,d,color=gold){
 return [[a,b,aqua],[c,d,color]].map(([k,v,col],i)=>{let x=32+i*738;return beat(box(x,42,648,306)+dot(x+54,100,10,col)+word(x+324,139,k,muted,42)+word(x+324,259,v,col,51))}).join('')
}
const data=SCENE.data;
function events(compact){
 let s='';
 data.events.forEach(([id,time],i)=>{
  const x=100+i*393,y=compact?12:35,c=id==='Lin'?aqua:gold;
  s+=beat(box(x+62,y,318,210,c)+word(x+221,y+120,id==='Lin'?T('小林','Lin'):T('小周','Zhou'),c,55));
 });
 return s+beat(path('M322 241v32h393v-32',aqua,5)+word(517,356,T('同一人','Same person'),aqua,50)+word(1108,356,T('另一人','Another'),gold,50));
}
function query(){
 return data.queries.map((q,i)=>{
 const y=22+193*i, c=i?aqua:red;
 return beat(box(25,y,1384,155)+word(78,y+98,q.slice(7,q.indexOf(' FROM')),ink,58,'start')+arrow(991,y+80)+word(1260,y+110,data.counts[i],c,90))
 }).join('');
}
function probe(i){
 const r=examples[i];
 const brief=[T('逻辑正确','The logic is correct'),T('不用去重','No need to deduplicate'),T('一人算了两次，人数偏高','Lin counted twice → inflated total')][i];
 return beat(box(94,27,1262,134)+word(725,116,brief,ink,58))+
 beat(word(338,305,T('关键词','Keyword'),muted,48)+mark(555,286,r.allowed))+
 beat(word(895,305,T('应判','Expected'),muted,48)+mark(1137,286,r.expected));
}
function flow(n){
 if(n===1)return beat(word(328,142,T('实际','Actual'),muted)+word(328,300,data.expected,aqua,124)+word(724,142,T('报表','Reported'),muted)+word(724,300,data.counts[0],red,124))+beat(box(991,83,430,248)+word(1206,166,T('AI 评论','AI review'),muted,44)+word(1206,264,T('逻辑正确','Logic OK'),gold,51));
 if(n===2)return pair(T('人工复查','Workload'),T('几百条评论','Hundreds to read'),T('效果','Goal'),T('讲清几条？','Clearer reviews'));
 if(n===3)return beat(person(205,175,true)+word(205,326,T('代码助手','Assistant'),aqua,48))+beat(arrow(322,174,206)+ticket(637,127,gold)+word(714,326,T('评论','Comment'),gold))+beat(arrow(903,174,182)+person(1214,175,true)+word(1214,326,T('裁判','Judge'),aqua,48));
 if(n===4)return pair(T('同事','Engineer'),T('看需求和评论','Ticket + comment'),T('裁判','Judge'),T('只看到评论','Comment only'));
 if(n===5)return beat(person(318,162)+word(318,315,T('同一人','One person'),gold,54))+beat(arrow(533,173,293)+word(1108,211,T('只算一次','Count once'),aqua,75));
 if(n===6)return events(false);
 if(n===7)return query();
 if(n===8)return beat(box(139,52,1172,271)+word(724,160,'assert result == '+data.expected,ink,69))+beat(mark(538,254,false)+word(772,276,T('实际','Actual')+'   '+data.counts[0],red,55));
 if(n===9)return pair(T('对象','Target'),T('助手评论','AI comment'),T('问题','Question'),T('为何多算？','Why the overcount?'));
 if(n===10)return beat(word(338,245,'8/10',gold,139))+beat(arrow(612,200,128)+word(1104,162,T('改名建议具体','Specific suggestion'),aqua,55)+word(1104,282,T('漏掉多算问题','Missed the bug'),red,55));
 if(n===11)return [T('需求','Ticket'),'SQL',T('数据','Rows'),T('结果','Results'),T('评论','Review')].map((t,i)=>{let x=68+i*278;return beat(ticket(x+27,89,i===4?gold:aqua)+word(x+104,280,t,ink,47))}).join('');
 if(n===12)return pair(T('评论','Review'),T('讲清错误了吗？','Explains the bug?'),T('标准','Criteria'),T('只看解释','What passes?'));
 if(n===13)return pair(T('原因','Cause'),T('同一人重复计数','Same person twice'),T('影响','Effect'),T('人数偏高','Count too high'));
 if(n===14)return beat(box(136,25,1178,133)+word(725,113,T('“逻辑正确”','“The logic is correct.”'),ink,59))+beat(mark(544,291,false)+word(823,313,T('不通过','Fail'),red,65));
 if(n<=17)return probe(n-15);
 if(n===18)return pair(T('调裁判','Tuning'),T('用过的题','Seen cases'),T('验收','Testing'),T('留出的题','Held-out cases'));
 if(n===19)return pair(T('坏评论','Poor review'),T('被放过','Passed'),T('好评论','Good review'),T('被误拦','Rejected'),red);
 return pair(T('单元测试','Unit test'),T('几个人？','How many?'),T('同一裁判','Same judge'),T('哪版说清了？','Which explains why?'));
}
function lesson(section){
 const el=document.getElementById('lesson');
 el.innerHTML='<style>#lesson,.frame{position:absolute;inset:0;background:#020508;color:#f1f6fb;font-family:MiSans,sans-serif}.frame{background:radial-gradient(ellipse at 50% 40%,#0b1925 0%,#000 74%)}.top{position:absolute;top:55px;left:130px;right:130px;font-size:26px;color:#a4bace;display:flex;justify-content:space-between;align-items:center}.top i{width:56px;height:6px;background:#233341;display:inline-block;margin-right:8px;border-radius:4px}.top i.done{background:#69e9de}.frame .h1{text-align:center;font-size:78px;margin-top:125px}.art{position:absolute;top:276px;left:235px}.src{position:absolute;top:717px;left:0;right:0;text-align:center;color:#96aac0;font-size:28px}</style>';
 const ends=[0,3,6,10,14,17,20];
 for(let n=ends[section-1]+1;n<=ends[section];n++){
  const cue='l'+('0'+n).slice(-2), at=f=>EDU.t(cue,f),frame=document.createElement('div');
  frame.className='frame';
  const badge=n===7?T('SQL 实测','SQL RUN'):n===10||n===14?T('示意判定','EXAMPLE VERDICT'):n>=15&&n<=17?T('关键词实测 · 预期判定','CODE TEST · EXPECTED VERDICT'):T('教学示例','EXAMPLE');
  frame.innerHTML='<div class="top eyebrow"><div>'+Array.from({length:6},(_,i)=>'<i class="'+(i<section?'done':'')+'"></i>').join('')+'</div>'+badge+'</div><div class="h1">'+T(...titles[n])+'</div><svg class="art" viewBox="0 0 1450 400" width="1450" height="400">'+flow(n)+'</svg>'+(facts[n]?'<div class="src">'+facts[n]+'</div>':'');
  el.appendChild(frame);EDU.in(frame,at(0),{d:.32,y:12});
  frame.querySelectorAll('.beat').forEach((g,j,gs)=>EDU.in(g,at(.05+j*.63/gs.length),{d:.4}));
  if(n!==ends[section])EDU.out(frame,EDU.end(cue),{d:.27});
 }
}