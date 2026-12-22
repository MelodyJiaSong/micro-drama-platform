from pathlib import Path
w=Path(__file__).resolve().parent
old=w/'before_sword';old.mkdir(exist_ok=True)
import shutil
for n in ['motion.py','keys.json','camera.json','geometry.npz','mats.npy','chase.blend']:
 if not (old/n).exists():shutil.copy2(w/n,old/n)
t=(old/'motion.py').read_text('utf8')
t=t[:t.index('  P+=xyz(move(t,[(0,-4.53)')]+"""  # Stay visibly behind the trailing foot until the jump. Catch up under both boots at the apex.
  off=move(t,[(0,-4.53),(.81,-3.32),(1.42,-2.797),(1.685,-2.614),(1.793,-2.485),(1.866,-2.168),(1.94,-1.49),(2.032,-.545),(2.10,-.124),(2.161,-.011),(2.212,0),(2.28,0)])
  low=move(t,[(0,.279),(1.12,.191),(1.41,.154),(1.77,.129),(1.882,.141),(2.03,.239),(2.2,.351)])
  P=xyz(P.x+off,P.y-.29*(1-smooth(1.817,2.16,t)),lerp(low,P.z,smooth(2.01,2.154,t)))
  R=lerpM(ry(-.014),R,smooth(1.976,2.144,t))
"""+t[t.index(" sword(P,R,t)\n # Feet target"):]
(w/'motion.py').write_text(t,'utf8')

