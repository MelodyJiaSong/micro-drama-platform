from pathlib import Path
p=Path(__file__).parent/'motion.py'
s=p.read_text('utf-8')
s=s.replace('h=pt(.083,0,.947)','h=pt(.02,0,1.02)').replace('rz(-.44)@ry(.12)','rz(-.688)@ry(.108)').replace('-.312+.22*cast+.78*swat','-.476+.239*cast+.635*swat').replace('if s==-1 else pulse(t,12','if s==1 else pulse(t,12').replace("('-1' if n==0 else '1')","('1' if n==0 else '-1')").replace('1.14,-.50 if not n else .23,.51','1.39,.21 if not n else -.49,.25').replace('1.13,-.50,.51','1.39,.21,.25').replace('if t>a:\n    for j in range(4):','if t>a:\n    for j in range(4):').replace('at(max(t-i*.043,a))+xyz(0,(j-1.5)*.186*sin(i*.27),.22*sin(t*14-i*.41+j)*sin(i*.26))','at(max(t-i*.043,a))+xyz(0,(j-1.5)*.186*sin(i*.27),.22*sin(t*14-i*.41+j)*sin(i*.26))*smooth(a,a+.41,t)')
s=s.replace('(-.48 if n==0 else 3.38)','(-1.56 if n==0 else 3.38)').replace('xyz(0,.08,-1.174)','xyz(0,.08,-2.20)').replace('xyz(0,.08,-.85)','xyz(0,.08,-1.77)').replace('(-.89,-.15,.38)','(-.89,-.15,-.17)').replace('(-1.35,-7.63,.18)','(-1.35,-9.61,.18)').replace('(-6.25,-1.44,2.52)','(-5.36,-1.28,2.83)').replace('(-6.57,-2.67,2.57)','(-6.26,-2.67,2.54)').replace('(.65,-.122,.67)','(.68,-.122,.62)')
s=s.replace(' for i in range(11):\n  x=-1.507+.033*i\n  for j in [-1,1]:\n   for z in [-1,1]:\n    bar(\'silk\'+str((i,j,z)),(x-.018*j,.043*j,0),(x,0,.041*z),.0062,(.093,.176,.178))',""" for direction in [-1,1]:
  co=[pt(-1.513+i*.334/99,.044*cos(i*.51),.040*sin(i*.51*direction))for i in range(100)]
  strip(fn,'wrap'+str(direction)+'_',co,.0057,(.122,.204,.209)if direction>0 else (.123,.15,.16),Y,.005)""")
s=s.replace('(.093,.176,.178)','(.163,.215,.234)').replace('(-1.125,0),(-1.064,-.058)','(-1.125,0),(-1.064,-.058)')
s=s.replace("  bar('cap'+str(j)","  bar('cap'+str(j)")
s=s.replace(" bar('grip',",""" for j in [-1,1]:
  a=[pt(-1.106+.012*i,j*(.123+.075*sin(i*.21)),.026*cos(i*.24))for i in range(13)]
  strip(fn,'braid'+str(j),a,.006,brass,Y,.006)
 bar('grip',""")
s=s.replace('(.29,-2.44,-.23)','(.02,-2.45,.245)').replace('(-1.275,-.85,-.318),52','(-1.275,-.85,-.318),47').replace('(.84','(.84')
p.write_text(s,'utf8')

