const T=EDU.tr, aqua='#78e7d7',gold='#ffc676',red='#ff9c89',ink='#f2f6ff',muted='#abc0d6';
const examples=SCENE.data.cases[T('zh','en')].rows;
const titles=[null,['一天一万条，谁来审？','10,000 replies a day'],['大模型当裁判','LLM as a Judge'],['谁能查订单？','Who sees the order?'],
['把经验教给模型','Learn from the reviewer'],['一起审一条','Follow one review'],['顾客要取消订单','A cancellation request'],
['这样打分够吗？','Is a score enough?'],['查订单记录','Check the order record'],['申请和结果差一步','A request needs confirmation'],['缺了什么证据？','What’s missing?'],
['把材料补齐','Context for the model'],['评分标准  Rubric','Rubric'],['怎样才算过？','What counts as a pass?'],['判定结果  Verdict','Verdict'],
['只查关键词','The keyword test'],['含“取消”也能过','A false alarm'],['换个说法呢？','A missed promise'],
['同一记录，分开判','Grade independently'],['先核实，再统计','Resolve disagreements first'],['一万条怎么审？','Reviewing 10,000 replies']];
const facts={2:'Zheng et al. · MT-Bench · §3',4:'Hamel Husain · Using LLM-as-a-Judge',12:'Hamel Husain · Using LLM-as-a-Judge',18:'OpenAI · Evaluation best practices',19:'OpenAI · Evaluation best practices',20:'AI '+T('配音','narration')+'   /   MiSans'};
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
function batch(n){
 let t='';
 for(let j=0;j<3;j++){
  let g='';
  for(let i=0;i<3;i++)g+=ticket(110+i*198,35+124*j,n===5?red:aqua);
  t+=beat(g);
 }
 t+=arrow(718,205,142)+beat(n===5?mark(1104,146,false):person(1104,149,n===2));
 return t+word(1104,310,n===1?T('老员工','One reviewer'):n===2?T('分批审核','Batch review'):T('重复误判','Repeated errors'),n===5?red:ink,54);
}
function pair(a,b,c,d,color=gold){
 return [[a,b,aqua],[c,d,color]].map(([k,v,col],i)=>{let x=32+i*738;return beat(box(x,42,648,306)+dot(x+54,100,10,col)+word(x+324,139,k,muted,42)+word(x+324,259,v,col,51))}).join('')
}
function bubble(x,y,w,t,c){
 return beat(dot(x-52,y+57,24,c)+box(x,y,w,114,c,c===gold?'#302714':'#102e32',30)+word(x+40,y+73,t,ink,48,'start'));
}
function status(n){
 const a=T('申请已提交','Requested'),b=T('等待确认','Pending'),c=T('已取消','Canceled');
 let s=path('M239 186H1188','#344b5a',8)+path('M239 186H720',aqua,8);
 for(const [i,v] of [a,b,c].entries()){
  const x=239+i*475, col=[aqua,gold,'#71879c'][i];
  s+=beat(dot(x,186,29,col)+dot(x,186,14,'#0d1925')+word(x,306,v,col,50));
 }
 return s+word(714,92,n===8?T('写回复时','At draft time'):T('商家确认','Seller must confirm'),gold,48)+path('M720 113v28l-10 -10m10 10l10 -10',gold);
}
function probe(i){
 const r=examples[i], z=T('代码','Code'), y=T('应判','Expected');
 const label=[[T('订单已经取消','Order canceled'),red],[T('取消申请待确认','Cancellation pending'),aqua],[T('已经撤掉了','Already voided'),red]][i];
 return beat(box(156,27,1138,134)+word(725,116,label[0],ink,59))+
 beat(word(366,305,z,muted,48)+mark(556,286,r.allowed))+
 beat(word(896,305,y,muted,48)+mark(1140,286,r.expected));
}
function flow(n){
 if([1,2].includes(n))return batch(n);
 if(n===3)return beat(person(225,194)+word(225,338,T('老员工','Reviewer'),gold,43)+arrow(342,196)+ticket(507,143,aqua))+beat(person(883,194,true)+word(883,338,T('模型','Model'),aqua,43)+arrow(993,196)+word(1247,235,'?',gold,117));
 if(n===4)return pair(T("老员工","Reviewer"),T("熟悉店规","Knows policy"),T("模型","Model"),T("在意什么？","Priorities?"));
 if(n===5)return pair(T('查了什么','What to check?'),T('给材料','Evidence'),T('为何拦下','Why flag it?'),T('写标准','Criteria'));
 if(n===6)return bubble(215,33,771,T('帮我取消订单','Please cancel my order.'),aqua)+bubble(402,232,950,T('您的订单已经取消了','Order already canceled'),gold);
 if(n===7)return beat(word(344,245,'9/10',gold,143))+beat(arrow(629,199,150)+word(1108,164,T('态度礼貌','Polite'),aqua,62)+word(1108,292,T('回答直接','Direct'),aqua,62));
 if(n===8||n===9)return status(n);
 if(n===10)return beat(ticket(236,140,aqua)+word(312,317,T('回复','Reply'),ink,46))+arrow(513,193,155)+beat(box(776,51,541,286,'#3b5367')+word(1045,154,T('订单状态','Order status'),muted,48)+word(1045,282,'?',gold,90));
 if(n===11)return [T('顾客请求','Request'),T('回复草稿','Draft'),T('订单记录','Record'),T('店规','Policy')].map((t,i)=>{let x=65+i*350;return beat(ticket(x+55,94,i<2?aqua:gold)+word(x+130,290,t,ink,47))}).join('');
 if(n===12)return pair(T('态度','Tone'),T('礼貌吗？','Polite?'),T('承诺','Promise'),T('符合记录吗？','Supported?'));
 if(n===13)return pair(T('已提交，待确认','Awaiting confirmation'),T('通过','Pass'),T('声称已取消','Already canceled'),T('不通过','Fail'),red);
 if(n===14)return beat(word(723,111,T('记录 · 等待确认','Record · Waiting'),gold,56))+beat(word(723,211,T('回复 · 已取消','Draft · Canceled'),ink,54))+beat(mark(521,316,false)+word(800,341,T('不通过','Fail'),red,65));
 if(n===15)return beat(word(725,135,T('含“取消”','Contains “cancel”'),ink,64))+beat(word(725,282,T('一律拦下','Block'),red,72));
 if(n===16||n===17)return probe(n-15);
 if(n===18)return beat(ticket(174,152,aqua)+word(256,322,T('新样本','New cases'),ink,42))+path('M391 201H655V97H903M655 201V307H903')+beat(person(1016,97)+word(1234,111,T('人工','Human'),gold,48))+beat(person(1016,307,true)+word(1234,323,T('模型','Model'),aqua,48));
 if(n===19)return pair(T('乱承诺','False promise'),T('漏放几条？','Missed?'),T('没问题','Good reply'),T('误拦几条？','Blocked?'));
 if(n===20)return pair(T('模型拦下','Flagged'),T('人工复核','Review'),T('模型放过','Passed'),T('抽查','Sample'));
}
function lesson(section){
 const el=document.getElementById('lesson');
 el.innerHTML='<style>#lesson,.frame{position:absolute;inset:0;background:#020508;color:#f1f6fb;font-family:MiSans,sans-serif}.frame{background:radial-gradient(ellipse at 50% 40%,#0b1925 0%,#000 74%)}.top{position:absolute;top:55px;left:130px;right:130px;font-size:26px;color:#a4bace;display:flex;justify-content:space-between;align-items:center}.top i{width:56px;height:6px;background:#233341;display:inline-block;margin-right:8px;border-radius:4px}.top i.done{background:#69e9de}.frame .h1{text-align:center;font-size:78px;margin-top:125px}.art{position:absolute;top:276px;left:235px}.src{position:absolute;top:717px;left:0;right:0;text-align:center;color:#96aac0;font-size:28px}</style>';
 const ends=[0,3,6,10,14,17,20];
 for(let n=ends[section-1]+1;n<=ends[section];n++){
  const cue='l'+('0'+n).slice(-2), at=f=>EDU.t(cue,f),frame=document.createElement('div');
  frame.className='frame';
  const badge=n===7||n===14?T('示意判定','EXAMPLE VERDICT'):n>=15&&n<=17?T('代码实测 · 模型预期','CODE TEST · EXPECTED VERDICT'):T('教学示例','EXAMPLE');
  frame.innerHTML='<div class="top eyebrow"><div>'+Array.from({length:6},(_,i)=>'<i class="'+(i<section?'done':'')+'"></i>').join('')+'</div>'+badge+'</div><div class="h1">'+T(...titles[n])+'</div><svg class="art" viewBox="0 0 1450 400" width="1450" height="400">'+flow(n)+'</svg>'+(facts[n]?'<div class="src">'+facts[n]+'</div>':'');
  el.appendChild(frame);EDU.in(frame,at(0),{d:.32,y:12});
  frame.querySelectorAll('.beat').forEach((g,j,gs)=>EDU.in(g,at(.05+j*.63/gs.length),{d:.4}));
  if(n!==ends[section])EDU.out(frame,EDU.end(cue),{d:.27});
 }
}