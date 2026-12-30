from edgegame import *
p=ar.home/'edge';f=ar.Frames(p);r=rd(p/'capture.json')
def check():
 pix={}; rows=[]
 for k,z in r['states'].items():
  for frac in ([.45,.78,.92,.99] if int(k)in [197,198,199,202] else [.96]):
   n=f.at(z['start']+(z['end']-z['start'])*frac)
   path=p/f'{k}_{n}.png';f.still(n).save(path);pix[f'{k}_{n}']=path
   rows.append(dict(step=k,coords=[z['x'],z['y']],frame=n,ts=int(f.ts[n]),image=rel(path)))
 sheet(pix,'checkedge',4,262,175)
 wr(p/'evidence.json',rows)
 f.close()
if __name__=='__main__':check()
