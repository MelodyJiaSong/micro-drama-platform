from pathlib import Path
import sys
out=Path(__file__).resolve().parent
sys.path.insert(0,str(Path('Pal98/_capture').resolve()))
from cartography import *
m,pix,fr,alpha,*_=mapimg(119)
pix[alpha>0]=fr[alpha>0]
im(pix).crop((720,1170,1740,1920)).save(out/'game.png')


