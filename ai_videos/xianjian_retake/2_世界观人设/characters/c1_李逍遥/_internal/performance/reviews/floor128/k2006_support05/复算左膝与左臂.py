from pathlib import Path
import numpy as np, re, csv, math, json
from math import radians,sin,cos
out=Path(__file__).resolve().parent
q=json.loads((out/'verified-unity.json').read_text('utf8'))
assets=Path(q['pr'])/'Assets/C1'
proof=Path(q['proof'])
anim=(assets/'LibraryC1/k2006/k2006.anim').read_text('utf8').split('  m_FloatCurves:')[1].split('  m_PPtrCurves:')[0]
def rot(x=0,y=0,z=0):
    cx,cy,cz=map(lambda a:cos(radians(a)),(x,y,z))
    sx,sy,sz=map(lambda a:sin(radians(a)),(x,y,z))
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
def unit(v):return v/np.linalg.norm(v)
def joint(root,goal,pole,a,b):
    aim=goal-root
    dist=np.clip(np.linalg.norm(aim),abs(a-b)+.001,a+b-.0001)
    x=(a*a-b*b+dist*dist)/(2*dist)
    side=unit(pole-unit(aim)*np.dot(unit(aim),pole))
    return root+unit(aim)*x+side*math.sqrt(max(0,a*a-x*x))
def ease(a,b,t):
    u=max(0,min(1,(t-a)/(b-a)))
    return u*u*(3-2*u)
def vec(row,name):return np.array([float(row[name+d]) for d in 'XYZ'])
def curve(t,knots):
    if t<=knots[0][0]: return knots[0][1]
    for lo,hi in zip(knots,knots[1:]):
        if lo[0]<=t<=hi[0]:
            h=hi[0]-lo[0];a=(t-lo[0])/h
            return (1+2*a)*(1-a)**2*lo[1]+a*(1-a)**2*h*lo[3]+a*a*(3-2*a)*hi[1]+a*a*(a-1)*h*hi[2]
    return knots[-1][1]
def pointseg(p,a,b):
    u=float(np.clip(np.dot(p-a,b-a)/np.dot(b-a,b-a),0,1))
    return np.linalg.norm(p-a-u*(b-a)),u
def segseg(a,b,c,d):
    s,t=np.linalg.lstsq(np.stack([b-a,c-d],axis=1),c-a,rcond=None)[0]
    opts=[]
    if 0<=s<=1 and 0<=t<=1:opts.append((np.linalg.norm((a+s*(b-a))-(c+t*(d-c))),s,t))
    for j,z in enumerate([a,b]):
        n,t=pointseg(z,c,d);opts.append((n,j,t))
    for j,z in enumerate([c,d]):
        n,s=pointseg(z,a,b);opts.append((n,s,j))
    return min(opts)
fields={}
for b in anim.split('  - serializedVersion: 2\n    curve:')[1:]:
    knots=[tuple(float(q) for q in row) for row in re.findall('time: (.+)\n        value: (.+)\n        inSlope: (.+)\n        outSlope: (.+)\n',b)]
    attr=re.search('attribute: (.+)\n',b).group(1)
    fields[attr]=knots
print(list(fields))
motion=list(csv.DictReader((proof/'motion.tsv').read_text('utf8').splitlines(),delimiter='\t'))
contacts=list(csv.DictReader((proof/'contacts.tsv').read_text('utf8').splitlines(),delimiter='\t'))
face=rot(y=math.degrees(math.atan2(-2.8,.61)))
rows=[]
for i,(m,c) in enumerate(zip(motion,contacts)):
    v={name:curve(i/50,knots) for name,knots in fields.items()}
    turn=v['turn'];stretch=v['send'];bow=v['bow']
    low=ease(32,45,i)*(1-ease(51,63,i))
    root=vec(m,'root')
    ankle=vec(m,'Lheel');elbow=vec(m,'Lelbow');wrist=vec(c,'leftHand')
    spin=face@rot(0,-7-5*turn-8*low,turn*3)
    hip=root+spin@np.array([-.094,0,0])
    pole=face@rot(y=-21-17*turn)@np.array([0,0,1])
    knee=joint(hip,ankle,pole,.431,.43)
    lean=face@rot(6+13*bow+58*low,-7-2*turn+9*stretch,-8*low)
    shoulder=root+np.array([0,.086,0])+lean@np.array([-.18,.305*1.163,0])
    elbowtest=joint(shoulder,wrist,face@rot(y=-7-2*turn+9*stretch)@np.array([-.75,-.65,-.48]),.318,.283)
    path=.706*np.array([-.541,0,-.841])
    rootcheck=face@(np.array([.018,0,.019])+path*v['travel'])
    anklecheck=face@(np.array([-.143-.072*low,0,-.127+.328*v['leftStep']])+path*(.655*v['leftStep']))
    err=max(np.linalg.norm((root-rootcheck)[[0,2]]),np.linalg.norm((ankle-anklecheck)[[0,2]]),np.linalg.norm(elbow-elbowtest))
    nearest=min((*segseg(a,b,p,q),bone,limb) for a,b,bone in [(shoulder,elbow,'upper'),(elbow,wrist,'lower')] for p,q,limb in [(hip,knee,'thigh'),(knee,ankle,'shin')])
    n,s,t,bone,limb=nearest
    kneearm,kfrac=pointseg(knee,shoulder,elbow)
    row=[i,round(float(err)*1000,4),round(n*1000,3),bone,round(s,4),limb,round(t,4),round(kneearm*1000,3),round(kfrac,4),round(knee[1],5),round(elbow[1],5),round(wrist[1],5)]
    if i in (0,23,38,39,40,42,43,45,47,49,51,52,53,54,55,56,57,66,81):print(row)
    rows.append(row)
print('max error mm',max(r[1] for r in rows))
with (out/'joint_check.tsv').open('w',encoding='utf8',newline='') as f:
    wr=csv.writer(f,delimiter='\t',lineterminator='\n')
    wr.writerow(['U','max_reproject_error_mm','closest_axis_mm','left_arm','arm_fraction','left_leg','leg_fraction','knee_to_upper_arm_mm','upper_arm_fraction','leftKneeY_m','leftElbowY_m','leftWristY_m'])
    wr.writerows(rows)
