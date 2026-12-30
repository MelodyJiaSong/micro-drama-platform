const T = EDU.tr, d = SCENE.data;
const ink='#f3f6ff', soft='#adc2d8', teal='#63ebcf', blue='#8cbcff', gold='#ffca78', coral='#ff9486';
const headings = [
  [],
  ['大模型当裁判','LLM as a judge'],
  ['改对了，讲清了吗？','Does the comment explain the bug?'],
  ['两个人，两种标准','Two engineers, two criteria'],
  ['人和模型怎么判？','People versus models'],
  ['登录人数，还是次数？','People or logins?'],
  ['三次登录，两个人','Three logins, two people'],
  ['究竟在测什么？','What are we testing?'],
  ['按需求单分组','Split by ticket'],
  ['“按用户编号去重就行”','“Count each user ID once”'],
  ['评分标准  Rubric','What counts as an explanation?'],
  ['这条为什么能过？','Why does this pass?'],
  ['裁判收到什么？','What does the judge see?'],
  ['JSON 判定 · '+d.reviews[0].verdict,'JSON verdict · '+d.reviews[0].verdict],
  ['这句话出自哪里？','Where’s that quote from?'],
  ['三种情况怎么处理？','Three different outcomes'],
  ['人和模型各自判','Grade independently'],
  ['一致率 90%，可靠吗？','Can we trust 90% agreement?'],
  ['全部弃判呢？','What if it always abstains?'],
  ['补上正反例，换新题','Add examples, then retest'],
  ['升级助手，固定裁判','Same judge, updated assistant'],
  ['先验收，再批量评','Test before you scale']
];
const sources = {
  1: 'Zheng et al.   /   MT-Bench   §3',
  6: 'SQLite   /   Built-in Aggregate Functions',
  8: 'Hamel Husain   /   Using LLM-as-a-Judge',
  9: T('本期中文评审记录   /   同一批次','Translated from one batch of Chinese reviews'),
  11: T('本期中文评审记录','Translated from the Chinese review'),
  13: T('本期中文评审记录   /   理由为简述','Translated and abridged from the Chinese review'),
  16: 'OpenAI   /   Evaluation best practices',
  17: T('本期模拟数据   /   程序一律放行','Simulated labels   /   Always-pass program'),
  18: T('本期模拟数据   /   程序一律弃判','Simulated labels   /   Always-abstain program'),
  21: T('AI 配音   /   字体 MiSans','AI narration   /   MiSans')
};
const txt=(x,y,s,c=ink,size=48,anchor='middle',weight=600)=>'<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" fill="'+c+'" font-size="'+size+'" font-weight="'+weight+'">'+s+'</text>';
const line=(a,b,c,e,color='#334e66',w=3)=>'<path d="M'+a+' '+b+'L'+c+' '+e+'" stroke="'+color+'" stroke-width="'+w+'" stroke-linecap="round"/>';
const rect=(x,y,w,h,fill='#0e1928',stroke='#2c4057',r=22)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" stroke="'+stroke+'" stroke-width="2" fill="'+fill+'"/>';
const dot=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>';
const step=(body,at)=>'<g class="beat" '+(at===undefined?'':'data-at="'+at+'"')+'>'+body+'</g>';
const arrow=(x,y,w=95,c=soft)=>line(x,y,x+w,y,c,4)+line(x+w-16,y-14,x+w,y,c,4)+line(x+w-16,y+14,x+w,y,c,4);
const icon=(x,y,pass)=>dot(x,y,32,pass?'#0d4940':'#51272e')+
 (pass?line(x-14,y,x-4,y+10,teal,6)+line(x-4,y+10,x+15,y-11,teal,6):line(x-11,y-11,x+11,y+11,coral,6)+line(x-11,y+11,x+11,y-11,coral,6));
function card(x,y,w,h,name,val,color,size=54){
 return rect(x,y,w,h)+line(x+37,y+35,x+94,y+35,color,7)+txt(x+w/2,y+h*.39,name,soft,40)+txt(x+w/2,y+h*.74,val,color,size);
}
function pair(a,b,c,e,first=teal,second=gold,size=54){
 return step(card(66,47,680,317,a,b,first,size)) + step(card(854,47,680,317,c,e,second,size));
}
function chain(names,colors=[blue,teal,gold]){
 const w=420;
 return names.map(([label,val],i)=>{
   const x=33+i*558,c=colors[i];
   return step((i?arrow(x-111,203,78):'')+card(x,64,w,282,label,val,c,49));
 }).join('');
}
function quote(s,c=ink){
 return step(rect(93,12,1414,126,'#101d2d','#364d68',20)+txt(800,95,'“'+s+'”',c,55));
}
function caseResult(){
 const rows=d.reviews;
 return [rows[2],rows[0]].map(({verdict},i)=>{
    const ok=verdict==='PASS', x=66+i*788, tone=ok?teal:coral;
    return step(rect(x,42,680,317)+txt(x+340,161,i?T('解释了原因吗？','Explains why?'):T('改法正确吗？','Correct fix?'),soft,48)+
      icon(x+205,263,ok)+txt(x+389,287,T(ok?'通过':'不通过',ok?'Pass':'Fail'),tone,64));
 }).join('');
}
function counts(){
 const groups = Array.from(new Set(d.events.map(x=>x[0])));
 const logins=groups.map((who,i)=>{
    const x=276+633*i,tone=who==='Lin'?teal:gold;
    const tokens=d.events.filter(row=>row[0]===who).map((_,j)=>dot(x+251+j*86,53,21,tone)).join('');
    return step(txt(x+76,72,who==='Lin'?T('小林','Lin'):T('小周','Zhou'),tone,48)+tokens);
 }).join('');
 return logins+d.queries.map((q,i)=>{
    const y=122+i*149,tone=i?teal:coral;
    return step(rect(105,y,1390,122)+txt(175,y+79,q.slice(7,q.indexOf(' FROM')),ink,53,'start')+
     arrow(1129,y+61,106,tone)+txt(1361,y+86,d.counts[i],tone,73));
 }).join('');
}
function overview(abstain){
 const t=abstain?d.always_abstain:d.always_pass, total=t.good+t.bad;
 const spot=(i,x,y,color)=>rect(x+i%10*33,y+Math.floor(i/10)*33,21,21,color,color,6);
 const grid=Array.from({length:total},(_,i)=>spot(i,114,34,abstain?'#44627c':i<t.good?teal:coral)).join('');
 const labels=abstain?[[T('有效判定','Decisions'),total-t.abstained-t.invalid,total,teal],[T('人工复核','To review'),t.abstained+t.invalid,total,gold]]:
 [[T('误放','False passes'),t.false_pass,t.bad,coral],[T('误拦','False rejections'),t.false_fail,t.good,teal]];
 return step(grid)+labels.map(([label,num,den,col],i)=>{
    const y=128+i*160;
    return step(txt(530,y,label,soft,43,'start')+txt(1470,y,num+' / '+den,col,79,'end')+
      (i===0?line(532,199,1470,199):''));
 }).join('');
}
function diagram(n){
 switch(n){
  case 1:
   return step(rect(50,99,430,210)+txt(265,191,T('回答','Answer'),ink,49)+txt(265,264,T('＋ 评分标准','+ Criteria'),blue,46))+
    step(arrow(517,204,93)+rect(654,77,292,254,'#0d3236',teal,50)+dot(758,162,14,teal)+dot(842,162,14,teal)+txt(800,260,T('大模型','LLM'),teal,52))+
    step(arrow(990,204,93)+txt(1319,233,T('判定','Verdict'),teal,77));
  case 2:
   return quote(T(d.reviews[0].comment.slice(0,-1),'Count each user ID once'))+
     step(txt(356,297,T('助手','Assistant'),blue,49)+arrow(550,277,385)+
     txt(1190,297,T('模型裁判','Judge'),teal,49));
  case 3:return pair(T('工程师甲','Engineer A'),T('改法正确','Working fix'),T('工程师乙','Engineer B'),T('缺少解释','No explanation'),teal,coral);
  case 4:return pair(T('工程师','Engineer'),T('查需求，追问','Can ask questions'),T('本例裁判','Our judge'),T('只看输入','Supplied context only'),gold,blue,49);
  case 5:return step(txt(800,103,T('今天有多少人登录？','Today’s unique users'),ink,59))+
    step(line(800,153,800,208)+line(428,208,1172,208)+line(428,208,428,249)+line(1172,208,1172,249))+
    step(icon(244,316,true)+txt(468,338,T('登录人数','People'),teal,60)+icon(984,316,false)+txt(1215,338,T('登录次数','Logins'),coral,60));
  case 6:return counts();
  case 7:return pair(T('断言','Assertion'),'result == '+d.expected,T('评论','Comment'),T('为何多算一人？','Why the overcount?'),blue,teal);
  case 8:return pair(T('调试','Development'),T('工程师试评','Trial reviews'),T('验收','Testing'),T('留出需求单','Held-out tickets'),blue,gold,49);
  case 9:return caseResult();
  case 10:return pair(T('原因','Cause'),T('同一人算多次','One person counted twice'),T('影响','Effect'),T('人数偏高','Inflated count'),blue,gold,45)+step(line(778,205,822,205,teal,6)+line(800,183,800,227,teal,6));
  case 11:return step(rect(79,24,915,153)+txt(536,120,T('小林被算了两次','Lin counted twice'),ink,55))+
     step(rect(79,224,915,153)+txt(536,320,T('多算一人','One extra person'),ink,55))+
     step(line(994,102,1080,102)+line(994,301,1080,301)+line(1080,102,1080,301)+arrow(1080,202,96)+icon(1271,202,d.reviews[1].verdict==='PASS')+txt(1433,223,T('通过','Pass'),teal,58));
  case 12:return [T('背景材料','Context'),T('评分标准','Rubric'),T('待评评论','Comment')].map((label,i)=>{
    const y=16+i*135,c=[blue,gold,teal][i];
    return step(rect(138,y,690,108)+line(199,y+54,244,y+54,c,7)+txt(491,y+72,label,ink,50)+line(829,y+54,974,y+54,c,3));
  }).join('')+step(line(974,70,974,340)+arrow(974,205,147)+rect(1164,107,300,196,'#0d3236',teal)+txt(1314,226,T('裁判','Judge'),teal,59));
  case 13:return step(rect(97,38,1406,143)+txt(255,127,'quote',blue,44)+line(419,74,419,145)+txt(950,127,T(d.reviews[0].quote,'Count each user ID once.'),ink,52),.30)+
    step(rect(97,223,1406,143)+txt(255,312,'reason',blue,44)+line(419,259,419,330)+txt(950,312,T('缺少解释','No explanation'),gold,52),.66);
  case 14:return step(txt(800,103,T('“测试返回 3，预期 2”','“Actual 3, expected 2”'),ink,62))+
    step(txt(303,304,T('测试','Test'),blue,55)+arrow(449,285,94)+txt(795,304,T('评论未提','No match'),soft,52))+
    step(arrow(1046,285,94)+txt(1331,309,T('无效','Invalid'),coral,67));
  case 15:return [[T('缺依据','Insufficient evidence'),T('弃判','Abstain')],[T('引文错','Bad quote'),T('无效','Invalid')],[T('没解释','No explanation'),T('不通过','Fail')]].map(([a,b],i)=>step(card(33+i*540,59,472,300,a,b,i===2?coral:gold))).join('');
  case 16:return step(txt(232,224,T('验收题','Test cases'),ink,56))+
     step(line(407,204,488,204)+line(488,102,488,306)+arrow(488,102,76)+arrow(488,306,76)+rect(601,32,375,140)+rect(601,236,375,140)+
      txt(788,122,T('工程师','Engineers'),gold,48)+txt(788,326,T('模型','Model'),teal,48))+
     step(line(976,102,1079,102)+line(976,306,1079,306)+line(1079,102,1079,306)+arrow(1079,204,76)+txt(1373,225,T('逐条对照','Compare'),ink,55));
  case 17:return overview(false);
  case 18:return overview(true);
  case 19:return pair(T('只给改法','Fix alone'),T('不通过','Fail'),T('原因 + 影响','Cause and effect'),T('通过','Pass'),coral,teal);
  case 20:return chain([[T('新旧版','Both versions'),T('同批代码','Same code')],[T('裁判','Judge'),T('逐条评','Grades each')],[T('差异','Changes'),T('抽查','Spot-check')]],[blue,teal,gold]);
  case 21:return quote(T(d.reviews[0].comment.slice(0,-1),'Count each user ID once'))+
    step(icon(285,279,true)+txt(519,300,T('改法对','Correct fix'),teal,57))+
    step(icon(966,279,false)+txt(1247,300,T('缺少解释','No explanation'),coral,57));
  default:throw Error(n);
 }
}
function lesson(section){
 const el=document.getElementById('lesson');
 const names=[null,T('定义','Definition'),T('人工与模型','People and models'),T('准备样本和依据','Gather examples and evidence'),T('写清评分标准','What counts as a pass?'),T('调用模型，检查结果','Check the judge’s response'),T('验收裁判','Test the judge')];
 const tag=section<3?names[section]:'0'+(section-2)+'　/　'+names[section];
 el.innerHTML='<style>#lesson,.frame{position:absolute;inset:0;color:'+ink+';font-family:MiSans,sans-serif;background:#000}.frame{background:radial-gradient(ellipse 76% 72% at 52% 37%,#0b1724 0%,#050910 54%,#000 92%)}.frame .top{position:absolute;top:54px;left:136px;right:136px;display:flex;justify-content:space-between;align-items:center}.top .eyebrow{color:#b7c8d9;font-size:28px;font-weight:600;text-transform:none;letter-spacing:1px}.top .rail{display:flex;gap:11px;align-items:center}.rail i{display:inline-block;width:45px;height:5px;border-radius:3px;background:#2a394a}.rail .done{background:#61ddc6}.rail span{margin-left:15px}.frame .h1{position:absolute;top:129px;left:90px;right:90px;text-align:center;font-size:77px;font-weight:700;color:#f5f8fd;line-height:1.25}.frame .art{position:absolute;top:261px;left:160px}.frame .src{position:absolute;top:711px;left:0;right:0;text-align:center;font-size:28px;font-weight:500;letter-spacing:.4px;color:#a1b4c9}</style>';
 const cues=Object.keys(SCENE.cues);
 cues.forEach((cue,index)=>{
    const n=Number(cue.slice(1)), frame=document.createElement('section');
    const type=n===1?T('LLM as a Judge','AI Glossary'):n===6?T('SQL 实测','SQLite run'):[9,11,13].includes(n)?T('模型实判','Recorded verdict'):[17,18].includes(n)?T('模拟数据','Simulation'):T('代码评审','Code review');
    frame.className='frame';
    frame.dataset.cue=cue;
    const rail=section<3?'':Array.from({length:4},(_,i)=>'<i class="'+(i<section-2?'done':'')+'"></i>').join('');
    frame.innerHTML='<div class="top"><div class="rail">'+rail+'<span class="eyebrow">'+tag+'</span></div><span class="eyebrow">'+type+'</span></div><div class="h1">'+T(...headings[n])+'</div><svg class="art" viewBox="0 0 1600 410" width="1600" height="410">'+diagram(n)+'</svg>'+(sources[n]?'<div class="src">'+sources[n]+'</div>':'');
    el.appendChild(frame);
    EDU.in(frame,EDU.t(cue),{d:.34,y:8});
    const beats=frame.querySelectorAll('.beat');
    beats.forEach((g,j)=>EDU.in(g,EDU.t(cue,Number(g.dataset.at ?? (.05+(beats.length===1?0:j*.61/(beats.length-1))))),{d:.45}));
    if(index+1<cues.length)EDU.out(frame,EDU.end(cue),{d:.25});
 });
}
