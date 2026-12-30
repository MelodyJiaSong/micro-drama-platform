function draw(D,k=-1) {
const can=document.querySelector('canvas'),c=can.getContext('2d'), PI=Math.PI, tau=2*PI
let seed=1216;function r(){return (seed=seed*16807%2147483647)/2147483647}
const group=D.steps[k], overview=k<0, water='#082634', gold='#ffdb98',paper='#fcf1d8',jade='#8ddbc5',blue='#9be7fc'
function grad(x,y,b,e,h,j){let g=c.createLinearGradient(x,y,b,e);g.addColorStop(0,h);g.addColorStop(1,j);return g}
function box(x,y,w,h,b,a=0){c.beginPath();c.roundRect(x,y,w,h,a);c.fillStyle=b;c.fill()}
function circ(x,y,u,v,f,s,l=1){c.beginPath();c.ellipse(x,y,u,v,0,0,tau);if(f){c.fillStyle=f;c.fill()}if(s){c.strokeStyle=s;c.lineWidth=l;c.stroke()}}
function trail(p,f,l,d=[]){c.beginPath();c.setLineDash(d);for(let v of p)c.lineTo(...v);c.strokeStyle=f;c.lineWidth=l;c.stroke();c.setLineDash([])}
function tex(s,x,y,n,b=paper,a='center',w=500,font='Microsoft YaHei'){c.font=w+' '+n+'px "'+font+'"';c.textAlign=a;c.textBaseline='middle';c.fillStyle=b;c.fillText(s,x,y)}
function oct(x,y,w,d=0){return Array.from({length:9},(_,i)=>[x+w*Math.cos(PI*(i+.5)/4),y+w*.5*Math.sin(PI*(i+.5)/4)+d])}
function poly(p,f,s,l){c.beginPath();for(let v of p)c.lineTo(...v);c.closePath();c.fillStyle=f;c.fill();if(s){c.strokeStyle=s;c.lineWidth=l;c.stroke()}}
c.save();c.lineJoin=c.lineCap='round'
box(0,0,1920,1080,grad(0,0,1460,1060,'#113e46','#061a29'))
c.beginPath();c.rect(0,0,1466,1080);c.clip();c.translate(12,7);c.scale(.701,.675)
for(let [x,y] of [[350,338],[1380,750],[610,1090],[1374,1320],[1550,280]]){let g=c.createRadialGradient(x,y,0,x,y,490);g.addColorStop(0,'#19b39d37');g.addColorStop(1,'#20acb000');box(x-500,y-500,1000,1000,g)}
for(let i=0;i<4600;i++){let x=r()*2150,y=r()*1540;trail([[x,y],[x+r()*26,y]],'rgba(176,236,217,'+(r()*.10)+')',.7+r()*1.3)}
function pad(x,y,t=15,br=false){circ(x,y+3,t,.52*t,'#031b22aa');circ(x,y,t,t*.51,br?'#bc7342':'#237466',br?'#ffdda0':'#579a77',1.3);let a=r()*tau;for(let i=0;i<6;i++){a+=tau/6;trail([[x,y],[x+t*.8*Math.cos(a),y+t*.41*Math.sin(a)]],br?'#edb372':'#75b38177',1.2)}circ(x,y,2.3,1.6,br?'#ffe796':'#91c695')}
function flower(x,y){for(let j=-2;j<=2;j++){c.save();c.translate(x,y);c.rotate(.52*j);circ(0,-7,4,10,j%2?'#f4b1af':'#ffe0cc');c.restore()}circ(x,y,5,3,'#f5c066')}
for(let [x,y,n]of [[554,1110,24],[670,1193,32],[760,960,26],[797,820,14],[752,658,11],[979,1040,22],[1414,1134,9],[1800,675,16],[1160,432,18],[1764,1146,8],[1620,560,11],[820,300,7],[706,436,14],[1320,481,9],[1220,761,13],[1511,305,7],[385,326,6],[370,535,7],[206,1270,9],[1527,1320,9]]){
 for(let j=0;j<n;j++)pad(x+(r()-.5)*135,y+(r()-.5)*77,8+r()*14);flower(x+4,y-9)}
function road(p,size=33){trail(p.map(([x,y])=>[x,y+14]),'#041c26',size+10);trail(p,'#6d766d',size+5);trail(p,'#a49c80',size);trail(p,'#6c7467',size-6);trail(p,'#918e77',size-7,[19,2])}
road([[-60,1470],[720,1080]],42);road([[1792,528],[2120,364]],44)
const g=D.guards
function stand(x,y,h=68,land=false){
 let v=land?'#65835b':'#74817b'
 circ(x,y+18,h*1.2,h*.59,null,'#9edbc035',3)
 for(let i=16;i>=0;i-=8)poly(oct(x,y,h,i),i?'#435659':v,i?'#667373':'#d4c6a1',2)
 poly(oct(x,y,h*.83),v,'#bdc2a8',1.4)
 if(land)for(let j=0;j<44;j++){let u=x+(r()-.5)*h*1.5,b=y+(r()-.5)*h*.58;trail([[u,b],[u+4,b-6]],'#abc38477',3)}
}
for(let ps of [[[576,752],[352,864],g[0]],[[1776,1016],[1584,920],g[1]],[[992,1280],[1232,1400],g[2]],[[1472,488],[1696,384],g[5]]]){road(ps);for(let p of ps)stand(...p)}
stand(...g[3],138,true);stand(...g[4],153,true);stand(1024,912,75);stand(784,216,38)
for(let [x,y,a,b]of [[216,380,330,438],[540,440,644,388],[220,606,326,554],[750,328,884,396],[770,468,985,362],[1068,422,1192,484],[670,522,728,493],[850,530,1110,660],[1180,596,1268,640],[1298,806,1398,756],[1500,624,1604,676],[1620,633,1780,553]]){
 let n=Math.ceil(Math.abs(a-x)/19)
 for(let i=0;i<=n;i++){let X=x+i*(a-x)/n,Y=y+i*(b-y)/n;poly([[X-10,Y],[X+10,Y],[X+10,Y+35],[X,Y+42],[X-10,Y+35]],grad(X-10,Y,X+10,Y,'#a8beb6','#526668'));poly(oct(X,Y,11),'#ddd9be','#f4eecf',1)}}
for(let [x,y]of [[604,580],[688,1048],[750,1008],[800,677],[1276,900],[1360,935],[1488,912],[1568,724],[950,465],[984,442],[1208,1008],[1222,875],[1046,489],[1610,1072],[880,945],[894,1012],[695,842]]){box(x-10,y,20,34,'#80968c');poly(oct(x,y,11),'#e6dbb9')}
for(let [x,y,a,b]of [[724,1080,966,960],[968,900,842,839],[684,534,754,489],[1808,680,1760,648],[1465,1152,1620,1075],[1620,1075,1748,1020],[450,496,561,550],[612,431,757,360],[1120,726,1248,655],[901,412,1008,356],[780,328,898,269],[1296,581,1472,488],[1037,440,1280,559],[1277,438,1392,424]]){
 let n=Math.ceil(Math.abs(a-x)/22)
 for(let i=0;i<=n;i++)pad(x+i*(a-x)/n,y+i*(b-y)/n,17)}
const rows=D.steps.slice(1,22);for(let a of rows)trail(a.path,'#91eacf47',3.5,[6,10])
for(let [x,y]of [[864,844],[1072,728],[688,536],[416,672],[1184,1008],[1600,816],[1280,656],[1460,913],[1232,1032],[1440,1056],[1216,896],[1552,728],[912,408],[834,449],[1008,776],[1104,728],[1450,668]])pad(x,y,19,true)
function line(p,col){
 trail(p,'#051b29a1',10);trail(p,col,4.5)
 for(let [[x,y],[u,v]]of p.slice(1).map((a,i)=>[p[i],a])){
 let len=Math.hypot(x-u,y-v);if(len<110)continue
 c.save();c.translate((x+u)/2,(y+v)/2);c.rotate(Math.atan2(v-y,u-x));poly([[10,0],[-9,-8],[-6,0],[-9,8]],col);c.restore()}}
if(overview){line(rows[0].path,gold);trail([[1024,912],[1792,528]],'#081a2ddb',12);trail([[1024,912],[1792,528]],blue,6,[15,10])}
else {if(k>=22){trail([[1024,912],[1792,528]],'#d3d9c0',32,[28,3])}line(group.path,gold)}
function label(x,y,s,b=paper,n=25){let w=s.length*n+30;box(x-w/2,y-24,w,47,'#04222ded',10);tex(s,x,y,n,b,'center',600)}
for(let [i,[x,y]] of g.entries()){
 let done=!overview&&k>[4,9,10,13,15,17][i]
 let b=done?'#91b4ab':gold
 circ(x,y,34,34,'#052734',b,3);circ(x,y,28,28,done?'#37545a':'#e4bc75')
 tex(('0'+(i+1)).slice(-2),x,y+1,29,done?'#b4d2c8':'#102d37','center',700,'Georgia')
 if(done)trail([[x-24,y+24],[x+24,y-24]],'#f8ead7',3)
}
for(let [x,y]of [[784,216],[1808,680],[1392,424],[1024,912]]){poly([[x,y-16],[x+16,y],[x,y+16],[x-16,y]],'#f8edd6','#01303a',3)}
label(790,155,'白玉观音');label(1860,618,'裂柱 · 雪莲子',paper,23);trail([[1837,644],[1814,665]],jade,2);flower(1776,684);label(1302,369,'五灵符')
label(913,1084,'八角台',jade);trail([[953,1058],[1008,934]],jade,2)
label(1516,737,'东岔口',jade,22);label(342,1194,'入口石堤',gold)
label(1888,333,'桃林出口',gold)
if(overview){label(1230,555,'升桥后通行',blue,22);trail([[1282,581],[1378,729]],blue,2);label(342,360,'隔水断开',blue,21)}
if(!overview){let [x,y]=group.path.at(-1);circ(x,y,46,46,null,'#fff3c8',3);circ(x,y,51,51,null,'#fff3c86f',3);if(group.path.length>1){let [u,v]=group.path[0];circ(u,v,8,8,'#fff2d2','#102638',2)}}
c.restore();c.save()
box(0,0,1466,104,grad(0,0,0,104,'#051a29e6','#051a2900'))
tex('仙 灵 岛   /   荷 叶 水 阵',46,47,26,paper,'left',600,'SimSun')
tex('实机俯视    ·    画面上方为观音一侧',1416,47,19,'#b0d4c9','right')
box(0,1004,1466,76,'#061c28e8')
for(let [i,h] of ['青叶连步','褐叶移动','石像顺序','实机路径',overview?'升桥方向':'升桥方向'].entries()){
 let x=54+i*285,y=1042
 if(i<=1)pad(x+15,y,18,!!i)
 else if(i===2){circ(x+10,y,16,16,gold);tex('1',x+10,y,18,water)}
 else trail([[x-10,y],[x+36,y]],i===3?jade:blue,4,i===3?[4,7]:[12,6])
 tex(h,x+56,y+1,22,'#d2e4df','left')
}
box(1466,0,454,1080,'#081f29');box(1466,0,2,1080,'#b4965f9c')
const X=1510
function left(s,y,n,f=paper,w=400){tex(s,X,y,n,f,'left',w)}
function rule(y){box(X,y,365,1,'#95b3ab55')}
function para(s,y,n=22){let row='';for(let v of s){c.font=n+'px "Microsoft YaHei"';if(c.measureText(row+v).width>361&&!('，。！、'.includes(v))){left(row,y,n,'#d5e6e0');y+=n+13;row=''}row+=v}left(row,y,n,'#d5e6e0')}
if(overview){
 left('EP 03      /      场 面 调 度',54,20,jade,500);left('六像迷宫',125,54,paper,700);left('先认路，再认出走过的路。',192,24,'#c5d8d1')
 rule(234)
 for(let [j,[q,m]] of [['入口','试青叶，过暗砖，踏褐叶'],['01','西侧折堤，绕回东岔口'],['岔口','取雪莲子，重见空莲蓬'],['02','换叶绕行，登东折堤'],['03','南侧折堤，北返见观音'],['04','绕柱墙，上方大台落锤'],['05','隔水换叶，锤柄开裂'],['06','过藏符支路，最后断锤'],['出口','重踩砖心，升桥入桃林']].entries()){
 let y=283+j*61;left(q,y,23,gold,600);tex(m,X+77,y,22,paper,'left')}
 rule(829);para('六尊石武士同高约 3.25 米。观音是路标，留在原处。',874)
 para('蓝虚线只标升桥方向。实拍前段保留水面，不提前露桥。',969,21)
} else {
 left('水 阵 走 位     /     '+String(k+1).padStart(2,'0')+'   ·   24',55,20,jade,600)
 left(group.title,126,group.title.length>7?35:41,paper,700)
 left(group.area,196,22,gold)
 rule(238);para(group.note,291,24)
 rule(483);left('石武士',535,21,jade,600)
 for(let i=0;i<6;i++){let b=k>[4,9,10,13,15,17][i],x=X+27+i*60;circ(x,601,21,21,b?'#31565a':gold);tex(i+1,x,601,21,b?paper:water);if(b)trail([[x-18,618],[x+18,584]],paper,2)}
 left('斜线标记已碎的石像',664,20,'#bcd3cb')
 rule(713);left('金线为本段路线，圆环为落点。',763,22)
 left(k<22?'桥未升起，出口仍然隔水。':'石柱已接成桥，朝右上方走。',819,22,blue)
 rule(906);left(k>=23?'停在林中，未见人影':'下一段',950,20,jade)
 if(k<23)left(D.steps[k+1].title,1010,30,paper,600)
}
c.restore();return can.toDataURL('image/jpeg',.945).split(',')[1]}
