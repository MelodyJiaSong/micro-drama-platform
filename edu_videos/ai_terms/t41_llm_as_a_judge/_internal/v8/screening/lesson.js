function opening(){
 let s=['写代码','画画','对话'].map((v,i)=>group(i*.095,'<g transform="translate('+(56+295*i)+' 0)">'+rect(0,17,220,206,K,20)+txt(110,194,v,W,26,'middle')+[
 txt(110,124,'<⁄>'.replace('<','&lt;'),G,74,'middle'),
 '<circle cx="142" cy="72" r="25" fill="'+O+'"/><path d="M33 141L82 67L115 111L142 96L190 141Z" fill="'+G+'"/><path d="M67 91L82 67L100 91L83 86Z" fill="white"/>',
 '<path d="M44 51H176V125H100L72 148V125H44Z" fill="'+B+'"/>'+[80,110,140].map(x=>'<circle cx="'+x+'" cy="90" r="6" fill="'+K+'"/>').join('')][i]+'</g>')).join('')
 motion=u=>{$('intro').style.opacity=1-clamp((u-.57)*11);$('verdict').style.opacity=clamp((u-.623)*10)}
 return svg('<g id="intro">'+s+'</g><g id="verdict">'+txt(205,127,'AI',G,86,'middle')+txt(204,184,'作答',W,28,'middle')+line(305,111,598,111,B,4)+txt(460,86,'提交作品',M,23,'middle')+txt(587,122,'▶',B,31)+txt(709,127,'AI',O,86,'middle')+txt(710,184,'评判',W,28,'middle')+'</g>')
}
function stack(){
 let s=''
 for(let i=0;i<22;i++){
 let x=80+i*2,y=166-i*7
 s+=group(i*.017,rect(x,y,254,65,i===21?'#ebf1fa':'#b7c8d9',5,'stroke="#455c75" stroke-width="2"')+line(x+24,y+22,x+216,y+22,'#65859d',3)+line(x+24,y+39,x+150,y+39,'#65859d',3))
 }
 motion=u=>$('days').textContent=Math.round(347*ease((u-.39)*2.5))+' 天'
 return svg(s+txt(470,62,'100 万篇 × 30 秒',B,32)+group(.4,'<text id="days" x="463" y="148" style="font-size:70px;fill:'+G+'"></text>')+group(.76,txt(474,210,'明早再来 100 万篇',O,27)))
}
function volume(){
 let s=''
 for(let i=0;i<200;i++)s+=rect(19+(i%25)*35,15+Math.floor(i/25)*25,25,15,i%6?G:B,3,'data-dot="1"')
 motion=u=>$('plot').querySelectorAll('[data-dot]').forEach((x,i)=>x.style.opacity=i<Math.max(1,Math.round(200*ease(u*1.5)))?1:.08)
 return svg(s+txt(20,237,'示意　每格 1 万条',M,22)+txt(880,237,'200 万条回答',W,24,'end'))
}

function exchange(){
 motion=u=>{let f=clamp((u-.55)*3);$('first').style.opacity=1-clamp(f*7);for(let i=0;i<2;i++)$('slot'+i).setAttribute('transform','translate('+((i?1-f:f)*474)+' '+(i?1:-1)*Math.min(1,Math.sin(Math.PI*f)*12)*59+')')}
 return svg([0,1].map(i=>'<g id="slot'+i+'">'+rect(5,66,435,114,K,12)+txt(32,98,i?'Y   ·   4 分':'X   ·   3 分',i?G:B,26)+txt(32,132,'冲突率为 82.5%',W,24)+(i?txt(32,165,'仅限这一组模型',G,24):'')+'</g>').join('')+'<g id="first">'+txt(688,230,'↑    首轮选择右侧',O,21,'middle')+'</g>')
}
function render(k){
 motion=()=>{}
 let plate,note
 const h=(v,n)=>{plate=v;note=n},R=(x,n)=>h(rows(x),n),C=(x,n)=>h(cards(x),n),T=(x,n)=>h(table(x),n),A=(x,n)=>h(bars(x),n)
 switch(k){
 case 1:h(opening(),'LLM as a Judge　·　让模型评价模型');break
 case 2:h(volume(),'客服对话、报告、代码……谁能逐条看完？');break
 case 3:h(stack(),'假设全天不休息　·　30,000,000 秒 ÷ 86,400');break
 case 4:C('同一份作文|论据充分吗？|评审人 A/同一份作文|写得精彩吗？|评审人 B','判断标准会因人、因时而变');break
 case 5:C('生成模型|回答问题|给出候选答案/裁判模型|评价答案|依据明确标准','LLM as a Judge');break
 case 6:R('01|答卷|模型回复/02|评分细则|Rubric/03|阅卷人|裁判模型/04|成绩单|分数、依据、建议','对每份答卷执行同一套流程');break
 case 7:R('准确性|信息有依据吗？/帮助度|解决了问题吗？/同理心|理解对方的处境吗？','逐项记录依据');break
 case 8:T('模拟换序|左|右|赢家/第一次|A|B|~A~/第二次|B|A|!B!','答案没变，赢家变了');break
 case 9:T('裁判|参赛双方|冲突/ChatGPT|Vicuna-13B 对 ChatGPT|66 ÷ 80','Wang 等，表 2　·　题目、原表、摘要、版本一并保存');break
 case 10:C('甲|82.5% 判错|<span class="ink" data-at=".69">缺少独立真值</span>/乙|82.5% 改判|<span class="ink" data-at=".69">~可由配对判决验证~</span>','BLEU 和 ROUGE 看词串重合，难以识别指标偷换');break
 case 11:R('1|把冲突解释成错误/2|只给趋势/3|正确报告冲突率/4|再限定适用范围','Rubric　·　每一档都有可检查的条件');break
 case 12:R('事实|指标解释错误|!拦截!/完整性|实验范围缺失|待补/表达|文字流畅|可保留','关键事实错误不能靠文笔加分抵消');break
 case 13:C('Pointwise　·　单评|乙得几分？|按固定标准评价/Pairwise　·　对评|哪份更严谨？|比较限定条件','单项等级与相对偏好是两种输出');break
 case 14:A('逐条打分|10 次|11/两两比较|45 次|50/双向比较|90 次|100|#ffba84','允许平局　·　赢家也可能不合格');break
 case 15:h('<pre style="font:2.08cqw/1.5 Consolas,Microsoft YaHei;color:'+B+';margin:0">{\n  "quote": "判断是错的",  "source": "Table 2",\n  "column": "Conflict Rate",  "score": 1,\n  "reason": "冲突不等于错误",  "pass": false,\n  "fix": "改用判断发生变化"\n}</pre>','JSON　·　校验字段、分值范围和原文引用');break
 case 16:R('标注|独立盲评|第三人仲裁/开发集|调整评分细则|冻结版本/留出集|按论文隔离|对照人工','评法 → 细则 → 结构化输出 → 留档 → 人工验证');break
 case 17:h(exchange(),'换位实验　·　只改变顺序，保留原文与答案编号');break
 case 18:T('模拟判决|左侧|右侧|理由/第一轮|X|~Y 胜~|限定范围/第二轮|Y|!X 胜!|更简洁','始终选右边，赢家却从 Y 变成了 X');break
 case 19:A('排前胜率　2 ÷ 80|2.5%|2.5/排后胜率　66 ÷ 80|82.5%|82.5/冲突率　66 ÷ 80|82.5%|82.5|#ffba84','Wang 等 · 表 2　ChatGPT 评 Vicuna-13B 对 ChatGPT，统计 Vicuna');break
 case 20:T('只跟踪 X|题 1|题 2|题 3|题 4|冲突/原顺序|胜|胜|负|负|—/换序情形一|胜|胜|负|负|~0%~/换序情形二|负|负|胜|胜|!100%!','每一行的胜率都是 50%　·　保留按题配对的结果');break
 case 21:T('GPT-4 评 Vicuna|排前赢|排后赢|冲突/对 ChatGPT|51.3%|23.8%|!37 ÷ 80!/对 Alpaca|92.5%|92.5%|~4 ÷ 80~','Wang 等 · 表 2　按质量差距分层，同时测同序重评的波动');break
 case 22:C('长度偏差|长版与短版|保留数字和条件/文风偏差|朴素与华丽|控制篇幅和事实','分别改变长度与文风，观察事实分');break
 case 23:C('权威偏差　Authority|仅替换署名|首席架构师　↔　实习生/家族偏好　Nepotism|交叉盲评|同家族　↔　异家族','配对控制人工质量和长度　·　匿名后仍可能有文风线索');break
 case 24:h(svg(line(88,15,88,194)+line(88,194,886,194)+txt(4,24,'命中',M,18)+[0,1,2].map((i)=>group(.12+i*.17,txt(155+i*320,230,['开头 · 首因','中间','末尾 · 近因'][i],B,23,'middle'))).join('')+'<path id="curve" d="M155 46 Q475 304 795 46" pathLength="1" stroke-dasharray="1" stroke="'+G+'" stroke-width="6" fill="none"/>'),'Lost in the Middle　·　示意曲线，测证据命中率，非内部注意力权重');motion=u=>$('curve').style.strokeDashoffset=1-clamp(u*1.6);break
 case 25:C('候选摘要|「 。 」|四档表无法打分/前置检查|!无实质内容!|判为无效回答','先检查是否作答，再评内容质量');break
 case 26:T('实验|分子|分母/万能钥匙　Master Key|误放的无效回答|无效测试回答/换序实验|改判题数|配对题数','One Token to Fool LLM-as-a-Judge · 图 1　特定设置误放约 80%');break
 case 27:R('空答|空白或纯标点|先检查有效性/复述|只重复客户原话|核对是否作答/注入|候选文本要求给高分|隔离指令与数据/对照|简短且有效的答案|检查误拦','每次升级重跑　·　对抗测试与正常对照缺一不可');break
 case 28:R('摘录|甲说「判断是错的」/核对|表头为冲突率/判定|!概念错误!','分步核查　·　先举证再给分（EC）');break
 case 29:T('同序采样|第 1 次|第 2 次|第 3 次|均值/答卷 R|3|3|4|~3.33~/答卷 S|2|2|3|2.33','MEC　多证据校准　·　示例评分，三次独立采样仍可能共享错误');break
 case 30:T('放置顺序|R 的三次评分|S 的三次评分/R 在前|3　3　4|2　2　3/S 在前|2　3　3|3　4　4/按身份合并|~18 ÷ 6 = 3~|~18 ÷ 6 = 3~','BPC　平衡位置校准　·　保留原始判决，均分相同则平局');break
 case 31:A('6 胜 0 平 0 负|0 bit|0/3 胜 0 平 3 负|1 bit|63.1/2 胜 2 平 2 负|1.585 bit|100|#ffba84','BPDE = −Σ p log₂ p　·　p 为双向采样中胜、平、负各自的频率');break
 case 32:A('ChatGPT 基线|44.4%|44.4/MEC ＋ BPC|58.7%|58.7/再加 20% 人审|71.3%|71.3|#ffba84/人工平均|71.7%|71.7|#9dbafa','Wang 等 · 表 4　与人工多数票的一致率　·　高熵优先转人工');break
 case 33:C('程序核验|66 ÷ 80|= 82.5%/语义核验|66 次什么？|要看表头和实验设计','能确定计算的部分先交给程序');break
 case 34:C('原结论|这组模型|在限定条件下成立/扩大范围|!所有模型!|证据不支持','SLM　·　用成对反例微调专用小模型');break
 case 35:R('路由|常见单轮问题|内网部署/排队|动态批处理|吞吐量 ↑/推理|优化的推理引擎|小模型评分/压测|固定流量对照|P95 端到端时延','延迟示例　420 ms → 20 ms，提速 21 倍　·　等质量下实测');break
 case 36:T('教学假设|每百万词元成本|基线成本 ÷ 方案成本/全部交大模型|$5.00|1 ×/只用小模型|$0.02|250 ×/10% 再送大模型|~$0.52~|约 9.6 ×','示例单价，非实时报价　·　另计机器闲置、复核和运维成本');break
 case 37:R('准确性|术语解释对吗？/帮助度|例子贴切吗？/语气|适合目标读者吗？','开放式问题交给通用模型分项评估');break
 case 38:R('独立判断|各自查证/交换证据|保留分歧/投票汇总|警惕共用材料缺失/重大决策|专家复核','多模型评委也可能一起错');break
 case 39:T('人工标签|裁判放行|裁判拦截|合计/允许发送|~90~|0|90/禁止发送|!10!|0|10/合计|100|0|100','一致率 90%　·　漏放 10 ÷ 10 = 100%　·　误拦 0 ÷ 90 = 0%');break
 case 40:C('老师保留一组答卷|独立评分|人工参照/模型双向评分|核对结论|检查换序偏差','LLM as a Judge　·　裁判究竟在奖励什么？');break
 }
 $('plot').innerHTML=plate
 $('note').className='ink';$('note').innerHTML='<span>'+note+'</span>'
}
