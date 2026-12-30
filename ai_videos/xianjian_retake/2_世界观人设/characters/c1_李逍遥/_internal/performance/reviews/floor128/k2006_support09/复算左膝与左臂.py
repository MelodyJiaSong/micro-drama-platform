from pathlib import Path
import numpy as np, re, csv, math, json
from math import radians,sin,cos
out=Path(__file__).resolve().parent
import sys
W=out.parents[2]
pr=W/'runtime/blind_floor128_2006_support09/C1Motion'
assets=pr/'Assets/C1'
pub=next((W.parents[1]/'actions').glob('k2006_*'))/'Unity/support09'
local=pr.parent/'_internal/performance/renders/proof/k2006'
proof=pub if 'published' in sys.argv else local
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
def table(file):return list(csv.DictReader((proof/file).read_text('utf8').splitlines(),delimiter='\t'))
motion,contacts,limbs,ground=[table(n+'.tsv') for n in ('motion','contacts','limbs','ground')]
assert len(motion)==len(contacts)==len(limbs)==len(ground)==82
yaw=math.degrees(math.atan2(-2.8,.61));face=rot(y=yaw)
def gate(a,b,c,d,t):return ease(a,b,t)*(1-ease(c,d,t))
def xyz(joint):return np.array([float(l[joint+d]) for d in 'xyz'])
rows=[];h=[];drift=[];clamps=[];zmax=0
for i,(m,c,l,g) in enumerate(zip(motion,contacts,limbs,ground)):
    assert int(m['frame'])==int(c['U'])==int(l['U'])==int(g['U'])==i
    assert float(m['ms'])==5150+i*20
    assert np.array_equal(vec(m,'rightWrist'),xyz('RW')) and np.array_equal(vec(c,'leftHand'),xyz('LW'))
    for s in 'LR':
        assert np.array_equal(vec(m,s+'elbow'),xyz(s+'E')) and np.array_equal(vec(m,s+'heel'),xyz(s+'A'))
        for a,b in [('SE',.318),('EW',.283),('HK',.431),('KA',.43)]:
            zmax=max(zmax,abs(float(np.linalg.norm(xyz(s+a[0])-xyz(s+a[1])))-b))
    v={name:curve(i/50,knots) for name,knots in fields.items()}
    turn=v['turn'];stretch=v['send'];bow=v['bow']
    low=gate(32,45,51,63,i);retreat=gate(30,41,54,65,i)
    root=vec(m,'root')
    ankle=vec(m,'Lheel');elbow=vec(m,'Lelbow');wrist=vec(c,'leftHand')
    spin=face@rot(0,-7-5*turn-8*low,turn*3)
    hip=root+spin@np.array([-.094,0,0])
    ly=-21-5*turn+(-58+21+5*turn)*v['leftStep']
    bend=(-3-86*gate(32,41,53,62,i)-ly)*gate(29,36,55,64,i)
    pole=face@rot(y=ly+(bend if abs(bend)>.001 else 0))@np.array([0,0,1])
    knee=joint(hip,ankle,pole,.431,.43)
    lean_y=-7-2*turn+9*stretch-6*low
    lean=face@rot(6+13*bow+67*low,lean_y,-5*low)
    shoulder=root+np.array([0,.086,0])+lean@np.array([-.18,.305*1.163,0])
    outside=rot(y=lean_y)@np.array([-.75,-.65,-.48])
    bias=outside*(1-retreat)+np.array([-1.42,-.06,.113])*retreat
    elbowtest=joint(shoulder,wrist,face@bias,.318,.283)
    armoffset=np.array([-.216,.22-.093*stretch,.263-.15*stretch])*(1-low)+low*np.array([-.435,.0522-root[1],.566])
    armoffset[0]-=.072*math.sin(low*math.pi)
    if low>0:
        shlocal=face.T@(shoulder-root)
        d=shlocal-armoffset
        armoffset[1]=max(armoffset[1],shlocal[1]-math.sqrt(max(0,.593**2-d[0]**2-d[2]**2)))
    wristest=root+face@armoffset
    path=.706*np.array([-.541,0,-.841])
    rootcheck=face@(np.array([.018,0,.019])+path*v['travel'])
    anklecheck=face@(np.array([-.143-.029*v['leftStep'],.092+v['leftLift'],-.127+.368*v['leftStep']])+path*(.655*v['leftStep']))
    err=max(np.linalg.norm((root-rootcheck)[[0,2]]),np.linalg.norm(ankle-anklecheck),np.linalg.norm(elbow-elbowtest),np.linalg.norm(shoulder-xyz('LS')),np.linalg.norm(hip-xyz('LH')),np.linalg.norm(knee-xyz('LK')),np.linalg.norm(wristest-wrist))
    nearest=min((*segseg(a,b,p,q),bone,limb) for a,b,bone in [(shoulder,elbow,'upper'),(elbow,wrist,'lower')] for p,q,limb in [(hip,knee,'thigh'),(knee,ankle,'shin')])
    n,s,t,bone,limb=nearest
    logged=min(segseg(xyz(a),xyz(b),xyz(p),xyz(q))[0] for a,b in [('LS','LE'),('LE','LW')] for p,q in [('LH','LK'),('LK','LA')])
    far=min(segseg(xyz(a),xyz(b),xyz(p),xyz(q))[0] for a,b in [('LS','LE'),('LE','LW')] for p,q in [('RH','RK'),('RK','RA')])
    ek=np.linalg.norm(elbow-knee);wk=np.linalg.norm(wrist-knee)
    feet=[float(g['Lfoot']),float(g['Rfoot'])]
    for side in 'LR':
        if float(g[side+'foot'])==0 and i and float(ground[i-1][side+'foot'])==0:
            drift.append((float(np.linalg.norm(vec(m,side+'heel')-vec(motion[i-1],side+'heel'))),i,side))
    near=float(g['Lhand'])
    if near<=.001:h.append((wrist,i))
    clamps.append((float(m['armClamp']),i))
    vals=[err*1000,n*1000,logged*1000,abs(n-logged)*1000,ek*1000,wk*1000,far*1000,near*1000,feet[0]*1000,feet[1]*1000,float(g['cloth'])*1000]
    row=[i,*[round(float(e),4) for e in vals],bone,limb]
    rows.append(row)
print('max limb-length discrepancy mm',round(zmax*1000,6),'max planted-foot drift mm',round(max(drift)[0]*1000,5),'frame',max(drift)[1:],'armClamp',max(clamps))
print('hand <=1 mm',h[0][1],h[-1][1],len(h),'drift max mm',round(max(np.linalg.norm(a-b) for a,i in h for b,j in h)*1000,3))
print('worst projection mm',max(v[1] for v in rows),'worst axis error mm',max(v[4] for v in rows),'max minfoot gap mm',max(min(v[9:11]) for v in rows))
print('U38-55 min L arm/L leg, LE/LK,LW/LK,L arm/R leg,cloth',[(j,min((v[j],v[0]) for v in rows[38:56])) for j in (2,5,6,7,11)])
print('full min same',[(j,min((v[j],v[0]) for v in rows)) for j in (2,5,6,7,11)])
for i in (30,38,42,45,49,51,54,55,56):print(rows[i])
with (out/('published_check.tsv' if proof==pub else 'joint_check.tsv')).open('x',encoding='utf8',newline='') as f:
    wr=csv.writer(f,delimiter='\t',lineterminator='\n')
    wr.writerow(['U','max_reproject_error_mm','closest_axis_mm','logged_axis_mm','axis_delta_mm','LE_LK_mm','LW_LK_mm','leftArm_rightLeg_mm','Lhand_min_mm','Lfoot_min_mm','Rfoot_min_mm','cloth_min_mm','left_arm','left_leg'])
    wr.writerows(rows)
