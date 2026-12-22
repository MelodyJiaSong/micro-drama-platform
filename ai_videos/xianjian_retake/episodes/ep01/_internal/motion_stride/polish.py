from pathlib import Path
w=Path(__file__).resolve().parent
f=w/'motion.py';t=f.read_text('utf8')
t=t.replace("revolve('cuff',[(-.56,.079,.077),(-.36,.08,.076),(.061,.071,.068),(.5,.056,.055)],14)","revolve('cuff',[(-.273,.087,.087),(-.247,.087,.087),(-.196,.08,.079),(.061,.071,.068),(.481,.056,.055),(.535,.049,.049)],20)")
t=t[:t.index("  link(fn,'sock'")]+"""  link(fn,'sock'+sign,knee,lerp(knee,ankle,.30),.079,hem,'taper',R@X)
"""+t[t.index("  fn('boot'"):]
t=t.replace('for f,name in [(1,\'A • Ascend\'),(60,\'Plant\')',"""for f,name in [(1,'A • Run'),(37,'Load'),(42,'Launch'),(56,'Leading foot'),(59,'Both feet')""").replace("(721,'Impact'),(770,'Reach')","(721,'Impact'),(737,'Brace'),(777,'Reach')")
assert "(-.273,.087" in t and "link(fn,'seam'" not in t
f.write_text(t,'utf8')

