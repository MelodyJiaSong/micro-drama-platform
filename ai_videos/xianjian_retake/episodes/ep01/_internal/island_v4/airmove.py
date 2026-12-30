from scout import *
from concurrent.futures import ThreadPoolExecutor
F=I/'breeze45';plan={}
knots=[(0,0),(71,4.5),(131,6.38),(174,8.29),(211,10.1),(219,11.07),(223,11.28),(233,11.92),(243,12.5),(281,13.64),(302,14.98),(315,15.68),(320,16.01),(326,16.54),(346,17.83),(366,19),(384,21),
(426,22.8),(446,23.31),(495,23.90),(537,24.39),(553,24.91),(562,25.1),(575,25.86),(608,26.95),(645,27.81),(668,28.88),(676,29.61),(679,29.78),(687,30.35),(696,31.01),(703,31.43),(717,32.3),(746,33.02),(755,33.77),(761,34.21),(764,34.32),(777,35.15),(784,35.71),(793,36.49),(804,37.12),(816,37.91),(829,38.8),(836,39.27),(839,39.47),(852,40.46),(866,41.48),(881,42.82),(930,48.5)]
for s,base,n,marks,names in [(32,0,384,[0,71,131,174,211,233,281,315,346],'探步进林 叶子逆行 拔刀戒备 叶妖蓄势 扑面格挡 受力回撤 走外侧 迎扑斜劈 侧面还有一只'),(33,384,546,[384,426,495,537,553,575,645,676,687,717,761,777,793,816,836,866,881],'大妖拦路 卷叶蓄风 旋风成形 旋风逼近 举刀失守 踉跄卸力 右藤蓄势 架开藤尖 蹲身避左藤 抢前一步 近身削断 左藤倒卷 低头擦过 换步逼近 反斩落地 确认安全 赶往水岸')]:
 plan[f'ep1_s{s}_g1']=dict(n=s,sub=1,frames=n,offset=base/24,times=[(i-base)/24 for i in marks],shots=names.split(),knots=knots)
wr(F/'plan.json',plan)
src=(I/'spar5/spar.py').read_text('utf8')
a=src.index('  if .32<delta<2.46:');b=src.index('  center=xyz',a)
src=src[:a]+"""  cycle=(FRAME+round(rec['offset']*24)-426)/24
  if 0<cycle<7.3:
   q=pulse(cycle,0,2.94,5.31,7.29)
   vortex=xyz(3.60-2.83*smooth(3.02,5.64,cycle),.08-.19*q,0.)
   for j in range(5):
    for ix in range(21):
     v=ix/20
     phi=1.2566*j+cycle*(5.4+.2*j)-v*8.2
     h=(.12+2.17*v)*q
     r=(.144+.461*v+.04*sin(6*cycle+v*8))*q
     a=vortex+xyz(cos(phi)*r,sin(phi)*r,h)
     if ix>0 and (ix+2*j)%7<5:link(f,'wind%d_%d'%(j,ix),last,a,(.005+.008*sin(pi*v))*q,(.44,.921,.958))
     last=a
   for i in range(64):
    phase=(cycle*(.28+(i%5)*.08)+.618*i)%1
    r=.28+1.36*(1-phase)**4+.42*phase
    ang=cycle*(4.5+.24*(i%7))+2.39*i
    r*=.82+.16*sin(i*4)
    u=vortex+xyz(cos(ang)*r,sin(ang)*r,.05+q*phase**1.8*2.47)
    ell(fx,'whorl'+str(i),u,(.077*q,.028*q,.012*q),[jade,lime,sand,cold][i%4],rz(ang+1.5)@ry(phase*4))
  if 1.48<delta<2.59:debris(xyz(1.26,-.35,.054),delta-1.48,1)
"""+src[b:]
src=src.replace(" if 0<delta<4.5:", " if 22.75<clock<27.81:").replace("cam=focus+xyz(-.63,-5.39,.73);lens=36.5","cam=focus+xyz(-.72+.72*smooth(22.75,24.8,clock),-5.84,.77+.23*smooth(23,25,clock));lens=36.5")
src=src.replace("tape={}","tape={}")
(F/'gust.py').write_text(src,'utf8')
code=(I/'windbuild.py').read_text('utf8');code=code[code.index('def setcode'):].replace("I/'wind.py'","F/'gust.py'").replace("I/(key+'.jpg')","F/(key+'.jpg')")
code=code.replace("return p\n", """g=(p/'gl.py').read_text('utf8')
 g=g.replace('uniform vec3 rightv,upv,fw;', 'uniform vec3 rightv,upv,fw,camera;uniform float cycle;')
 g=g.replace(' float a=length(uv*2.-1.);',visual+' float a=length(uv*2.-1.);')
 g=g.replace(" post['lens'].value=l;", " post['camera'].value=tuple(p);post['cycle'].value=t-"+('1.75'if key=='ep1_s33_g1'else'60.0')+";post['lens'].value=l;")
 (p/'gl.py').write_text(g,'utf8')
 return p
""")
visual="""
 if(cycle>0. && cycle<7.3){
  float amt=smoothstep(0.,2.94,cycle)*(1.-smoothstep(5.31,7.29,cycle));
  vec3 centre=vec3(3.60-2.83*smoothstep(3.02,5.64,cycle),.08-.19*amt,0.);
  float along=dot(centre-camera,v);
  float energy=0.;
  for(int j=0;j<34;j++){
   float t0=along-1.22+float(j)*.075;
   if(t0*dot(v,fw)>=d) break;
   vec3 p=camera+v*t0-centre;
   float h=p.z/(.12+2.2*amt);
   if(h>1.0||h<0.)continue;
   float radius=length(p.xy);
   float phi=atan(p.y,p.x)+7.*h-5.67*cycle;
   float band=pow(.5+.5*cos(4.*phi),5.);
   float r=(.16+.42*h+.075*sin(phi+2.*cycle)+.52*exp(-20.*h))*amt;
   float edge=exp(-abs(radius-r)*13.);
   energy+=amt*(.02+.11*band)*edge*(1.-smoothstep(.68,1.,h));
  }
  c+=vec3(.24,.8,.92)*energy;
  float push=smoothstep(3.3,4.85,cycle)*(1.-smoothstep(4.85,5.67,cycle));
  c+=push*vec3(.075,.129,.138)*exp(-5.*length(uv-vec2(.39,.48)));
 }
"""
exec(code)
