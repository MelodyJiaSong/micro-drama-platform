const T=EDU.tr,D=SCENE.data.results,ink='#e9f3fa',cyan='#7fe8ed',gold='#ffc175',red='#ff8c84',mint='#85e7af';
const titles=[
 ['两位助手，谁赢？','Which agent wins?'],['怎么选助手？','Which assistant?'],['编程智能体','Coding agent'],['智能体评测  Agent Eval','Agent eval'],
 ['去重，保留原顺序','Keep the original order'],['能合并吗？','Would you merge?'],['换个输入','Try a different input'],['好补丁也会挂？','Can good patches fail?'],
 ['一道真实的编程题','A real coding task'],['题目没指定函数名','No required helper name'],['先测打分程序','Test the grader'],['模拟补丁，真跑测试','Real tests, simulated patches'],
 ['每行一道题','One row per task'],['至少一次','At least once'],['三次全过','All three attempts'],['随机抽一次','Pick one run at random'],
 ['每次从头开始','Start clean every time'],['执行轨迹  Trace','Execution trace'],['漏测了什么？','What did we miss?'],['一次只改一处','Change one thing'],
 ['从失败记录开始','Start with real failures'],['给失败分类','Group similar failures'],['相似请求，相反动作','Similar requests, opposite actions'],['谁替用户挑？','Who picks for the user?']
];
const facts={4:'Anthropic · Demystifying evals for AI agents',9:'OpenAI · SWE-bench Verified · pylint-4551',10:'OpenAI · SWE-bench Verified · pylint-4551',11:'Anthropic · Demystifying evals for AI agents',14:'Yao et al. · τ-bench · §3',15:'Yao et al. · τ-bench · §3',17:'Anthropic · Demystifying evals for AI agents',18:'Anthropic · Demystifying evals for AI agents',21:'Husain & Shankar · Error analysis',22:'Husain & Shankar · Error analysis',23:'OpenAI · Testing Agent Skills Systematically with Evals',24:'AI '+T('配音','narration')+'   /   MiSans'};
const svg=(body,w=1450,h=405)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" style="overflow:visible">'+body+'</svg>';
const box=(x,y,w,h,c,r=18,fill='#102232')=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+fill+'" stroke="'+c+'" stroke-width="3"/>';
const path=(d,c=cyan,w=5)=>'<path d="'+d+'" stroke="'+c+'" stroke-width="'+w+'" fill="none" stroke-linecap="round" stroke-linejoin="round"/>';
const word=(x,y,s,c=ink,size=48,anchor='middle')=>'<text x="'+x+'" y="'+y+'" font-weight="650" font-size="'+size+'" fill="'+c+'" text-anchor="'+anchor+'">'+s+'</text>';
const mark=(x,y,ok,r=28)=>'<g transform="translate('+x+' '+y+') scale('+r/28+')"><circle r="28" fill="'+(ok?'#173e33':'#492630')+'"/>'+path(ok?'M-13 0L-4 10L14 -10':'M-10 -10L10 10M-10 10L10 -10',ok?mint:red,5)+'</g>';
const arrow=(x,y,d=110,c='#899fb7')=>path('M'+x+' '+y+'h'+d+'l-18 -16m18 16l-18 16',c);
const enter=body=>'<g class="beat">'+body+'</g>';
const names=[T('甲','A'),T('乙','B')];
function scoreboards(n){
 let out='';
 ['A','B'].forEach((key,k)=>{
  const data=D[key], x=40+k*735, c=k?gold:cyan;
  out+=box(x,0,635,402,'#33485c',26,'#0f1b28')+word(x+63,71,names[k],c,54);
  if(n===1||n===16){
   out+=enter(word(x+318,222,data.total+' / '+data.attempts,c,116));
   for(let j=0;j<data.attempts;j++)out+=box(x+55+j*44,293,31,48,'none',6,j<data.total?c:'#2a3c50');
   return;
  }
  const hits=n===14?data.any3:data.all3;
  if(n!==13)out+=enter(word(x+505,70,hits+' / '+data.tasks,c,56));
  data.flags.forEach((row,i)=>{
   let y=130+i*74, pass=n===14?row.some(Boolean):row.every(Boolean);
   let line=word(x+60,y+13,String(i+1),'#91a7bc',33);
   row.forEach((ok,j)=>{line+=mark(x+166+j*108,y,ok,27)});
   if(n!==13)line+=path('M'+(x+452)+' '+(y-27)+'v54','#40566d',2)+mark(x+535,y,pass,31);
   out+='<g class="rowstep row'+i+'">'+line+'</g>';
  });
 });
 return svg(out);
}
function chips(arr,x,y,r=98){
 return arr.map((s,i)=>{let a=x+i*(r+14),col=s==='A'?cyan:gold;return box(a,y,r,r,col,18,s==='A'?'#113342':'#362b23')+word(a+r/2,y+r*.7,s,col,r*.54)}).join('');
}
function tagTest(n){
 const item=D.A.runs[0][1].checks[n===7?1:0];
 if(n===7||n===19){
  return svg(chips(item.input,45,150)+path('M390 200H515V98H656M515 200V306H656','#708da3')+
  enter(word(828,116,T('预期','Expected'),ink,43)+chips(item.expected,982,44)+mark(1305,93,true,39))+
  enter(word(828,322,T('排序后','Sorted'),ink,43)+chips(item.actual,982,256)+mark(1305,305,false,39)));
 }
 return svg(chips(item.input,65,154)+arrow(439,204,180)+enter(chips(item.actual,708,154))+
 (n===5?'':enter(mark(1165,207,true,83)+word(735,70,'sorted(set(tags))',gold,50))));
}
function file(x,y,c,mode){
 let s=box(x,y,194,215,c,21,'#142534');
 for(let i=0;i<4;i++)s+=path('M'+(x+30+(i%2)*12)+' '+(y+48+i*36)+'h'+[120,70,102,82][i],i===mode?gold:c,8);
 return s;
}
function files(n){
 let out='';
 for(let i=0;i<3;i++){
  const x=160+i*470;
  out+=enter(file(x,50,i==1?gold:cyan,i)+(n===17?path('M'+(x+30)+' 310h136m-14 -14l14 14 -14 14',mint):''));
 }
 if(n===2)out+=word(730,366,T('能挑出好补丁选甲   /   三次全过选乙','A with reliable selection   /   B for consistency'),ink,49);
 if(n===24)out+=word(725,378,'?',gold,100);
 return svg(out);
}
function chain(labels,code=false){
 let body='',step=1410/labels.length;
 labels.forEach((s,i)=>{
  const x=20+i*step,w=step-86,c=i===labels.length-1?gold:cyan;
  let g=box(x+40,91,w,200,'#375168',22,'#0f1e2e')+path('M'+(x+75)+' 127h54',c,6);
  g+=word(x+40+w/2,220,s,c,code?47:44);
  if(i)g+=arrow(x-28,193,50);
  body+=enter(g);
 });
 return svg(body);
}
function diagram(n){
 if([1,13,14,15,16].includes(n))return scoreboards(n);
 if([2,17,24].includes(n))return files(n);
 if(n>=5&&n<=7)return tagTest(n);
 if(n===19){
   return svg([0,1].map((i)=>{const check=D.A.runs[0][1].checks[i],y=25+197*i;
    return enter(word(220,y+77,i?T('验收','Ours'):T('自测','Agent'),ink,40)+word(562,y+79,check.input.join(''),cyan,70)+arrow(793,y+56)+word(1065,y+79,check.actual.join(''),gold,70)+mark(1300,y+56,check.ok,41))
   }).join(''));
 }
 if(n===8||n===11||n===23){
  const labels=n===8?[T('错解通过','Bad patch passes'),T('正解失败？','Good patch fails?')]:n===11?[T('保序','Preserves order'),T('偷偷排序','Sorts tags')]:[T('要求排序','Sort tags'),T('保留顺序','Preserve order')];
  return svg(labels.map((s,i)=>{const x=95+i*710;
   return enter(box(x,15,550,363,'#374e65',26)+word(x+275,100,s,ink,44)+
    (n===8?mark(x+275,234,i===0,88):n===11?chips(i?['A','B']:['B','A'],x+98,188)+mark(x+393,235,i===0,47):chips(i?['B','A']:['A','B'],x+166,182)));
  }).join(''));
 }
 if(n===9)return svg(enter(word(324,217,'Python',cyan,67)+word(324,280,T('类型提示','Type hints'),ink,42))+arrow(620,200,170)+enter(path('M1060 115V205H930V285M1060 205H1190V285','#6496b7')+box(943,34,234,100,gold)+box(822,274,220,98,cyan)+box(1080,274,220,98,cyan)+word(1060,101,'UML',gold)));
 if(n===10)return svg(box(118,27,1212,343,'#3e556f',24,'#0b141f')+path('M120 112H1327','#304861',3)+word(178,84,'pylint-4551','#a4bbcd',35,'start')+enter(word(184,207,T('按名导入 get_annotation','Import by name · get_annotation'),cyan,55,'start'))+enter(word(184,314,'ImportError',red,58,'start')+mark(1240,289,false,33)));
 if(n===12)return svg(enter(file(100,100,cyan,2)+file(146,72,cyan,2)+file(192,44,cyan,2))+arrow(460,174,150)+enter(word(863,193,'Python',gold,78)+word(852,274,T('24 份补丁','24 patches'),ink,45))+enter(mark(1200,126,true,55)+mark(1200,274,false,55)));
 if(n===20)return svg(enter(word(T(228,190),202,T('旧版','Baseline'),ink,46)+word(T(228,190),296,T('新版','New version'),gold,46))+path('M370 190H1100 M370 285H1100','#37526c',5)+enter([0,1,2].map(i=>box(405+i*250,161,104,58,cyan,10)+box(405+i*250,256,104,58,gold,10)).join(''))+enter(word(829,83,T('提交前找反例','Try a counterexample'),gold,50)+word(1224,269,'?',ink,86)));
 if(n===22)return svg([0,1,2].map(i=>enter([0,1,2].map(j=>file(146+i*475+j*36,100-j*22,[cyan,gold,mint][i],i)).join(''))).join('')+word(720,385,T('再把要求反过来','Reverse the request'),ink,43));
 const words={
  3:[T('读代码','Read code'),T('改文件','Edit files'),T('跑测试','Run tests')],
  4:[T('任务','Task'),T('执行记录','Run log'),T('验收','Checks')],
  18:[T('读文件','Read files'),T('改代码','Edit code'),T('跑测试','Run tests')],
  21:[T('脱敏','Anonymize'),T('用户要求','User request'),T('实际结果','Outcome')]
 };
 return chain(words[n]);
}
function lesson(section){
 const stage=document.getElementById('lesson');
 stage.innerHTML='<style>#lesson{position:absolute;inset:0;background:radial-gradient(ellipse at 63% 25%,#102130 0%,#070e17 61%,#03070b);color:#eef6fc}.frame{position:absolute;inset:0}.art{position:absolute;left:235px;top:264px}.frame .h1{position:absolute;top:110px;left:145px;right:145px;text-align:center;font-size:76px;line-height:1.15}.src{position:absolute;top:706px;left:90px;right:90px;text-align:center;color:#a4b9cb;font-size:27px}.kicker{position:absolute;top:48px;left:130px;right:130px;display:flex;justify-content:space-between;align-items:center;color:#98adbd;font-size:25px;letter-spacing:2px}.tick{width:52px;height:6px;border-radius:6px;background:#273848;display:inline-block;margin:0 4px}.lit{background:#7fe8ed}.metric{font-size:50px;letter-spacing:-.015em;color:#ffcb82;margin-left:35px}svg text{font-family:MiSans,"Microsoft YaHei",sans-serif}</style>';
 for(let i=section*4-3;i<=section*4;i++){
  const cue='l'+String(i).padStart(2,'0'),at=f=>EDU.t(cue,f),el=document.createElement('div');
  const sim=i<=8||i>=11&&i<=16||i===19;
  const metric=i===14?'pass@3':i===15?'pass^3':'';
  el.className='frame';
  el.innerHTML='<div class="kicker eyebrow"><div>'+Array.from({length:6},(_,j)=>'<i class="tick '+(j<section?'lit':'')+'"></i>').join('')+'</div><div>'+(sim?T('教学模拟','SIMULATION'):T('智能体评测','AGENT EVALS'))+'</div></div><div class="h1">'+T(...titles[i-1])+(metric?'<span class="metric">'+metric+'</span>':'')+'</div><div class="art">'+diagram(i)+'</div>'+(facts[i]?'<div class="src">'+facts[i]+'</div>':'');
  stage.appendChild(el);EDU.in(el,at(0),{d:.38,y:12});
  el.querySelectorAll('.beat').forEach((g,j,gs)=>EDU.in(g,at(.06+j*.55/gs.length),{d:.48}));
  for(let row=0;row<4;row++)el.querySelectorAll('.row'+row).forEach(g=>EDU.in(g,at(.07+row*.075),{d:.4}));
  if(i%4)EDU.out(el,EDU.end(cue),{d:.26});
 }
}
