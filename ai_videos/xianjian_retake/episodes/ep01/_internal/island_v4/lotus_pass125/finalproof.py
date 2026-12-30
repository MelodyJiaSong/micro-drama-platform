from pathlib import Path
import numpy as np,json,cv2,shutil
B=Path(__file__).parent
p=Path('.audit/adhoc_agents/2026-12-25/lotus125c')
p.mkdir(exist_ok=True,parents=True)
t=json.loads((B/'track.json').read_bytes())['shots']
for ext in ('txt','jsonl'):shutil.copyfile(p.parent/'lotus123'/('first.'+ext),p/('first.'+ext))
groups=[[(r['mid'],j+i+1)for i,r in enumerate(t[j:j+16])] for j in range(0,80,16)]
groups.append([(f,None)for f in (3312,3324,3339,3354,3368,3382,3397,3412,3425,3439,3451,3463,3474,3487,3500,3512)])
groups.append([(f,None)for f in (3522,3524,3526,3530,3546,3560,3570,3584,3596,3607,3628,3640,3652,3670,3696,3722)])
groups.append([(f,None)for f in (1292,1294,1303,1334,1410,1442,1470,1505,2100,2195,2834,2869,3149,3152,3177,3214)])
groups.extend([[(f,None)for f in frames]for frames in [(2319,2324,2332,2341,2350,2357,2366,2386,2394,2409,2419,2426,2432,2435,2454,2472),(2841,2859,2866,2871,2875,2878,2880,2888,3514,3519,3521,3523,3524,3525,3528,3530)]])
for j,frames in enumerate(groups):
 a=[]
 for f,n in frames:
  im=cv2.imread(str(B/'both'/f'f{f:04}.png'))
  x=cv2.resize(im[:,:960],(416,234),interpolation=cv2.INTER_AREA)
  cv2.rectangle(x,(0,0),(137,19),(7,13,15),-1)
  cv2.putText(x,('M%02d '%n if n else '')+f'{(f-1)/24:.2f}s',(5,15),cv2.FONT_HERSHEY_SIMPLEX,.46,(231,255,255),1,cv2.LINE_AA)
  a.append(x)
 cv2.imwrite(str(p/f'prev{j}.jpg'),np.vstack([np.hstack(a[i:i+4]) for i in range(0,len(a),4)]))
print('done')
