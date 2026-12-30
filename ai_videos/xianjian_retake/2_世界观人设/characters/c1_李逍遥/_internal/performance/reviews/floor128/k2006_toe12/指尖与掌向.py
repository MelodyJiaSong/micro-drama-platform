from pathlib import Path
u=Path(__file__).resolve().parent
exec((u/'复核表面.py').read_text('utf8').split('def ext_measure(')[0])
def deg(x,y):return math.degrees(math.acos(np.clip(unit(x)@unit(y),-1,1)))
def driver(t):
    return curve(t/50,fields['send'])*.72+.05
def low(t):return gate(31,45,51,66,t)
def handaxis(t):return slerp(np.array([0.,driver(t)-.05,1]),np.array([0.,.05,-1.]),low(t))
def real(t):
    s=fields['send']
    return curve(t/50,s)
pts=[];rows=[]
old=u.parent/'k2006_toe11'
prev=list(csv.DictReader((pub.parent/'toe11/motion.tsv').read_text('utf8').splitlines(),delimiter='\t'))
assert len(prev)==len(motion)==82
def solve(t0,t1):
    lo,hi=t0,t1
    for _ in range(42):
        mid=(lo+hi)*.5
        if driver(lo)*driver(mid)<0:hi=mid
        else:lo=mid
    return (lo+hi)*.5
tips=[]
for i,(l,m) in enumerate(zip(limbs,motion)):
    aa,hh=arm('R',i)
    tip=hh['distal0'][-1].mean(axis=0)
    wrist=xyz('RW')
    knuckle=hh['knuckle2_0'].mean(axis=(0,1))
    # distal0 mesh ends at .0395 m; the engine marker uses .039 m.
    knuckle=hh['distal0'][0].mean(axis=0)
    test=knuckle+unit(tip-knuckle)*.039
    actual=vec(m,'fingertip')
    tips.append(np.linalg.norm(test-actual)*1000)
    oldreproj=vec(prev[i],'fingertip')-vec(prev[i],'rightWrist')
    pose=actual-wrist
    rows.append([i,round(float(real(i)),8),round(float(driver(i)),8),round(float(low(i)),6),round(float(1000*np.linalg.norm(oldreproj-pose)),5),round(float(tips[-1]),5),round(deg(handaxis(i-1),handaxis(i)) if i else 0,5),round((float(m['rightWristY'])-float(motion[i-1]['rightWristY']))*1000,5) if i else 0,round(1000*(actual[1]-float(motion[i-1]['fingertipY'])),5) if i else 0])
    if i and driver(i)*driver(i-1)<=0 and 0<low(i)<1:
        r=solve(i-1,i)
        # Evaluate finite changes at normal frame sampling and at a 20% tempo grid.
        j=math.floor(r*5)/5
        small=deg(handaxis(j),handaxis(j+.2))
        limit=min(low(r),1-low(r))*360
        pts.append([i-1,i,round(r,6),round(low(r),6),round(limit,4),round(deg(handaxis(i-1),handaxis(i)),4),round(j,1),round(j+.2,1),round(small,4)])
print('crossings',pts)
print('max reprojection',max(tips),'max old delta',max(t[4] for t in rows))
for i in [32,33,34,35,40,41,42,43,53,54,55,56]:print(rows[i])
for fn,head,data in [('右掌方向复核.tsv','U send driver low prev_relative_tip_delta_mm reprojection_error_mm palm_step_deg wrist_dy_mm tip_dy_mm',rows),('右掌换向.tsv','startU endU antipodalU low theoretical_limit_deg step_deg slowU1 slowU2 theoretical_slow_step_deg',pts)]:
    with (u/fn).open('x',encoding='utf8',newline='') as f:
        wr=csv.writer(f,delimiter='\t',lineterminator='\n');wr.writerow(head.split());wr.writerows(data)
