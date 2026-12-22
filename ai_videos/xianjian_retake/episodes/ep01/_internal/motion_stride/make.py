from pathlib import Path
w=Path(__file__).resolve().parent
h=w.parent/'motion_hands'
s=(h/'motion.py').read_text('utf8')
s=s.replace("('skirt','train','mane','ribbon1','ribbon2'","('skirt','train','mane','ribbon'")
s=s.replace(" k=group+'/'+str(n)"," if str(n).startswith('start'):p=p-Z*6\n k=group+'/'+str(n)")
s=s.replace("knee=two(hip,ankle,.466,.453,R@xyz(.8,i*.94,.046))","knee=two(hip,ankle,.466,.453,lerp(xyz(1.,i*.06,0.),R@xyz(.8,i*.94,.046),smooth(1.94,2.62,t)))")
s=s.replace("pole=R@xyz(-.51,.65*i,-1.)","pole=lerp(xyz(-1.,.10*i,-1.),R@xyz(-.51,.65*i,-1.),smooth(1.79,2.35,t))")
s=s.replace("def play(t):",(w/'stride.inc').read_text('utf8')+'\ndef play(t):')
s=s.replace("-.49*(1-smooth(.45,1.77,t))","-.49*(1-smooth(1.715,2.226,t))")
s=s[:s.index(" if t<2.58:")]+""" if t<2.69:
  p,body,F,hands,look=runner(t,p,body,F,hands,look,P,R)
"""+s[s.index(' if t>=T:',s.index(" if t<2.58:")):]
s=s.replace("if t<2.69:\n  p,body","if t<2.69:\n  p,body")
(w/'motion.py').write_text(s,'utf8')
for n in ['render.py','encode.py','qa.py','checkblend.py']:
 s=(h/n).read_text('utf8').replace('block_hands_v4','block_stride_v4')
 (w/n).write_text(s,'utf8')

