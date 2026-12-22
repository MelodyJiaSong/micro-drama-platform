from pathlib import Path
import numpy as np,json
p=Path(__file__).resolve().parent
def readmat(d):
 keys=json.loads((d/'keys.json').read_text('utf8'))
 m=np.load(d/'mats.npy',mmap_mode='r')
 return m,keys
new,k=readmat(p);old,ko=readmat(p/'before_sword')
assert k==ko and np.array_equal(new[72:],old[72:])
def points(key,q):
 a=new[:,k.index(key)]
 return a[:,:,:3]@np.array(q)+a[:,:,3]
blade=points('01_Jian/BLADE',[1.55,0,0])
spans=[]
for leg in ['1','-1']:
 boot='02_Xiao/boot'+leg
 heel=points(boot,[-.1,0,0]);toe=points(boot,[.205,0,0])
 gap=min(float(np.min(t[:44,0]-blade[:44,0]))for t in [heel,toe])
 assert gap>.06,gap
 u=np.minimum(heel[44:50,2],toe[44:50,2])-blade[44:50,2]
 assert u.min()>.055,u
 spans.append({'foot':leg,'min_behind_m':gap,'min_below_m':float(u.min())})
print(spans,flush=True)
(p/'blade_clearance.json').write_text(json.dumps(dict(horizontal=[1,44],vertical=[45,50],gaps=spans,same_after=72),indent=2),'utf8')

