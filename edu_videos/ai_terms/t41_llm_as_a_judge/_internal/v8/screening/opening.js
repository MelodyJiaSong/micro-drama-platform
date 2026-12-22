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
