async (scene)=>{
 const can=document.createElement('canvas');can.width=1280;can.height=720;
 const c=can.getContext('2d'),pi=Math.PI;
 const {background:plate,actors,beat,key,cam}=scene;
 const bg=new Image();bg.src=window[scene.url];await bg.decode();
 const sw=bg.width,sh=bg.height;
 let w=Math.min(sw,sh*16/9), h=w*9/16;
 let x=(sw-w)/2,y=(sh-h)/2;
 let v=cam=='close'?1.52:cam=='mid'?1.18:cam=='door'?1.85:1;
 if(plate===88||plate===90){v=1.99;x=0;y=(sh-h/v)*.62}
 else {x=(sw-w/v)*.5;y=(sh-h/v)*.53}
 if(plate===33){v=1.72;x=sw-w/v;y=(sh-h/v)*.58}
 if(scene.clean){c.drawImage(bg,x,y,w/v,h/v,0,0,1280,720);return can.toDataURL('image/png').split(',')[1]}
 c.filter=(plate>=88?'brightness(.83) saturate(.78)':'brightness(.81) saturate(.74)')+' blur(1.1px)';
 c.drawImage(bg,x,y,w/v,h/v,-4,-4,1288,728);c.filter='none';
 let haze=c.createLinearGradient(0,0,0,720);haze.addColorStop(0,'#07182615');haze.addColorStop(.65,'#171e2c10');haze.addColorStop(1,'#070f22a6');c.fillStyle=haze;c.fillRect(0,0,1280,720)
 const inks={1:[38,147,214],2:[238,173,48],3:[119,82,141],4:[56,182,183],5:[126,177,94],6:[168,174,173],16:[200,104,84],17:[248,187,77],18:[67,174,151],20:[160,101,183]};
 const col=(n,t=1,b=0)=>'rgb('+inks[n].map(i=>Math.min(255,Math.round(i*t+b))).join(',')+')';
 function shade(n,r){let g=c.createLinearGradient(-r,0,r,0);for(let [x,a,b] of [[0,.46,8],[.1,.78,8],[.31,1,0],[.64,1,0],[.88,.72,2],[1,.52,8]])g.addColorStop(x,col(n,a,b));return g}
 function path(s,fill,stroke=null,l=1){let p=new Path2D(s);if(fill){c.fillStyle=fill;c.fill(p)}if(stroke){c.strokeStyle=stroke;c.lineWidth=l;c.stroke(p)}}
 function oval(x,y,w,h,fill,a=0){c.beginPath();c.ellipse(x,y,w,h,a,0,2*pi);c.fillStyle=fill;c.fill()}
 function line(p,q,col,r){c.beginPath();c.moveTo(...p);c.lineTo(...q);c.strokeStyle=col;c.lineWidth=r;c.lineCap='round';c.stroke()}
 function limb(n,a,b,r,z){let h=Math.hypot(a[0]-b[0],a[1]-b[1]);c.save();c.translate(...a);c.rotate(Math.atan2(a[0]-b[0],b[1]-a[1]));path('M-'+r+' 0 Q0 -'+r*1.85+' '+r+' 0 L'+z+' '+h+' q-'+z+' '+z*1.8+' -'+2*z+' 0Z',shade(n,r),col(n,.48),1.3);c.restore()}
 function jug(x,y,r,a,lid){c.save();c.translate(x,y);c.rotate(a);c.scale(r,r)
  path('M-8 -10 C-16 -29 -35 -11 -20 19 L-16 33',null,'#845e40',6);path('M-8 -10 C-16 -29 -35 -11 -20 19 L-16 33',null,'#f6efda',3.5);
  let g=c.createLinearGradient(-25,0,25,0);g.addColorStop(0,'#8b7663');g.addColorStop(.35,'#fffdf1');g.addColorStop(.64,'#eee9d6');g.addColorStop(1,'#997f68');
  path('M-12 -27 Q0 -5 -20 23 Q-34 50 -12 60 L-15 65 Q0 70 15 65 L12 60 Q34 50 20 23 Q0 -5 12 -27Z',g,'#604431',1.6)
  oval(0,-27,12,3,'#46342a');if(lid){oval(0,-28,12,4,'#fff9ee');oval(0,-32,4,4,'#fffefa')}c.restore()}
 function sword(x,y,r,a,glow=true){c.save();c.translate(x,y);c.rotate(a);c.scale(r,r)
 if(glow){c.shadowColor='#72dfff';c.shadowBlur=22}
 path('M-140 -8 L229 -8 L268 0 L229 8 L-140 8Z','#f6ffff','#acc6cd',1);path('M-140 0 L268 0 L229 8 L-140 8Z','#93bdca');line([-210,0],[-143,0],'#902f21',16);line([-143,-26],[-143,26],'#e6b365',9);oval(-216,0,12,12,'#c39755');c.restore()}
 if(beat==='影'||beat==='追影'){c.save();c.globalAlpha=.84;c.filter='blur(6px)';path('M-20 220 Q180 430 462 349 Q590 302 704 424 L804 410 L765 449 L865 466 L824 501 Q708 483 615 461 Q514 385 360 445 Q110 460 -10 302Z','#031321');c.restore()}
 const flying=['跃起','踏剑','失衡','站稳','穿云','加速','入洞','俯冲'].includes(beat)
 if(flying||['唤剑','破石','回旋','助跑','撞壁','坠落','伸手'].includes(beat)){
   let ax=actors[0];let a=beat==='俯冲'?.34:beat==='加速'?-.27:0
   let xy=flying?[ax[1],ax[2]+9*ax[3]+(beat==='跃起'?97:0),ax[3]*1.28,a]:({唤剑:[590,354,.87,-.34],破石:[449,510,.88,.67],回旋:[414,566,.78,0],助跑:[698,613,1,0],撞壁:[906,252,1.12,-.06],坠落:[963,108,.77,-.06],伸手:[963,108,.77,-.06]})[beat];
   for(let i=0;i<8;i++)line([xy[0]-52,xy[1]+i-3],[xy[0]-480,xy[1]-Math.sin(xy[3])*420+i*4-16],'#9beaff38',3)
   sword(...xy)
   if(['破石','撞壁'].includes(beat))for(let i=0;i<35;i++){let u=i*2.4,R=55+i*3,X=beat==='撞壁'?1175:551,Y=beat==='撞壁'?247:588;line([X+R*Math.sin(u),Y+R*Math.cos(u)],[X+R*.6*Math.sin(u),Y+R*.6*Math.cos(u)],i%3?'#ffdaa4aa':'#a9fafa',i%6+1)}
 }
 const sharing=scene.pot?.startsWith('共')
 function figure(A){
 let [n,x,y,z,p]=A,r=Math.abs(z),face=Math.sign(z);
 let seated=['seat','beg','drink','give','sip'].includes(p),chair=['sit','cup','wait','stretch'].includes(p),kneel=p==='kneel';
 let walk=['walk','run','jump','ride','balance','launch','soar','fall'].includes(p);
 c.save();c.translate(x,y);c.scale(z,r)
 if(!flying&&p!=='fall'&&p!=='lie'&&p!=='jump'){c.save();c.filter='blur(10px)';oval(0,-3,seated?138:95,17,'#10111b8c');c.restore()}
 if(p==='lie'){c.translate(-106,-161);c.rotate(pi*.5)}
 if(p==='fall'){c.translate(-10,-231);c.rotate(-.9);c.translate(0,220)}
 let hip=[0,seated?-36:chair?-116:kneel?-96:p==='run'?-183:p==='duck'?-162:walk?-191:-220]
 let bend=({bow:.47,ask:.14,look:.19,offer:.18,run:.47,duck:.52,kneel:.36,ride:.21,soar:.44,seat:-.22,drink:-.3,beg:-.05,give:.12,shy:.1,wait:.13,listen:.05,fall:.23,launch:.18,pour:.52})[p]||0
 let Y=hip[1],b=142*Math.sin(bend),u=Y-139*Math.cos(bend)
 let a=[-16,Y],d=[15,Y],l1=[-27,Y+102],l2=[-38,-18],r1=[29,Y+100],r2=[59,-18]
 if(seated){l1=[87,Y-85];l2=[150,-19];r1=[123,Y+9];r2=[233,-17]}
 else if(chair){l1=[63,Y-5];l2=[34,-18];r1=[115,Y-3];r2=[141,-18]}
 else if(kneel){l1=[12,-21];l2=[-90,-23];r1=[104,-126];r2=[129,-22]}
 else if(walk){l1=[-26,Y+98];l2=[-99,-19];r1=[97,Y+63];r2=[101,-17]
 if(['jump','launch','fall'].includes(p)){l2=[-115,-66];r1=[109,Y+3];r2=[135,-95]}
 if(p==='soar'){l2[1]=7;r2[1]=-43}
 if(p==='fall'){l1=[71,Y+46];l2=[33,-46]}}
 function leg(from,mid,to){limb(n,from,mid,26,18);oval(...mid,18,18,col(n,.79));limb(n,mid,to,17,11);oval(to[0]+11,to[1]+6,25,11,col(n,.56),-.02)}
 leg(d,r1,r2);oval(0,Y,38,31,col(n,.79));leg(a,l1,l2)
 let shoulder=[b-26,u],other=[b+27,u],el=[b-42,u+77],hand=[b-23,u+152],el2=[b+43,u+73],hand2=[b+48,u+144];
 let pose={
  ask:[66,54,135,14],offer:[68,48,145,27],fold:[62,61,-4,86],look:[56,47,79,102],listen:[56,59,17,103],
  point:[78,16,160,8],bow:[47,80,114,66],towel:[36,83,22,30],beg:[87,32,154,-12],seat:[70,53,125,57],sit:[48,66,105,88],
  cast:[71,29,151,5],run:[53,67,124,20],walk:[61,60,124,91],turn:[56,52,88,107],water:[73,48,137,96],
  boast:[77,11,132,-41],low:[54,78,34,141],pan:[45,64,91,118],scold:[60,51,142,10],wood:[61,53,137,40],
  ride:[72,27,151,34],balance:[78,-34,146,-73],soar:[64,22,142,37],launch:[77,-15,128,-83],jump:[59,48,116,95],
  duck:[63,8,42,-60],kneel:[68,49,123,104],shy:[58,34,18,-17],stretch:[58,-60,125,-98],fall:[75,-11,143,-22],
  wait:[69,60,132,66],cup:[77,15,41,-30],money:[54,59,116,66],drink:[86,-17,74,-94],sip:[78,4,83,-61],
  give:[73,30,145,4],pot:[61,51,91,124],pour:[82,21,140,56],tray:[68,52,141,45],invert:[74,25,146,-1],
  pull:[76,28,148,0],reach:[76,4,147,-22],lie:[56,30,16,74]
 }[p]
 if(pose){el2=[b+pose[0],u+pose[1]];hand2=[b+pose[2],u+pose[3]]}
 if(['cast','balance','launch','stretch','fall','ride','soar','run','walk','boast','jump'].includes(p)){el=[b-98,u+(p==='run'?20:9)];hand=[b-164,u+(['balance','stretch','fall'].includes(p)?-42:45)]}
 if(['beg','seat','give','drink','sip'].includes(p)){el=[b-57,u+73];hand=[-71,Y+15]}
 if(['fold','ask','offer','bow','low','shy','towel','money','tray','lie','listen','pot','pull','pour'].includes(p)){el=[b-37,u+76];hand=[b+31,u+91]}
 function arm(s,e,h){limb(n,s,e,18,13);oval(...e,13,13,col(n,.8));limb(n,e,h,14,9);oval(...h,12,16,col(n,.9),-.3)}
 if(sharing){
  if(n===1){hand2=[(598-x)/z,(371-y)/r];el2=[b+65,u+62]}
  else {hand2=[(638-x)/z,(393-y)/r];el2=[b+78,u+29]}
 }
 arm(other,el2,hand2)
 c.save();c.translate(0,Y);c.rotate(bend)
 path('M-31 3 Q-24 -42 -45 -117 Q-51 -155 -14 -154 L18 -154 Q52 -152 43 -112 Q26 -59 32 1 Q0 22 -31 3Z',shade(n,46),col(n,.52),1.3)
 line([-2,-146],[1,-176],col(n,.74),23)
 c.translate(1,-193);c.rotate(['seat','beg','drink','give','balance'].includes(p)?-.34:p==='look'||p==='low'?.27:.02)
 path('M-29 -7 Q-29 -39 4 -36 Q34 -34 31 -3 Q26 36 13 37 Q-14 36 -29 -7Z',shade(n,32),col(n,.55),1)
 path('M-22 -16 Q-11 -37 11 -29',null,'#ffffff66',3);c.restore()
 if(n===1&&key[0]!=='1'||p==='towel'){path('M'+(b-39)+' '+(u-7)+'q15 -13 32 1l14 111l-22 4Z','#f5e7c8','#af9171')}
 if(n===6){line([-23,Y],[-43,Y+33],'#a46437',5);oval(-43,Y+6,18,20,'#8a441e');oval(-43,Y-20,11,13,'#b6713b');oval(-46,Y+1,6,8,'#dd9854')}
 arm(shoulder,el,hand)
 let [hx,hy]=hand2
 if(['pan','scold'].includes(p)){let y1=p==='scold'?-79:75;line(hand2,[hx+46,hy+y1],'#ac692e',10);c.save();c.translate(hx+46,hy+y1);c.rotate(y1>0?-.56:.56);c.fillStyle='#985527';c.fillRect(-17,y1>0?-12:-35,34,47);c.restore()}
 if(p==='wood'){line(hand2,[hx+160,hy-91],'#9d5b24',14);line([hx+8,hy-35],[hx+36,hy+12],'#623510',8)}
 if(p==='money'){line(hand2,[hx,hy+31],'#da4233',5);oval(hx+1,hy+45,23,26,'#7c4c36');line([hx-12,hy+25],[hx+14,hy+25],'#d43e2e',5)}
 if(p==='cup'){oval(hx,hy,17,11,key==='5.2'?'#b46023':'#eee2c9')}
 if(p==='tray'){line([hx-103,hy],[hx+119,hy],'#794422',12);jug(hx+36,hy-65,.91,0,true);oval(hx-31,hy-25,34,16,'#af622d')}
 if(!sharing&&['pot','give','drink','sip','pour','pull','invert'].includes(p)){
  if(p==='drink'||p==='sip'){let angle=p==='drink'?1.96:1.34;jug(b+62,u-64,1,angle,false)}
  else if(p==='invert'){jug(hx+4,hy,1.07,Math.PI,false);oval(hx+4,hy+66,3,6,'#e4fafd')}
  else jug(hx+23,hy,1,0,!['5.6','5.7','5.8','5.9'].includes(key))}
 oval(hx,hy,11,13,col(n,.92))
 c.restore()}
 for(let A of actors)figure(A)
 if(sharing)jug(620,370,1.2,0,false)
 if(['4.11','4.12','4.13','4.14','4.15','4.16','4.17','5.1','5.2'].includes(key)){
  path('M308 513 L904 513 L1015 595 L226 595Z','#61402c','#b48b54',3);line([224,603],[1016,603],'#38261c',14)
  oval(624,547,86,20,'#d4c4a9');oval(623,533,64,24,'#ae5b23');line([634,535],[694,508],'#d88542',16)
  oval(824,556,61,16,'#d4c4a9');oval(818,546,49,10,'#758038')
  if(key.startsWith('4')&&key!=='4.17')jug(443,476,1.1,0,key==='4.16')}
 if(['6.3','6.4','6.5','6.6','6.7','6.8','6.9'].includes(key))jug(919,566,.82,0,true)
 return can.toDataURL('image/png').split(',')[1]
}
