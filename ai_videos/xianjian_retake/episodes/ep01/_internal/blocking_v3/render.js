import * as T from './three.module.js'
const W=1280,H=720,rr=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true})
rr.setSize(W,H);rr.setClearColor(0,0)
const camera=new T.OrthographicCamera(0,W,0,-H,1,4000);camera.position.z=1850
const canvas=document.createElement('canvas');canvas.width=W;canvas.height=H
const c=canvas.getContext('2d'),pi=Math.PI,cos=Math.cos,sin=Math.sin
const v=(x,y,z=0)=>new T.Vector3(x,-y,z)
const sphere=new T.SphereGeometry(1,28,20),box=new T.BoxGeometry(1,1,1)
let scene,trace,view
const colors={1:[38,147,214],2:[238,173,48],3:[119,82,141],4:[56,182,183],5:[126,177,94],6:[168,174,173],16:[200,104,84],17:[248,187,77],18:[67,174,151],20:[160,101,183],30:[253,249,238],31:[148,88,47],32:[71,42,36],33:[236,178,79],34:[31,34,45],35:[221,215,187],36:[112,57,33],37:[145,33,27],38:[179,231,246],39:[193,119,54],40:[225,210,173],41:[80,107,58],42:[244,254,255],43:[76,54,41],44:[120,86,156]}
const mats={}
for(let [k,rgb] of Object.entries(colors)){
  mats[k]=new T.ShaderMaterial({uniforms:{base:{value:new T.Vector3(...rgb).multiplyScalar(1/255)},china:{value:k==30?1:0}},side:T.DoubleSide,
  vertexShader:'varying vec3 n;void main(){n=normalize(normalMatrix*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec3 n;uniform vec3 base;uniform int china;
   void main(){vec3 N=normalize(n);float d=dot(normalize(vec3(-.58,.74,.65)),N);
   float m=.43+.57*smoothstep(-.53,.39,d);float rim=pow(1.-abs(N.z),3.);
   vec3 color=base*m+vec3(.072,.095,.145)*(rim+smoothstep(.8,1.,d)*1.1);
   if(china==1)color=base*(.72+.28*smoothstep(-.36,.64,d));
   if(china==0&&d>.365&&d<.8&&abs(N.z)>.56)color=base;
   gl_FragColor=vec4(color,1.);}`})
}
function group(parent,x=0,y=0,z=0,r=1,angle=0){let g=new T.Group();g.position.copy(v(x,y,z));g.rotation.z=-angle;g.scale.setScalar(r);parent.add(g);return g}
function mesh(g,geo,col,x=0,y=0,z=0){let m=new T.Mesh(geo,mats[col]);m.position.copy(v(x,y,z));g.add(m);return m}
function ball(g,col,x,y,z,w,h=w,d=w){let m=mesh(g,sphere,col,x,y,z);m.scale.set(w,h,d);return m}
function cube(g,col,x,y,z,w,h,d){let m=mesh(g,box,col,x,y,z);m.scale.set(w,h,d);return m}
function bone(g,col,p,q,r,t=r){let a=v(...p),b=v(...q),axis=b.clone().sub(a)
 const m=mesh(g,new T.CylinderGeometry(t,r,axis.length(),24),col)
 m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),axis.normalize());m.position.lerpVectors(a,b,.5);return m}
function thread(g,col,points,r){mesh(g,new T.TubeGeometry(new T.CatmullRomCurve3(points.map(a=>v(...a))),36,r,9),col)}
function lathe(g,col,prof){let points=prof.map(([y,x])=>new T.Vector2(x,-y));let m=mesh(g,new T.LatheGeometry(points,46),col);return m}
function loc(g,p){let a=g.localToWorld(v(...p));return [a.x,-a.y,a.z]}
function local(g,p){let a=g.worldToLocal(v(...p));return [a.x,-a.y,a.z]}
function shade(x,y,w,h,alpha=.48){c.save();c.translate(x,y);c.scale(w,h);let G=c.createRadialGradient(0,0,0,0,0,1);G.addColorStop(0,'rgba(5,8,17,'+alpha+')');G.addColorStop(1,'rgba(6,8,17,0)');c.fillStyle=G;c.fillRect(-1,-1,2,2);c.restore()}
function jug(g,x,y,z,r,angle,lid){
 let a=group(g,x,y,z,r,angle);
 lathe(a,30,[[62,0],[62,17],[58,17],[57,13],[54,17],[47,23],[40,26],[32,26.6],[23,25],[15,22],[2,14],[-10,9],[-19,7],[-28,7],[-35,9],[-39,12.3],[-41,12.3],[-41,10],[-38,10],[-29,6],[-27,0]])
 bone(a,33,[0,-40,0],[0,-39,0],12.6)
 ball(a,32,0,-40,0,10,1.1,10)
 thread(a,30,[[-7,-22,0],[-14,-29,0],[-23,-27,0],[-27,-19,0],[-22,6,0],[-21,17,0]],2.4)
 if(lid){ball(a,30,0,-42,0,11,2.5,10);ball(a,30,0,-46,0,4,4)}
 trace.jugs.push({mouth:loc(a,[0,-41,0]),handle:loc(a,[-26,-13,0]),base:loc(a,[0,62,0]),lid})
 return a
}
function blade(x,y,r,a,wood=false,z=150){
 let g=group(scene,x,y,z,r,a)
 cube(g,wood?31:38,45,0,0,373,18,7);bone(g,wood?31:42,[-141,-6,4],[231,-6,4],2.1)
 bone(g,wood?31:38,[231,0,0],[271,0,0],10,0)
 bone(g,wood?32:37,[-213,0,0],[-145,0,0],10,9)
 bone(g,wood?32:33,[-143,-27,0],[-143,27,0],5)
 for(let j=-210;j<-151;j+=12)bone(g,wood?31:33,[j,0,0],[j+2,0,0],10.5)
 ball(g,33,-218,0,0,10,12,9)
 if(!wood){trace.swordTip=loc(g,[271,0,0]);trace.blade={origin:[x,y],r,a}}
 return g
}
function groundFX(beat,actors){
 if(['影','追影'].includes(beat)){
  c.save();c.filter='blur(4px)';c.translate(beat=='影'?10:380,30)
  c.fillStyle='#07131df0';c.fill(new Path2D('M-510 470 C-127 94 153 526 378 344 Q490 212 657 318 L621 265 685 295 724 274 716 322 756 314 809 353 752 369 707 367 747 393 776 385 742 408 Q660 391 615 367 Q530 305 450 411 Q305 531 80 398 Q-55 313 -510 514Z'))
  c.strokeStyle='#09101a';c.lineWidth=7;for(let i of [0,1,2])c.stroke(new Path2D('M686 336 q-58 '+(-15-i*12)+' -85 '+(-78-i*11)))
  c.restore()
 }
 if(['石开','破石','撞壁'].includes(beat)){
  let X=beat==='撞壁'?1081:831,Y=beat==='撞壁'?221:524
  c.save();c.globalCompositeOperation='lighter';let z=c.createRadialGradient(X,Y,0,X,Y,145)
  z.addColorStop(0,'#d2fdffe5');z.addColorStop(.19,'#85dbea82');z.addColorStop(1,'#4073b100')
  c.fillStyle=z;c.fillRect(X-146,Y-146,292,292)
  for(let i=0;i<62;i++){let a=i*2.4,l=24+i*2.48;c.strokeStyle=i%3?'#ffcf85ae':'#c2faff99';c.lineWidth=1+i%3;c.beginPath();c.moveTo(X+cos(a)*l*.6,Y+sin(a)*l*.6);c.lineTo(X+cos(a)*l,Y+sin(a)*l);c.stroke()}
  c.restore()
 }
}
function human(f,A,depth){
 let [n,x,y,z,p]=A,s=Math.abs(z),dir=Math.sign(z),k=f.key,t=f.beat,i=f.number
 const g=group(scene,x,y,depth,s);g.scale.x=z
 let seat=['seat','beg','drink','sip','give'].includes(p),chair=['sit','cup','wait','stretch'].includes(p),stride=['run','walk','jump','launch','sprint','land'].includes(p),fly=['ride','soar','balance','brace'].includes(p),kneel=p==='kneel'
 if(p==='lie'){g.rotation.z=pi/2-.093;g.position.copy(v(x+396*s,y+3*s,depth))}
 if(p==='fall')g.rotation.z=.9
 let y0=seat?-40:chair?-134:kneel?-105:stride?-183:fly?(p==='brace'?-149:-187):p==='duck'?-177:p==='slip'?-108:-215
 let lean=({bow:.54,run:.45,sprint:.6,walk:.12,ride:.21,brace:.58,soar:.51,dust:.22,sip:-.05,drink:-.24,kneel:.42,seat:-.16,beg:.11,ask:.16,look:.09,offer:.22,pour:.51,shy:.21,listen:.09,duck:.5,reach:.27,stretchUp:.23,wood:.26,impact:-.27,lie:.035})[p]||0
 if(k==='1.13'&&i>0)lean=.12
 const B=123*sin(lean),Y=y0-123*cos(lean),l=[B-24,Y,-14],u=[B+24,Y,16]
 let head=[174*sin(lean),y0-174*cos(lean),2]
 let gaze=({beg:-.27,seat:-.28,drink:-.74,sip:-.48,listen:.14,shy:.36,bow:.12,stretchUp:-.51,look:-.19,low:.36,lie:-.26})[p]||0
 if(n===1&&f.background===25&&p!=='look')gaze=.32
 let face=group(g,...head,1,gaze)
 let mouth=loc(face,[26,12,7])
 trace.heads.push({n,p,head:loc(face,[0,0,0]),r:32*s,mouth})
 if(!['jump','launch','land','fall','impact','lie'].includes(p)&&!fly)shade(x,y,117*s,19*s,.8)
 if(p==='lie'){shade(695,327,193,23,.8);trace.elbow=loc(g,[-65,Y+68,15])}
 if(chair&&k!=='1.3'){cube(g,31,0,-105,-19,108,14,52);for(let xx of [-42,40])bone(g,32,[xx,-100,-21],[xx,0,-21],6)}
 function leg(dx,a,h,zk){
   let hip=[dx,y0,zk],j=[...a,zk],foot=[...h,zk]
   bone(g,n,hip,j,22,16);ball(g,n,...j,16);bone(g,n,j,foot,15,9)
   ball(g,n,...foot,10);ball(g,n,foot[0]+10,foot[1]+5,zk,23,11,12)
   if(fly){let q=loc(g,[foot[0]+10,foot[1]+16,zk]);trace.feet.push(q)}
 }
 let legs=[[-17,y0+95],[-27,-16],[28,y0+96],[47,-16]]
 if(seat)legs=[[63,y0-95],[137,-16],[111,y0-3],[216,-16]]
 if(chair)legs=[[84,y0+12],[65,-16],[120,y0+5],[137,-16]]
 if(kneel)legs=[[8,-20],[-99,-16],[92,-115],[129,-16]]
 if(stride)legs=[[-29,y0+99],[-127,-33],[104,y0+56],[134,-16]]
 if(p==='walk')legs=[[-16,y0+88],[-81,-16],[67,y0+71],[84,-16]]
 if(['launch','jump','land'].includes(p))legs=[[-29,y0+97],[-115,-94],[104,y0+4],[111,p==='land'?-54:-86]]
 if(p==='lie')legs=[[-12,y0+105],[-4,-17],[25,y0+96],[12,-18]]
 if(p==='slip'||p==='fall'||p==='impact')legs=[[39,y0+97],[119,y0+142],[103,y0+28],[197,y0+23]]
 if(fly){let a=f.flight||0;legs=[[6,y0+92],[-69,-16-59*Math.tan(a)],[99,y0+64],[118,-16+128*Math.tan(a)]]}
 leg(-11,legs[0],legs[1],-13);leg(12,legs[2],legs[3],12)
 let body=group(g,0,y0,0,1,lean)
 ball(body,n,0,0,0,35,27,25)
 lathe(body,n,[[0,28],[-16,31],[-38,26],[-66,31],[-100,39],[-122,40],[-133,31],[-139,15],[-139,0]]).scale.z=.72
 bone(body,n,[0,-132,0],[0,-151,0],15,12)
 ball(face,n,0,-5,0,30,34,29);ball(face,n,6,10,0,25,24,25)
 ball(face,n,28,4,7,6.8,8,6);ball(face,n,-8,5,27,6,9,4)
 ball(face,34,18,-3,21,2.6,2,2.1)
 bone(face,34,[11,-10,23],[21,-11+(p==='shy'?4:0),20],1.16)
 if(n===1&&(k[0]!=='1'||p==='towel')){thread(body,35,[[-35,-104,0],[-23,-136,13],[-19,-121,31],[-12,-78,34],[-17,-26,37]],10);bone(body,40,[-17,-36,37],[-17,-33,37],10.4)}
 if(n===6){bone(g,32,[-23,y0-23,13],[-43,y0-27,19],3);ball(g,36,-44,y0-2,24,18,19,16);ball(g,39,-45,y0-24,25,11,13,11);bone(g,33,[-45,y0-32,26],[-45,y0-39,27],5)}
 const pose={ask:[117,37],offer:[154,50],fold:[-6,68],look:[83,125],listen:[21,104],point:[159,28],bow:[96,81],towel:[42,37],beg:[148,8],seat:[78,30],sit:[103,97],cast:[162,2],run:[127,36],walk:[83,126],turn:[47,135],wait:[115,78],boast:[134,-30],low:[57,142],pan:[84,119],scold:[136,12],wood:[112,43],ride:[154,30],brace:[128,50],balance:[143,-48],soar:[137,47],launch:[119,-82],land:[123,4],duck:[84,-23],kneel:[115,109],shy:[44,16],stretch:[98,-89],stretchUp:[69,-125],fall:[120,-60],cup:[46,-41],money:[113,50],give:[154,18],pot:[79,113],pour:[122,61],tray:[139,65],invert:[138,10],reach:[158,13],lie:[30,87],rope:[127,37],sprint:[96,-55],dust:[127,2],draw:[43,120],pause:[98,44]}
 let [hx,hy]=pose[p]||[52,137]
 let right=[B+hx,Y+hy,39],left=[B-42,Y+134,-11]
 if(['fold','offer','shy','ask','low','listen','lie','bow','towel','money','pot','pour'].includes(p))left=[B+27,Y+91,36]
 if(['cast','run','jump','launch','land','ride','soar','brace','balance','sprint','fall','stretch','boast','walk'].includes(p))left=[B-143,Y+(['balance','launch','stretch'].includes(p)?-34:42),-27]
 if(seat)left=[-65,y0+17,1]
 if(p==='lie'){right=[B+(i&&k==='1.2'?113:57),Y+93,47];left=[B-36,Y+133,22]}
 if(n===1&&k==='1.4')left=[-88,-21,6]
 if(n===1&&['1.5','1.6','1.21'].includes(k))right=[B+91,Y+132,30]
 if(k==='1.5'&&n===1)right=local(g,[742,400,72])
 if(k==='4.11'&&i===1&&n===1)right=local(g,[445,394,274])
 if(k==='4.16'&&n===1)right=local(g,[461,409,287])
 if(k==='1.8'&&p==='dust')right=local(g,[699,251,97])
 if(['1.9','1.10'].includes(k)&&n===2)right=local(g,[701,261,79])
 if(['1.13','1.14'].includes(k)){
    right=local(g,[n===2?609:624,352,142])
    if(n===2)trace.grip=loc(g,right)
 }
 if(k==='2.14'||k==='2.15'){
   let pos=k==='2.15'?[576,365,156]:i===0?[629,308,97]:[626,335,97]
   if(k==='2.14'||n===1)right=local(g,[pos[0]+(n===1?-9:8),pos[1]+(n===1&&k==='2.14'&&!i?33:0),pos[2]])
 }
 if(p==='scold'||p==='pan'){
  let up=p==='scold'
  let h=group(g,...right,1,up?.51:-.32)
  bone(h,36,[0,16,0],[0,-91,0],5);cube(h,31,0,-104,0,29,36,6)
 }
 if(p==='wood'){
  let q=loc(g,right);trace.grip=q
  let r=.50, a=i===0?1.25:i===1?1.39:1.15
  blade(q[0]+176*r*cos(a),q[1]+176*r*sin(a),r,a,true,q[2]-6)
 }
 if(p==='money'){let h=group(g,...right);bone(h,37,[0,0,0],[0,32,0],3);ball(h,36,0,44,0,23,28,18);bone(h,37,[-13,23,0],[13,23,0],4);ball(h,33,0,38,17,6)}
 if(p==='cup'&&k!=='5.2')bone(g,35,right,[right[0],right[1]-21,right[2]],8,16)
 if(p==='cup'&&k==='5.2'){bone(g,35,right,[right[0]+5,right[1]-23,right[2]],5);ball(g,39,right[0]+6,right[1]-29,right[2],12,21,16)}
 if(p==='tray'){
  let j=group(g,B+110,Y+61,46)
  cube(j,36,0,0,0,207,11,80)
  jug(j,35,-64,0,.96,0,true);ball(j,35,-44,-10,4,43,7,29);ball(j,39,-45,-23,4,28,17,18)
  left=[B+32,Y+65,46];right=[B+168,Y+65,46]
 }
 if(f.pot?.startsWith("共")){
   let hand=trace.jugs[0].handle
   right=local(g,[hand[0]+(n===1?-7:8),hand[1]+(n===1?-9:10),hand[2]+(n===1?8:-23)])
 }else if(p==='drink'||p==='sip'){
   let angle=(p==='sip'?1.30:1.94)
   let r=1.26
   let j=jug(scene,mouth[0]-sin(angle)*41*r,mouth[1]+cos(angle)*41*r,depth+63,r,angle,false)
   let tip=trace.jugs.at(-1);trace.grip=tip.handle
   right=local(g,[...tip.handle.slice(0,2),tip.handle[2]+7])
 }else if(['pot','give','pour','invert','pull'].includes(p)){
   let angle=p==='invert'?pi:0
   let scale=1.07
   if(k==='5.6'&&p==='pour')right=local(g,[579,386,151])
   let xx=right[0]+26*cos(angle)-13*sin(angle),yy=right[1]+26*sin(angle)+13*cos(angle)
   let j=jug(g,xx,yy,right[2]-6,scale,angle,!['5.6','5.7','5.8','5.9'].includes(k))
   if(p==='invert'){let M=trace.jugs.at(-1).mouth;ball(scene,38,M[0],M[1]+(i===0?13:i===1?46:80),M[2],3,6,3)}
   if(k==='5.3'||k==='4.18')thread(j,35,[[-12,-42,12],[6,-55,15],[21,-23,18],[26,22,18]],10)
 }
 if(k==='6.2'&&i===1&&n===1)right=local(g,[632,531,110])
 if(k==='2.1'&&p==='rope')trace.ends.push(loc(g,right))
 if(n===1&&k==='1.25'&&p==='stretchUp'){right=local(g,[634,251,51])}
 // A two-link arm. The elbow moves in depth when its projection is foreshortened.
 function arm(a,h,near){
   let dx=h[0]-a[0],dy=h[1]-a[1],dz=h[2]-a[2]
   let d=Math.hypot(dx,dy,dz),q=Math.sqrt(Math.max(0,77*77-d*d*.25))
   let perp=v(dx,dy,dz).normalize(),pole=v(near?-.22:-.62,.92,near?.73:-.84)
   pole.addScaledVector(perp,-pole.dot(perp)).normalize().multiplyScalar(q)
   let e=[(h[0]+a[0])*.5+pole.x,(h[1]+a[1])*.5-pole.y,(h[2]+a[2])*.5+pole.z]
   if(p==='lie'&&!near){e=[-41,Y+68,18];trace.elbow=loc(g,e)}
   let wrist=h.map((z,j)=>z*.85+e[j]*.15)
   ball(g,n,...a,17);bone(g,n,a,e,17,12);ball(g,n,...e,12.5)
   bone(g,n,e,wrist,13,8);ball(g,n,...wrist,8.4)
   bone(g,n,wrist,h,8,10);ball(g,n,...h,10.6,11.8,10.8)
   trace.arms.push({n,near,span:d,start:loc(g,a),elbow:loc(g,e),wrist:loc(g,wrist),end:loc(g,h)})
 }
 arm(l,left,false);arm(u,right,true)
}
window.place=async function(f){
 let {key:k,background:plate,beat:t,actors,number:i}=f
 scene=new T.Scene();trace={heads:[],arms:[],feet:[],ends:[],jugs:[]}
 view=f.view;let [cx,cy,zoom]=view
 cx=Math.max(640/zoom,Math.min(1280-640/zoom,cx));cy=Math.max(360/zoom,Math.min(720-360/zoom,cy))
 trace.camera=[cx,cy,zoom]
 camera.left=cx-640/zoom;camera.right=cx+640/zoom;camera.top=-cy+360/zoom;camera.bottom=-cy-360/zoom;camera.updateProjectionMatrix()
 c.save();c.setTransform(1,0,0,1,0,0);c.fillStyle='#0d151f';c.fillRect(0,0,W,H)
 c.translate(640,360);c.scale(zoom,zoom);c.translate(-cx,-cy)
 const bg=window['bg'+plate];let w=Math.min(bg.width,bg.height*16/9),h=w*9/16
 c.filter=(plate>=88?'saturate(.86) brightness(.91)':'saturate(.8) brightness(.91)')+' blur(.75px)'
 c.drawImage(bg,(bg.width-w)/2,(bg.height-h)/2,w,h,-2,-2,1284,724);c.filter='none'
 let haze=c.createLinearGradient(0,0,0,720);haze.addColorStop(0,'#08193415');haze.addColorStop(.64,'#211c2d22');haze.addColorStop(1,'#070e2080');c.fillStyle=haze;c.fillRect(-3,-3,1286,726)
 groundFX(t,actors)
 let flying=['踏剑','失衡','压低重心','站稳','加速','穿云','掠过山巅','俯冲','洞口','入洞'].includes(t)
 if(flying||['助跑','跃起','收膝','蹬地','唤剑','应声','破石','石开','回旋','撞壁','坠落','落地','伸手','紫袖','拦住'].includes(t)){
   let [,x,y,z]=actors[0]||[0,0,0,1]
   let a=t==='加速'?-.19:t==='俯冲'?.22:t==='洞口'?.12:0
   f.flight=a
   let pos=flying?[x,y+9*z,1.14*z,a]:({助跑:[788,602,.9,0],蹬地:[773,545,.91,0],跃起:[624,563,1,0],收膝:[624,551,1.05,0],唤剑:[450,202,.82,-.61],应声:[588,303,.91,.29],破石:[637,387,.91,.61],石开:[715,445,.74,.6],回旋:[592,572,.89,0]})[t]||[812,239,1,-.063]
   let [X,Y,S,R]=pos
   c.save();c.translate(X,Y);c.rotate(R);c.scale(S,S);c.shadowColor='#80fdff';c.shadowBlur=32;c.fillStyle='#a3faff';c.fillRect(-150,-6,399,12)
   if(plate!==90)for(let j=0;j<7;j++){c.strokeStyle='#bbf6ff69';c.lineWidth=1+j%3;c.beginPath();c.moveTo(-160,0);c.quadraticCurveTo(-430,-12+j*3,-500-30*j,-48+j*15);c.stroke()}
   c.restore();blade(X,Y,S,R,false,-133)
 }
 if(plate===25){
  let grad=c.createLinearGradient(897,0,972,0);grad.addColorStop(0,'#3a2b22');grad.addColorStop(.09,'#836145');grad.addColorStop(.26,'#473124');grad.addColorStop(.93,'#271d19');grad.addColorStop(1,'#1a1617')
  c.fillStyle=grad;c.fillRect(897,-5,75,619)
  c.fillStyle='#342c28';c.fillRect(880,568,108,56);c.fillStyle='#605040';c.fillRect(873,563,119,9)
  c.fillStyle='#513825';c.fillRect(0,623,1280,24);c.fillStyle='#896446';c.fillRect(0,618,1280,6)
  c.fillStyle='#221b19';c.fillRect(0,647,1280,75)
 }
 if(f.pot?.startsWith('共'))jug(scene,648,399,133,1.2,0,false)
 if(k.startsWith('6.')&&(+k.split('.')[1]>=3&&k!=='6.10'||k==='6.2'&&i===1)){shade(659,607,62,11);jug(scene,659,541,151,1.04,0,true)}
 if(k==='1.6'||k==='1.21'){cube(scene,31,542,508,61,67,19,17).rotation.z=.12}
 if(k==='1.6'&&i>0)blade(492,501,.48,.045,true,10)
 if(['4.6','4.7','4.8'].includes(k)){
    cube(scene,32,558,502,185,418,20,135)
    for(let xx of [390,729])cube(scene,36,xx,611,148,24,200,25)
    cube(scene,36,547,484,192,300,12,82);ball(scene,35,501,476,203,60,8,20);ball(scene,39,496,456,205,42,20,21)
    if(k!=='4.8')jug(scene,623,413,197,1.04,0,true)
 }
 if(/^4\.(11|12|13|14|15|16|17)$/.test(k)||/^5\.[12]$/.test(k)){
    cube(scene,32,647,550,260,700,21,90)
    for(let xx of [356,925])cube(scene,36,xx,624,234,29,156,30)
    if(k!=='4.11'||i>0){
      cube(scene,36,620,532,281,512,12,81)
      ball(scene,35,641,516,295,77,12,35);ball(scene,39,632,492,312,52,26,24)
      ball(scene,35,818,517,293,64,11,32);ball(scene,41,810,499,301,48,12,21)
      if(k.startsWith('4')&&k!=='4.17'){if(k==='4.11'){
       jug(scene,456,383,278,1.06,.99,false)
       bone(scene,35,[497,362,289],[505,441,289],1.65)
       bone(scene,35,[505,443,289],[505,470,289],14,9)
       bone(scene,35,[505,470,289],[505,518,289],4)
       ball(scene,35,505,520,289,17,4,13)
      }else jug(scene,462,459,305,1.06,0,k==='4.16')}
    }
 }
 actors.forEach((A,j)=>human(f,A,j*90))
 if(k==='2.1'){let [p,q]=trace.ends;trace.rope=[p,q];thread(scene,40,[p,[552,i?109:570,80],[691,i?110:592,101],q],3.6)}
 rr.render(scene,camera);c.restore();c.drawImage(rr.domElement,0,0)
 scene.traverse(m=>{if(m.geometry&&m.geometry!==sphere&&m.geometry!==box)m.geometry.dispose()})
 return [canvas.toDataURL('image/png').split(',')[1],trace]
}

