async r=>{
 const canvas=document.querySelector('canvas'),c=canvas.getContext('2d'),TAU=2*Math.PI;
 const pack=(type='image/png')=>canvas.toDataURL(type,.94).split(',')[1];
 const shape=(p,fill,stroke='transparent',w=1)=>{c.beginPath();p.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.closePath();c.fillStyle=fill;c.fill();c.lineWidth=w;c.strokeStyle=stroke;c.stroke()};
 const ellipse=(x,y,w,h,fill,border='transparent',s=1)=>{c.beginPath();c.ellipse(x,y,w,h,0,0,TAU);c.fillStyle=fill;c.fill();c.strokeStyle=border;c.lineWidth=s;c.stroke()};
 const box=(x,y,w,h,color,round=0)=>{c.fillStyle=color;c.beginPath();c.roundRect(x,y,w,h,round);c.fill()};
 const ink='#152839',muted='#58717c';
 const text=(t,x,y,size=21,color=ink,align='left')=>{c.font='600 '+size+'px "Microsoft YaHei",sans-serif';c.fillStyle=color;c.textAlign=align;c.fillText(t,x,y)};
 const dot=(a,x,y,R)=>{const n={circle:0,diamond:4,square:4,tri:3,hex:6}[a.shape],ph=a.shape==='square'?Math.PI/4:0;
 if(!n)ellipse(x,y,R,R,a.color,'white',3);else shape(Array.from({length:n},(_,i)=>[x+R*1.17*Math.sin(TAU*i/n+ph),y-R*1.17*Math.cos(TAU*i/n+ph)]),a.color,'white',3)};
 canvas.width=1280;canvas.height=720;
 const X=x=>446+x*69,Y=y=>282-y*52;
 const plan=(local)=>{
 box(0,0,1280,720,'#f5f4ed');box(28,35,842,650,'#e9eeeb',16);
 for(let i=-5;i<6;i++)box(X(i),55,1,614,'#d1dbd7');
 for(let i=-7;i<=4;i++)box(47,Y(i),800,1,'#d1dbd7');
 box(45,67,800,9,'#8ba099',4);
 const cx=X(r.cx),cy=Y(-r.dist),f=(r.dist+3.7)*Math.tan(r.fov/2)*69;
 shape([[cx,cy],[cx-f,Y(3.7)],[cx+f,Y(3.7)]],'#8fc8e83b','#6498b8',2);
 box(cx-23,cy,46,28,'#c33639',5);shape([[cx-11,cy],[cx+11,cy],[cx+16,cy-17],[cx-16,cy-17]],'#c33639');
 r.anchors.forEach((v,i)=>{const x=X(i?3.5:-3.5),y=Y(2.6);if(/柱|树/.test(v)){ellipse(x,y,22,22,'#87593d');ellipse(x,y,12,12,'#ead6b7')}else box(x-50,y-15,100,30,'#857362',4);text(v,x,y-32,17,ink,'center')});
 if(r.tablet){const x=X(-.94),y=Y(.27);shape([[x-23,y-5],[x-10,y-18],[x+23,y+6],[x+10,y+19]],'#72796e');shape([[x-23,y-5],[x+10,y+19],[x+8,y+23],[x-26,y]],'#a03829');text('刻石 · 朱面朝来人',x+38,y+10,18,'#8d301e')}
 text('北 ↑',799,110,17);text('俯视站位    /    '+r.part.toUpperCase()+' · '+r.key.toUpperCase(),907,78,19,muted);
 text(r.place.slice(0,13),907,129,25);text('红色机位   ·   浅蓝取景范围',907,169,18,muted);
 r.actors.forEach((a,i)=>{const x=X(a.x),y=Y(a.y),s=a.face.includes('右')?1:-1;
 dot(a,x,y,22);shape([[x+s*17,y-9],[x+s*32,y+8],[x+s*12,y+15]],a.color);
 dot(a,930,221+i*58,17);text(a.name,963,228+i*58,21);text(a.face,1237,228+i*58,17,muted,'right');
 if(local)text(a.name,x,y-37,16,ink,'center')});
 if(!r.actors.length)text('无入画人物',910,244,21);
 box(905,521,333,2,'#d2d9d8');text('尖角为朝向    ·    棕色为固定物',907,559,17,muted);text('镜头 '+r.lens.toFixed(1)+' mm    /    高度 '+r.eye+' m',907,601,18);
 text(local?'场记核对    ·    仅本地':'位置参考    ·    图形不入画',907,656,20,local?'#a14325':'#146454');
 if(local)text(r.title.slice(0,24),61,657,21);
 };
 plan(false);const overhead=pack();plan(true);const audit=pack();
 if(!r.src)return {audit,overhead};
 const im=window.im||(window.im=new Image());
 if(im.src!==r.src){im.src=r.src;await im.decode()}
 const [[x0,y0],[x1,y1]]=r.plane;
 c.imageSmoothingQuality='high';
 c.fillStyle='#222';c.fillRect(0,0,1280,720);
 c.drawImage(im,x0,y0,x1-x0,y1-y0);const plate=pack('image/jpeg');
 r.posts.forEach(([x,y],i)=>{if(x>18&&x<1262){if(/柱|树/.test(r.anchors[i]))ellipse(x,y,16,16,'#744524ae','#f6dab2',3);else box(x-18,y-7,36,14,'#92633eaa',3)}});
 if(r.tablet){const [a,b,d,e]=r.tablet;shape([a,b,d,e],'#68756be8','#cbd6bd',3);shape([a,[a[0]+46,a[1]-6],[b[0]+40,b[1]-6],b],'#a2b292');shape([b,[b[0]+40,b[1]-6],[d[0]+40,d[1]-20],d],'#404d44');r.letters.forEach(([x,y],i)=>text('仙灵洞天'[i],x,y+(b[0]-a[0])*.1,(b[0]-a[0])*.29,'#ff9c79','center'))}
 for(const a of [...r.actors].sort((a,b)=>b.y-a.y)){
  const [x,y]=a.feet,top=a.head[1],h=y-top,sign=a.face.includes('右')?1:-1;
  c.save();c.translate(x,top);c.scale(h/100,h/100);
  ellipse(0,99.5,20,2.1,'#0e16254f');
  if(a.pose==='lying'){box(-33,2,76,14,a.color+'b0',6);dot(a,-42,7,8)}
  else if(a.pose==='seated'){box(-11,16,22,45,a.color+'b0',8);dot(a,0,9,9);for(const s of [-1,1]){box(s*7-4,58,22,10,a.color,4);box(s*7+8,63,9,35,a.color,4)}}else{
   for(const side of [-1,1]){
    box(side*6-4,52,8,46,a.color+'b9',4);box(side*6-5+sign*2,96,11,3,a.color,1.5);
    box(side*15-3,18,6,32,a.color+'af',3)}
   shape([[-12,17],[12,17],[10,35],[14,60],[-14,60],[-10,35]],a.color+'b9','#ffffffaa',.42);
   dot(a,0,8,7.4);shape([[sign*5,5],[sign*11,10],[sign*5,11]],a.color)}
  c.restore()
 }
 if(!r.actors.length&&!r.props.length){c.strokeStyle='#e8d293df';c.lineWidth=4;c.strokeRect(550,283,180,154)}
 return {plate,blocking:pack('image/jpeg'),audit,overhead}
}
