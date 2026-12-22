from scout import *
from concurrent.futures import ThreadPoolExecutor
F=I/'spar5';F.mkdir(exist_ok=True);plan={}
# Each pair ties a physical pose to a frame of the new animation.
knots=[(0,0),(55,4.5),(80,6.38),(104,8.29),(123,10.1),(130,11.07),(132,11.28),(139,11.92),(146,12.5),(158,13.64),(169,14.98),(175,15.68),(179,16.01),(184,16.54),(197,17.83),(211,19.0),(236,21.0),
(260,23.31),(265,23.97),(272,24.9),(274,25.1),(282,25.86),(294,26.95),(303,27.81),(312,28.88),(319,29.61),(321,29.78),(327,30.35),(334,31.01),(338,31.43),(348,32.3),(362,33.02),(370,33.77),(375,34.21),(377,34.32),(385,35.15),(391,35.71),(397,36.49),(404,37.12),(413,37.91),(421,38.8),(426,39.27),(428,39.47),(438,40.46),(447,41.48),(460,42.82),(512,48.5)]
for s,base,n,markers,names in [(32,0,236,[0,55,80,104,123,138,158,175,197],'探步进林 叶子逆行 手里有剑 叶妖蓄势 扑面格挡 受力回撤 走外侧 迎扑斜劈 侧面还有一只'),(33,236,276,[236,260,272,282,303,319,327,349,375,385,397,413,426,447,460],'大妖拦路 旋风逼近 举剑失守 踉跄卸力 右藤蓄势 架开藤尖 蹲身避左藤 抢前一步 近身削断 左藤倒卷 低头擦过 换步逼近 反斩落地 确认安全 赶往水岸')]:
 plan[f'ep1_s{s}_g1']=dict(n=s,sub=1,frames=n,offset=base/24,times=[(i-base)/24 for i in markers],shots=names.split(),knots=knots)
wr(F/'plan.json',plan)
src=(I/'wind.py').read_text('utf8')
src=src.replace(" t=FRAME/24+rec['offset'];tape={}"," f=FRAME+round(rec['offset']*24);tape={}\n t=next(aa+(bb-aa)*(f-i)/(j-i) for (i,aa),(j,bb) in zip(rec['knots'],rec['knots'][1:])if i<=f<j)")
src=src.replace(" x=(foot[-1]", """ # Weight transfers precede contact, then the torso absorbs impact.
 recoil=wave((11.04,11.32,11.45,11.91),(25.1,25.33,25.39,25.88))
 launch=wave((15.16,15.65,15.71,16.13),(28.8,29.27,29.33,29.79),(33.72,34.26,34.35,34.78))
 x=(foot[-1]""").replace('+.098*cut-.068*dodge','+.145*cut-.068*dodge-.088*recoil-.072*launch').replace('.181*dodge','.23*dodge-.054*recoil-.052*launch').replace('+.059*defense','+.059*defense-.196*recoil').replace('-.45*wind+.58*cut','-.54*wind+.69*cut').replace('-.36*dodge)', '-.25*dodge)')
src=src.replace(' small=vecs',' small=vecs').replace(' if t<18.72:',""" small=lerp(small,grip+direction*.486+xyz(.225,0,-.278),pulse(t,10.87,11.05,11.25,11.51))
 small=lerp(small,point+xyz(.18,.035,-.202),pulse(t,15.89,15.99,16.035,16.21))
 if t<18.72:""").replace('-.21+1.8*k','-.21+1.8*k-.44*pulse(t,9,10.09,10.26,11.02)+.57*recoil')
src=src.replace('if t<21:focus=p','if t<21:focus=p').replace(' return p,cam,focus,lens',""" # Keep the axis. Subtle camera recoil only at contact.
 for time in (11.06,16.01,25.12,34.76):
  a=t-time
  if 0<a<.44:
   cam+=xyz(.04,-.076,.063)*sin(15*a)*(1-a/.44)
 if 10.1<=t<13.64:cam.z+=.187;focus.z+=.174;lens=34
 if 13.64<t<17.83:lens=40
 if 28.43<t<30.75:lens=38
 if 30.75<t<36.97:lens=40
 if t<4.5:cam.z-=.55
 return p,cam,focus,lens""")
(F/'spar.py').write_text(src,'utf8')
code=(I/'windbuild.py').read_text('utf8');code=code[code.index('def setcode'):].replace("I/'wind.py'","F/'spar.py'").replace("I/(key+'.jpg')","F/(key+'.jpg')")
exec(code)
