from pathlib import Path
import sys,hashlib,json
R=Path(__file__).resolve().parents[1]
W=R.parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
import numpy as np,re,csv,math
from math import sin,cos,radians
u=R/'k2004_floor03'
a=json.loads((u/'verified-unity.json').read_text(encoding='utf8'))
proof=Path(a['proof'])
assets=Path(a['project'])/'Assets/C1'
anim=(assets/'LibraryC1/k2004/k2004.anim').read_text('utf8').split('  m_FloatCurves:')[1].split('  m_PPtrCurves:')[0]
def rot(x=0,y=0,z=0):
    cx,cy,cz=map(lambda a:cos(radians(a)),(x,y,z))
    sx,sy,sz=map(lambda a:sin(radians(a)),(x,y,z))
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
def unit(v):return v/np.linalg.norm(v)
def joint(root,goal,pole):
    aim=goal-root
    dist=np.clip(np.linalg.norm(aim),.002,.8609)
    x=(.431**2-.43**2+dist**2)/(2*dist)
    side=unit(pole-unit(aim)*np.dot(unit(aim),pole))
    return root+unit(aim)*x+side*math.sqrt(max(0,.431**2-x*x))
def vec(row,name):
    return np.array([float(row[name+d]) for d in 'XYZ'])
def curve(t,knots):
    if t<=knots[0][0]: return knots[0][1]
    for lo,hi in zip(knots,knots[1:]):
        if lo[0]<=t<=hi[0]:
            h=hi[0]-lo[0];a=(t-lo[0])/h
            return (1+2*a)*(1-a)**2*lo[1]+a*(1-a)**2*h*lo[3]+a*a*(3-2*a)*hi[1]+a*a*(a-1)*h*hi[2]
    return knots[-1][1]
fields={}
for b in anim.split('  - serializedVersion: 2\n    curve:')[1:]:
    knots=[tuple(float(q) for q in row) for row in re.findall('time: (.+)\n        value: (.+)\n        inSlope: (.+)\n        outSlope: (.+)\n',b)]
    attr=re.search('attribute: (.+)\n',b).group(1)
    fields[attr]=knots
print(list(fields))
motion=list(csv.DictReader((proof/'motion.tsv').read_text('utf8').splitlines(),delimiter='\t'))
contacts=list(csv.DictReader((proof/'contacts.tsv').read_text('utf8').splitlines(),delimiter='\t'))
face=rot(y=math.degrees(math.atan2(-2.8,.61)))
up=np.array([0,1,0])
res=[]
def minimum(a,b,sections,depth):
    axis=b-a
    proj=math.sqrt(max(0,1-unit(axis)[1]**2))
    return min(float(a[1]+y*axis[1]-proj*max(rx,rz)*(1+1.33*depth)) for y,rx,rz in sections)
for i,(m,c) in enumerate(zip(motion,contacts)):
    v={name:curve(i/50,knots) for name,knots in fields.items()}
    drop=v['follow'];stretch=v['send']
    root=vec(m,'root')
    base=face@rot(91*drop,0,-14*drop)
    spin=base@rot(0,-9+19*stretch+5*drop,-2*stretch)
    feet=[]
    for j,(name,side,pitch) in enumerate((('L',-1,-21-23*drop),('R',1,6+30*drop))):
        ankle=vec(m,name+'heel')
        hip=root+spin@np.array([.094*side,0.,0.])
        pole=base@rot(y=pitch)@np.array([0,0,1])
        knee=joint(hip,ankle,pole)
        thigh=minimum(hip,knee,[(.037,.032,.032),(.19,.054,.057),(.65,.07,.078),(.92,.078,.086),(1.055,.076,.076),(1.12,.055,.055)],.045)
        calf=minimum(knee,ankle,[(-.112,.06,.06),(.024,.086,.086),(.076,.092,.092),(.115,.079,.079),(.153,.084,.084),(.204,.066,.066)],.037)
        el=vec(m,name+'elbow')
        wrist=vec(m,'rightWrist') if j else vec(c,'leftHand')
        lower_arm=minimum(el,wrist,[(-.183,.001,.001),(-.164,.034,.034),(-.102,.061,.061),(-.029,.072,.072),(.084,.074,.074),(.134,.068,.068),(.202,.073,.073),(.28,.063,.063),(.338,.065,.065),(.43,.047,.047),(.32,.052,.052),(.412,.054,.054),(.75,.038,.038),(.97,.034,.034),(1.012,.029,.029)],.022)
        feet.extend([knee[1],min(thigh,calf),lower_arm])
    inferred_hip=np.array([-.021-.097*drop,0,.022+.233*v['travel']])
    check=[]
    for j,(x,z,shift) in enumerate([(-.143,-.127,.031),(.136,.146,-.037)]):
        actual=base.T@(vec(m,'LR'[j]+'heel')-root)
        check.extend([abs(actual[0]+inferred_hip[0]-x),abs(actual[2]+inferred_hip[2]-((1-drop)*z+drop*(inferred_hip[2]+shift)))])
    result=[i,round(drop,6),*[round(float(k),6) for k in feet],round(float(max(check)),7)]
    res.append(result)
    if i in [0,25,39,47,50,54,55,57,59,60,63,66,70,77,88,96]:print(result)
print('reprojection error in metres',max(r[-1] for r in res))
with (u/'support_recomputed.tsv').open('w',encoding='utf8',newline='') as f:
    w=csv.writer(f,delimiter='\t')
    w.writerow(['U','fold','Lknee_jointY','Lknee_surface_min_lower_bound','Lforearm_surface_min_lower_bound','Rknee_jointY','Rknee_surface_min_lower_bound','Rforearm_surface_min_lower_bound','max_planar_validation_error'])
    w.writerows(res)
