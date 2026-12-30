async (cfg)=>{
const {a,b,r,title,n,note,global}=cfg, c=document.querySelector("canvas"), ctx=c.getContext('2d')
const img=async src=>{let m=new Image;m.src=src;await m.decode();return m}
const pic=await img(a), atlas=await img(b)
const gold='#EBC67F', txt='#FAF7EF', muted='#A8BDBB', jade='#83D7C6', bg='#10282F', edge='#365158'
function rect(x,y,w,h,col){ctx.fillStyle=col;ctx.fillRect(x,y,w,h)}
function line(points,col,wd=2,fill=false){ctx.beginPath();for(const [x,y] of points)ctx.lineTo(x,y);ctx.strokeStyle=col;ctx.lineWidth=wd;if(fill){ctx.closePath();ctx.fillStyle=fill;ctx.fill()}ctx.stroke()}
function dot(x,y,r,color){ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fillStyle=color;ctx.fill()}
function text(x,y,t,sz,col=txt,bold=500,align='left',mw=1780){
ctx.font=bold+' '+sz+'px "Microsoft YaHei", sans-serif';ctx.textAlign=align;ctx.fillStyle=col;ctx.textBaseline='middle';ctx.fillText(t,x,y,mw)}
function v(p){return [p[0],-p[1]]}
function coord(p){return '('+p.map(u=>u.toFixed(1)).join(', ')+')'}
rect(0,0,1920,1080,bg)
if(global){
 text(60,60,'仙灵岛    /    荷叶水阵',48,txt,700);text(1860,60,'共用布景    ·    正北朝上    /    内部审看',27,jade,500,'right')
 ctx.drawImage(atlas,0,0,1968,1620,64,117,1124,925)
 let pos=t=>[626+(t[0]-1)*1124/164,579.5-(t[1]-10)*1124/164]
 for(let [k,u] of Object.entries(cfg.anchors)){
 let [x,y]=pos(u)
 if(k.startsWith('石像')){dot(x,y,22,bg);text(x,y,k.slice(-1),28,gold,700,'center');continue}
 if(k=='桥头岸'||k=='东岔')continue
 let q=k==='桃林'?-1:1,offset=(k==='观音'||k==='林口'||k==='堤头'||k==='符叶')?-34:39
 if(k=='观音')offset=31
 if(k==='双青叶')offset=-34
 let w=29*k.length+28
 rect(x-w/2,y+offset-18,w,36,'#0F3039EF');text(x,y+offset,k,24,txt,600,'center')
 }
 text(1252,161,'六像与归路',40,txt,700)
 let labels=[['起','沿青叶走到八角台，四砖仍暗。'],['01','从西口乘褐叶绕柱，击碎第一尊。'],['回环','摘走莲子，回到同一根裂柱。'],['02  03','换水道，先东折堤，再南折堤。'],['白玉','认出观音，停锤。她始终在原处。'],['04  05','两座宽台隔水，必须回到换叶口。'],['06','东北堤断锤，两截留在石台。'],['开路','折返砖心，白柱升起，通往桃林。']]
 labels.forEach(([k,t],i)=>{let y=260+i*81;line([[1254,y-39],[1860,y-39]],edge);text(1255,y,k,23,gold,700);text(1360,y,t,26,txt,500,'left',505)})
 text(1252,935,'六尊石像高 3.25 m     /     少年站高 1.78 m',24,jade)
 text(1252,993,'沿用实机地标，尺寸与岸线为拍摄估算。',23,muted)
 return c.toDataURL('image/png').split(',')[1]
}
let t=r.view, memo=t.slot==='回忆', scope=cfg.angle
text(48,52,'荷叶水阵',36,txt,700);text(273,53,'EP 03     /     空间审看',25,jade,600)
text(1871,53,String(n).padStart(2,'0')+'   /   95      ·      '+r.shot.toUpperCase().replace('_','   '),27,gold,650,'right')
rect(48,94,1824,2,edge);ctx.drawImage(pic,48,127,1224,688.5)
rect(1302,127,570,688,'#19363E')
text(1328,165,'俯视机位',27,txt,650);text(1848,165,'北 ↑',23,muted,500,'right')
let x=1328,y=202,w=517,h=382
let [p,q]=[r.eye,r.target].map(v), aim=v(t.p),d=Math.hypot(p[0]-q[0],p[1]-q[1])
let scale=Math.min(w,h)*.68/Math.max(4,d*1.4,Math.hypot(aim[0]-q[0],aim[1]-q[1])*2)
let cx=(p[0]+q[0])/2,cy=(p[1]+q[1])/2
function project(a){return [x+w/2+(a[0]-cx)*scale,y+h/2+(a[1]-cy)*scale]}
ctx.save();ctx.beginPath();ctx.rect(x,y,w,h);ctx.clip()
rect(x,y,w,h,'#82AFB7');let [mx,my]=project([1,-10])
ctx.drawImage(atlas,x,y,w,h)
let ang=Math.atan2(q[1]-p[1],q[0]-p[0]),a0=Math.atan(18/r.lens),reach=Math.max(85,d*scale*1.32)
let pos=project(p), ray=theta=>[pos[0]+reach*Math.cos(theta),pos[1]+reach*Math.sin(theta)]
line([pos,ray(ang-a0),ray(ang+a0),pos],'#9B6924',2,'#FFDE7755');line([pos,project(q)],'#815819',3)
dot(...pos,12,bg);dot(...pos,7,gold);dot(...project(aim),12,txt);dot(...project(aim),8,n===50?'#BC712C':'#1B60CE')
ctx.restore()
text(1329,620,'金色为相机朝向     ·     '+(n===50?'客栈回忆':'蓝点为少年'),22,muted)
text(1329,682,r.size+'   /   '+r.lens+' mm',31,txt,650);text(1329,735,scope,27,jade)
text(1329,785,'机位高 '+r.eye[2].toFixed(2)+' 米   ·   水平距离 '+d.toFixed(2)+' 米',21,muted)
text(49,877,title,38,txt,700,'left',1224);text(1872,878,(memo?'回忆   /   ':'')+t.support+(n===50?'':'    ·    已破 '+t.down+' / 6'),29,gold,550,'right')
text(49,948,note,31,txt,500,'left',1824)
line([[48,995],[1872,995]],edge)
text(49,1036,'蓝色  少年      绿叶  固定      褐叶  移动      暗灰  石武士      红色  锤头',23,muted)
text(1872,1036,'仅供审看    /    位置参考原图不带标注',22,jade,550,'right')
return c.toDataURL('image/png').split(',')[1]
}