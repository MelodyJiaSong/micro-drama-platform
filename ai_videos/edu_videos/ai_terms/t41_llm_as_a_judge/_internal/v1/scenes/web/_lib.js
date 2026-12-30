const T=EDU.tr,D=SCENE.data,S=D.summary;
const aqua='#69e9de',gold='#ffbf70',red='#ff8c80',ink='#ebf2fc',muted='#9cb2c5';
const titles=[null,['回滚之后','After the rollback'],['这条通报能发吗？','Would you send this?'],['谁确认了原因？','Where’s the evidence?'],
['大模型当裁判','LLM as a Judge'],['还缺什么？','What’s missing?'],['八分是什么意思？','What does eight mean?'],
['评分标准  Rubric','Rubric'],['先后还是因果？','Sequence or cause?'],['核对原话','Check the quotes'],['标准、判定、处置','Rule, verdict, action'],
['人工判了 100 条','100 human reviews'],['假裁判','A dummy judge'],['漏掉了多少？','How many slipped through?'],
['对调位置','Swap the answers'],['换序后一致吗？','Same verdict after swapping?'],['两个不同的问题','Two different questions'],
['先让人试判','Start with human reviews'],['拿新样本检验','Test on new examples'],['各自查什么？','Who checks what?'],['这次能过吗？','Does this version pass?']];
const facts={4:'Zheng et al. · MT-Bench · §3.1',7:'Hamel Husain · Using LLM-as-a-Judge',14:'Zheng et al. · MT-Bench · §3.3',15:'Zheng et al. · MT-Bench · Table 2 · 2023',16:'Zheng et al. · MT-Bench · Table 2 · 2023',17:'Hamel Husain · Using LLM-as-a-Judge',18:'OpenAI · Evaluation best practices',20:'AI '+T('配音','narration')+'   /   MiSans'};
const box=(x,y,w,h,c='#2c4153',fill='#0d1925',r=22)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+fill+'" stroke="'+c+'" stroke-width="3"/>';
const path=(d,c=muted,w=5)=>'<path d="'+d+'" stroke="'+c+'" stroke-width="'+w+'" fill="none" stroke-linecap="round" stroke-linejoin="round"/>';
const word=(x,y,s,c=ink,size=48,anchor='middle')=>'<text x="'+x+'" y="'+y+'" font-weight="650" font-size="'+size+'" fill="'+c+'" text-anchor="'+anchor+'">'+s+'</text>';
const beat=s=>'<g class="beat">'+s+'</g>';
const arrow=(x,y,d=90)=>path('M'+x+' '+y+'h'+d+'l-17 -15m17 15l-17 15');
function card(x,w,a,b,c,small=46){
 return beat(box(x,36,w,310)+path('M'+(x+36)+' 81h66',c,7)+word(x+w/2,165,a,muted,40)+word(x+w/2,270,b,c,small));
}
function pair(a,b,c,d,y=red){return card(32,648,a,b,aqua,52)+card(770,648,c,d,y,52)}
function three(sets){
 return sets.map(([a,b],k)=>card(22+492*k,420,a,b,[aqua,gold,ink][k],44)+(k<2?arrow(450+492*k,202,46):'')).join('')
}
function flow(n){
 const b=D.incident.before+'%',a=D.incident.after+'%';
 if(n===1||n===20)return box(26,22,1396,357)+word(106,104,T('错误率','Error rate'),muted,40,'start')+
  beat(word(250,259,b,gold,114)+path('M408 161H584L819 271H987',aqua,12)+word(1150,284,a,aqua,114))+
  beat(word(713,95,T('原因待查','Investigating'),gold,47)+path('M710 133V188',muted,3));
 if(n===2||n===3)return pair(T('值班记录','Notes'),T('还在查','Investigating'),T('通报','Draft'),n===2?T('已经确认','Confirmed'):T('已确认？','Confirmed?'));
 if(n===4)return three([[T('输入','Input'),T('回答','Answer')],[T('裁判','Judge'),T('大模型','LLM')],[T('判定','Verdict'),T('合格？','Pass?')]]);
 if(n===5)return three([[T('证据','Evidence'),T('原始记录','Notes')],[T('待评','Candidate'),T('通报','Draft')],[T('标准','Criteria'),'?']]);
 if(n===6)return beat(word(370,257,'8/10',gold,150))+arrow(667,203,124)+beat(word(1110,149,T('文笔？','Writing?'),ink,61)+word(1110,294,T('事实？','Facts?'),ink,61));
 if(n===7)return beat(box(70,30,1310,324)+word(720,136,T('原因还在查','Cause under investigation'),muted,48))+beat(word(720,270,T('写成已确认 → 不通过','Claims certainty → Fail'),gold,70));
 if(n===8)return pair(T('回滚后下降','Fell after rollback'),T('通过','Pass'),T('新版导致故障','Release caused incident'),T('不通过','Fail'));
 if(n===9)return pair(T('记录','Notes'),T('“故障原因还在查”','“still investigating”'),T('通报','Draft'),T('“已经确认”','“We’ve confirmed”'));
 if(n===10)return three([[T('标准','Rule'),T('不下定论','No overclaiming')],[T('判定','Verdict'),T('不通过','Fail')],[T('处置','Action'),T('退回','Review')]]);
 if(n===11||n===13){
  let z='';
  D.human.forEach((v,i)=>{const miss=!v&&D.verdicts[i];z+=box(141+(i%20)*32,73+Math.floor(i/20)*54,22,36,'none',miss?red:(n===11?aqua:'#294051'),5)});
  return beat(z)+beat(word(1130,139,n===11?T('合格','Approved')+'  '+S.good:T('一致','Agreed')+'  '+S.correct+' / '+S.n,aqua,50))+beat(word(1130,263,n===11?T('问题','Flagged')+'  '+S.bad:T('漏判','Missed')+'  '+S.missed+' / '+S.bad,red,50));
 }
 if(n===12)return beat(box(48,42,1356,292)+word(720,163,'def judge(x): return True',aqua,64))+beat(word(720,273,T('一致率？','Agreement?'),gold,54));
 if(n===14){
  const token=(x,y,i)=>box(x,y,177,114,i?aqua:gold)+word(x+89,y+82,i?T('乙','B'):T('甲','A'),i?aqua:gold,68);
  return beat(token(240,49,0)+token(240,239,1))+beat(path('M455 106C710 106 735 296 984 296',gold,7)+path('M455 296C710 296 735 106 984 106',aqua,7)+token(1027,49,1)+token(1027,239,0))+beat(path('M132 106h72m-18 -15l18 15 -18 15M1318 106h-72m18 -15l-18 15 18 15',ink,7));
 }
 if(n===15)return beat(word(371,161,D.paper.judge,aqua,77)+word(371,256,T('默认提示词','Default prompt'),ink,44))+beat(word(1058,254,D.paper.consistency+'%',gold,150));
 if(n===16)return pair(T('换序','Swap'),T('一致吗？','Consistent?'),T('人工复核','Review'),T('选对了吗？','Correct?'),gold);
 if(n===17)return three([[T('错例','Failures'),T('脱敏','Redact')],[T('人工','People'),T('写理由','Explain')],[T('分歧','Disagreements'),T('改标准','Revise')]]);
 if(n===18)return pair(T('错的通过','Bad draft passes'),T('漏判','Miss'),T('好的被拦','Good draft fails'),T('误拦','False alarm'),gold);
 if(n===19)return three([[T('代码','Code'),T('数字','Numbers')],[T('模型','Model'),T('语义','Meaning')],[T('人工','People'),T('疑点','Uncertainty')]]);
}
function lesson(section){
 const el=document.getElementById('lesson');
 el.innerHTML='<style>#lesson,.frame{position:absolute;inset:0;background:#020508;color:#f1f6fb;font-family:MiSans,sans-serif}.frame{background:radial-gradient(ellipse at 50% 40%,#0b1925 0%,#000 74%)}.top{position:absolute;top:55px;left:130px;right:130px;font-size:26px;color:#a4bace;display:flex;justify-content:space-between;align-items:center}.top i{width:56px;height:6px;background:#233341;display:inline-block;margin-right:8px;border-radius:4px}.top i.done{background:#69e9de}.frame .h1{text-align:center;font-size:78px;margin-top:125px}.art{position:absolute;top:276px;left:235px}.src{position:absolute;top:717px;left:0;right:0;text-align:center;color:#96aac0;font-size:28px}</style>';
 const ends=[0,3,6,10,13,16,20];
 for(let n=ends[section-1]+1;n<=ends[section];n++){
  const cue='l'+('0'+n).slice(-2), at=f=>EDU.t(cue,f),frame=document.createElement('div');
  frame.className='frame';
  const badge=n===15||n===16?T('论文实验','STUDY'):n===4||n===17||n===18||n===19?'LLM AS A JUDGE':T('教学示例','EXAMPLE');
  frame.innerHTML='<div class="top eyebrow"><div>'+Array.from({length:6},(_,i)=>'<i class="'+(i<section?'done':'')+'"></i>').join('')+'</div>'+badge+'</div><div class="h1">'+T(...titles[n])+'</div><svg class="art" viewBox="0 0 1450 400" width="1450" height="400">'+flow(n)+'</svg>'+(facts[n]?'<div class="src">'+facts[n]+'</div>':'');
  el.appendChild(frame);EDU.in(frame,at(0),{d:.32,y:12});
  frame.querySelectorAll('.beat').forEach((g,j,gs)=>EDU.in(g,at(.05+j*.63/gs.length),{d:.4}));
  if(n!==ends[section])EDU.out(frame,EDU.end(cue),{d:.27});
 }
}