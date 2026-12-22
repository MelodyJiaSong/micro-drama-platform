from pathlib import Path
d=Path(__file__).parent
p=d/'motion.py';s=p.read_text('utf-8')
s=s[:s.index('# straight sword')]+'''
# A straight, two edged forged jian. Cross-section from edge to spine, tip, double shoulders and waisted handguard.
bladeStations=[(-1.07,.127,.030),(-.92,.127,.030),(-.82,.123,.029),(.55,.104,.026),(1.006,.088,.022),(1.308,.064,.017),(1.55,.0005,.001)]
def panel(key,pp):
 v=[];f=[]
 for j,(x,d,w) in enumerate(bladeStations):
  v.extend([(x,y*d,z*w) for y,z in pp])
  if j:
   a=j*2;f.append((a-2,a,a+1,a-1))
 addmesh(key,v,f)
for i,(a,b)in enumerate([((0,1),(.13,.79)),((.13,.79),(.78,.43)),((.78,.43),(1,0))]):
 for side in [-1,1]:
  for z in [-1,1]:
   panel('facet'+str((i,side,z)),[(side*y,z*k)for y,k in [a,b][::side*z]])
# Cloud scrolls and faceted quillons
def emboss(key,points,h):
 n=len(points);v=[];f=[]
 x=sum(a for a,b in points)/n;y=sum(b for a,b in points)/n
 for j,(a,b) in enumerate([(.76,-1),(1,-.45),(1,.45),(.76,1)]):
  v.extend([(x+(u-x)*a,y+(w-y)*a,b*h) for u,w in points])
  if j:
   for k in range(n):
    f.append(((j-1)*n+k,(j-1)*n+(k+1)%n,j*n+(k+1)%n,j*n+k))
 f.extend([tuple(reversed(range(n))),tuple(range(n*3,n*4))])
 addmesh(key,v,f)
emboss('guard',[(-1.154,0),(-1.114,-.133),(-1.019,-.222),(-.953,-.237),(-.88,-.215),(-.972,-.177),(-1.012,-.117),(-.988,-.073),(-.88,0),(-.988,.073),(-1.012,.117),(-.972,.177),(-.88,.215),(-.953,.237),(-1.019,.222),(-1.114,.133)],.061)
emboss('seal',[(-1.177,0),(-1.064,-.093),(-.866,0),(-1.064,.093)],.071)
emboss('eyelet',[(-1.125,0),(-1.064,-.058),(-.933,0),(-1.064,.058)],.079)
emboss('stone',[(-1.101,0),(-1.053,-.035),(-.981,0),(-1.053,.035)],.084)
emboss('pommel',[(-1.682,-.036),(-1.64,-.079),(-1.56,-.068),(-1.504,0),(-1.56,.068),(-1.64,.079),(-1.682,.036)],.044)
'''+s[s.index('def mesh('):]
s=s[:s.index('def sword(')]+'''
def sword(base,S,t):
 fn=geom('01_Jian')
 steel=(.278,.382,.454);bright=(.816,.866,.912); patina=(.126,.179,.20);brass=(.68,.488,.236);old=(.36,.257,.14);leather=(.052,.064,.078)
 def pt(x=0,y=0,z=0):return base+S@xyz(x,y,z)
 def bar(k,a,b,r,c,mode='rod'):link(fn,k,pt(*a),pt(*b),r,c,mode,S@Y)
 for i,c in enumerate([patina,steel,bright]):
  for side in [-1,1]:
   for z in [-1,1]:
    n=str((i,side,z));fn('BLADE' if n=='(1, -1, 1)' else 'plane'+n,'facet'+n,c if side*z>0 or i!=1 else (.412,.524,.59),base,S)
 for key,c in zip(['guard','seal','eyelet','stone','pommel'],[old,brass,patina,jade,old]):fn(key,key,c,base,S)
 for j in [-1,1]:
  bar('ridge'+str(j),(-.871,0,j*.029),(1.039,0,j*.022),.0035,bright)
  for side in [-1,1]:
   paths=[(-1.074,.079),(-1.063,.133),(-1.007,.193),(-.957,.203),(-.946,.195)]
   for l,((x,y),(a,b)) in enumerate(zip(paths,paths[1:])):
    bar(str((j,side,l)),(x,y*side,.053*j),(a,b*side,.053*j),.007,brass)
  bar('cap'+str(j),(-1.611,0,.041*j),(-1.611,0,.049*j),.049,brass)
  bar('coin'+str(j),(-1.611,0,.049*j),(-1.611,0,.055*j),.03,jade)
 bar('grip',(-1.572,0,0),(-1.101,0,0),(.044,.039),leather)
 for i in range(11):
  x=-1.507+.033*i
  for j in [-1,1]:
   for z in [-1,1]:
    bar('silk'+str((i,j,z)),(x-.018*j,.043*j,0),(x,0,.041*z),.0062,(.093,.176,.178))
 for i,(x,r,w)in enumerate([(-1.58,.057,.043),(-1.53,.047,.012),(-1.347,.046,.011),(-1.179,.046,.012),(-1.157,.059,.053)]):
  bar('ferrule'+str(i),(x,0,0),(x+w,0,0),r,brass if i!=4 else old)
  bar('lip'+str(i),(x,0,0),(x+.006,0,0),r+.004,brass)
 # A single knotted sword cord. Its weight swings through the abrupt stop.
 u=max(0,t-T);a=smooth(0,.38,u);ang=(1-a)*1.34-a*1.01*exp(-u*.83)*sin((u-.14)*8.2)
 b=pt(-1.668);q=[b]
 for i in range(9):
  g=ang+.11*sin(12*t-i*.77)*(1-a)+a*.21*cos(i*.48-t*9)*exp(-u*.9)
  dr=norm(xyz(-sin(g),-.22-.1*sin(t*9-i*.38)*(1-a),-cos(g)))
  q.append(q[-1]+dr*(.036 if i<4 else .051))
 strip(fn,'cord',q,[.008,.008,.009,.011,.021,.024,.021,.018,.012],jade,Y,.009)
 ell(fn,'cordKnot',q[3],(.019,.019,.022),brass)
'''+s[s.index('def head('):]
s=s.replace('sword(P,R)','sword(P,R,t)').replace('(.62,.28,.95,1.2)','(.50,.341,.685,.71)').replace('(.87,.60,1.,1.55)','(.768,.695,.93,1.12)').replace('(.64,.95,1.,.73)','(.528,.764,.869,.247)').replace('(.047*(1-i/12)','(.029*(1-i/12)').replace('[.047*(1-i/12)','[.029*(1-i/12)').replace('for j in range(4):\n     co=[at(max(t-i*.043,a))+xyz(0,(j-1.5)*.206,.14*sin(t*14-i*.41+j)) for i in range(12)]','for j in range(4):\n     co=[at(max(t-i*.043,a))+xyz(0,(j-1.5)*.186*sin(i*.27),.22*sin(t*14-i*.41+j)*sin(i*.26)) for i in range(12)]')
s=s.replace('-.72*k+.17*k*sin(i+t*5-k*7)','-.54*k+.28*k*sin(i+t*5-k*7)').replace('ry(.69+.062*sin(t*3.4))','ry(.90+.147*sin(t*3.4))').replace('rz(-.23)@ry(.16)','rz(-.44)@ry(.12)')
s=s.replace('(-8.28,-.54,1.93),(-7.93,2.87,1.34),43','(-6.25,-1.44,2.52),(-7.93,2.87,1.34),48').replace('(-8.75,-2.35,1.94),(-6.54,2.58,1.12),39','(-6.57,-2.67,2.57),(-6.54,2.58,1.12),42').replace('(-6.08,-1.99,2.1),(-8.68,2.51,1.26),42','(-5.72,-2.41,2.67),(-8.68,2.51,1.26),43')
s=s.replace('center=foe(t)+xyz(.58,-.128,.74)','center=foe(t)+xyz(.65,-.122,.67)').replace('-.312+.29*cast+.94*swat','-.312+.22*cast+.78*swat')
s=s.replace('(.18+sin(j*.4)*.037)','(.128+sin(j*.4)*.037)').replace('[.018*(1-j/9)','[.012*(1-j/9)')
s=s.replace('(.79,.84),(.91,.74)','(.68,.864),(.772,.84),(.82,.796),(.89,.78),(.91,.74)').replace('n=13\n rings=','n=16\n rings=')
s=s.replace(' look=rz(.27-1.24*back)@ry(-.24-.38*lean)',' scout=pulse(t,19.36,20.46,27.9,29.91)\n look=rz(.27-1.24*back+scout*(.325*sin(t*1.32+.78)+.21*sin(t*3.16)))@ry(-.24-.38*lean-.21*pulse(t,27.23,27.98,28.18,28.98))')
s=s.replace('(.157,-.201,-.298+.059*sin(u*5))','(.24,-.324,-.287+.059*sin(u*5))')
p.write_text(s,'utf-8')

