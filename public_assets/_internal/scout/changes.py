"""Local changes in the common assembly. No changes to a linked material, mesh or camera."""
from __future__ import annotations
from math import cos, sin, pi, tau
from random import Random

import bpy
from blocks import Stage,loop
from court26 import X,Z,F
from dressing import crock,oil_lamp,table
from settlement import Kit,pigments
from palette import RECIPES


class Layer(Stage):
    def __init__(self,layer):
        self.active=layer
        self.cache={}
        self.rnd=Random(126)
        self.r=self.rnd.uniform


def textile(s,x,y,z,width,height,mat,scallops,tilt=0):
    # Folded, sewn cloth with a curved lower edge. The back is open to preserve the window light.
    nu,nv=48,12
    points=[]; faces=[]
    for j in range(nv+1):
        t=j/nv
        for i in range(nu+1):
            u=i/nu
            wave=.057*sin(6*tau*u+.4*t)+.033*sin(9*tau*u+.91*t)
            edge=height-.078*cos(tau*scallops*u)+.045*sin(3*tau*u)
            points.append((width*(u-.5)+.061*t*t,tilt*t+wave-.053*t*sin(3*tau*u),-edge*t))
            k=j*(nu+1)+i
            if i>0 and j>0:faces.append((k-nu-2,k-1,k,k-nu-1))
    s.mesh('青布折褶',points,faces,mat,(x,y,z),smooth=True)
    for j in (nv-1,nv):
        for i in range(nu):
            k=j*(nu+1)+i
            a,b=points[k],points[k+1]
            s.tube('亚麻缝边',(x+a[0],y+a[1],z+a[2]),(x+b[0],y+b[1],z+b[2]),.012,'sandwood',n=6)


def dress_entry(s):
    # The bronze fastenings sit on the exterior faces of the stone piers, clear of shutters.
    for d in (-1,1):
        for u in [2.146,3.478,6.157]:
            x=X+d*u
            s.beam('挂幔斜撑',(x,27.025,F+3.178),(x,25.743,F+4.253),.094,.106,'cedar')
            s.beam('檐挂',(x,27.15,F+4.248),(x,25.687,F+4.248),.114,.132,'cedar')
            s.post('铜钉',x,25.769,F+4.104,F+4.388,.081,'bronze')
    s.beam('门前横木',(X-6.673,25.762,F+4.22),(X+6.673,25.762,F+4.22),.094,.127,'cedar')
    for i in range(-2,3):
        height=1.012 if i==0 else 1.25
        textile(s,X+2.639*i,25.75,F+4.193,2.635,height,'bluecloth',2,-.26)
    for d in (-1,1):
        x=X+d*5.862
        textile(s,x,25.587,F+3.847,.758,3.273,'bluecloth',1)
        s.tube('布幔坠杆',(x-.438,25.607,F+.588),(x+.438,25.607,F+.588),.034,'bronze')
        for j in range(3):
            s.post('穗坠',x+.308*(j-1),25.587,F+.366,F+.61,.026,'sandwood',r2=.011)


def drying(s):
    # The surveyed east walk runs at X + 6.784. All supports sit on the outer side of it.
    r=Random(65)
    k=Kit(s,'晾叶篮与垂挂草束')
    for y in [9.13,13.08,17.081]:
        a=X+7.638
        for sign in [-1,1]:
            for side in [-1,1]:
                h=y+sign*1.169
                k.box((a+side*.216,h,Z+1.108),(.066,.074,2.227),'cedar')
                k.box((a+side*.216,h,Z+.091),(.123,.147,.171),'bronze')
            k.box((a,h,Z+2.126),(.589,.089,.084),'cedar')
        k.box((a,y,Z+2.137),(.074,2.624,.08),'cedar')
        for j in range(3):
            z=Z+.282+.329*j
            for q in [-1,1]:k.box((a+.244*q,y,z),(.075,2.365,.079),'cedar')
            for d in range(16):
                k.box((a,y-1.068+d*.141,z+.024),(.512,.103,.022),'sandwood')
            for _ in range(74):
                x=a+r.uniform(-.159,.159); u=y+r.uniform(-1,1)
                k.rod((x,u,z+.041),(x+r.uniform(-.081,.086),u+r.uniform(-.14,.14),z+r.uniform(.046,.11)),
                      .019,r.choice(['moss','sandwood','wood']),5,.003)
        for j in range(7):
            v=y-.963+.316*j
            for _ in range(15):
                k.rod((a,v,Z+2.11),(a+r.uniform(-.14,.14),v+r.uniform(-.125,.125),Z-r.random()*.31+1.823),
                      .009,'moss' if j%3 else 'sandwood',6,.025)
            k.rod((a,v,Z+2.006),(a,v,Z+2.065),.053,'sandwood',8)
    k.finish(.003)


def cabinet(s,x,y,b):
    # The drawers stay individually readable at the interior camera.
    k=Kit(s,'分药柜 · 斗屉、木销与铜环')
    k.box((x,y,b+1.181),(2.908,.541,2.267),'cedar')
    for z,d,w in [(.088,.18,3.13),(.19,.075,3.025),(2.337,.081,3.07),(2.427,.119,3.253)]:
        k.box((x,y,b+z),(w,.727,d),'wood')
    for i in range(7):
        a=x+(i-3)*.404
        for j in range(7):
            h=b+.379+.289*j
            u=y+.283+(.123 if (i,j) in [(1,1),(5,3)] else 0)
            k.box((a,(u+y)/2,h),(.381,u-y+.022,.261),'wood' if (i+j)%3 else 'cedar')
            k.box((a,u+.026,h),(.278,.032,.164),'cedar')
            k.rod((a,u+.029,h),(a,u+.096,h),.027,'bronze',10,.036)
            k.box((a,u+.046,h+.068),(.161,.012,.031),'ivory')
    for sign in [-1,1]:
        k.box((x+sign*1.465,y+.276,b+1.23),(.084,.128,2.124),'wood')
    k.finish(.006)
    for i in [-2,-1,0,1,2]:
        crock(s,x+i*.479,y+.037,b+2.488,.141+.029*(i%3),'lune' if i%2 else 'terra',True)


def fit_out(s):
    cabinet(s,X-4.427,28.337,F)
    table(s,'诊案',X-3.947,29.593,F,2.795,.865,.891,'cedar',True)
    for d in [-1,1]:table(s,'诊凳',X-3.015,29.593+.757*d,F,.568,.363,.476,'wood')
    for j in range(5):
        x=X-4.92+j*.44
        crock(s,x,29.531+.116*cos(j),F+.895,.099+.033*(j%3),'terra' if j%3 else 'lune',True)
    oil_lamp(s,X-5.042,29.258,F+.897,.863)
    # Three hand-built pierced timber screens along the back of the bed.
    k=Kit(s,'折屏 · 格扇和交错榫卯')
    for i in range(3):
        yaw=.205*(-1 if i%2 else 1)
        c,d=cos(yaw),sin(yaw)
        def at(u,v,w):return (X+3.975+(i-1)*1.189+u*c-v*d,34.01+u*d+v*c,F+w)
        for side in [-1,1]:
            k.box(at(side*.556,0,1.071),(.076,.095,2.133),'cedar',yaw)
            k.box(at(side*.556,0,.059),(.109,.328,.096),'bronze',yaw)
        for z in [.166,.927,1.882,2.052]:
            k.box(at(0,0,z),(1.173,.117,.071),'wood',yaw)
        k.box(at(0,0,.556),(1.057,.045,.704),'bluecloth',yaw)
        for l in range(7):
            k.box(at((l-3)*.143,0,1.412),(.017,.041,.931),'cedar',yaw)
        for l in range(5):
            k.box(at(0,0,1.076+l*.161),(1.064,.037,.018),'cedar',yaw)
        for side in [-1,1]:
            for sign in [-1,1]:
                k.beam(at(side*.426,.053,1.411),at(0,.053,1.411+sign*.409),.032,.037,'bronze')
        k.rod(at(0,.019,.553),at(0,.062,.553),.123,'bronze',24)
    k.finish(.006)


def heat(name,color,power):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*color,1)
    if not mat.node_tree:mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    out=tree.nodes.new('ShaderNodeOutputMaterial')
    e=tree.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value=(*color,1)
    e.inputs['Strength'].default_value=power
    tree.links.new(e.outputs[0],out.inputs['Surface'])
    return mat


def soot():
    mat=bpy.data.materials.new('梁烟 · 炭粉')
    mat.diffuse_color=(.016,.009,.006,1)
    if not mat.node_tree:mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    out=tree.nodes.new('ShaderNodeOutputMaterial')
    p=tree.nodes.new('ShaderNodeVolumePrincipled')
    p.inputs['Color'].default_value=(.071,.049,.047,1.)
    p.inputs['Anisotropy'].default_value=.081
    tex=tree.nodes.new('ShaderNodeTexCoord')
    noise=tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=3.47
    noise.inputs['Detail'].default_value=5.8
    ramp=tree.nodes.new('ShaderNodeMapRange')
    ramp.inputs['From Min'].default_value=.336
    ramp.inputs['From Max'].default_value=.692
    ramp.inputs['To Max'].default_value=2.9
    tree.links.new(tex.outputs['Generated'],noise.inputs['Vector'])
    tree.links.new(noise.outputs['Fac'],ramp.inputs['Value'])
    tree.links.new(ramp.outputs['Result'],p.inputs['Density'])
    tree.links.new(p.outputs[0],out.inputs['Volume'])
    return mat


def vapor(s,mat,pos,radius,length,seed,drift):
    """Small, closed, procedurally lofted flame or smoke volume with a ragged silhouette."""
    x,y,z=pos
    pts=[];faces=[];n=11
    for j in range(13):
        t=j/12
        a=drift*t+radius*.52*sin(8*t+seed)*t
        b=.43*radius*sin(9*t+seed*.4)
        w=radius*(.057+sin(pi*(t**.55))**1.41)*(1.1-.712*t)
        for i,u in enumerate(loop(n)):
            r=w*(1+.25*sin(3*u+seed+12*t)+.181*cos(5*u-seed+9*t))
            pts.append((a+r*cos(u),b+r*sin(u),length*t))
            k=j*n+i
            if j:faces.append((k-n,j*n-n+(i+1)%n,j*n+(i+1)%n,k))
    faces.extend([tuple(reversed(range(n))),tuple(range(12*n,13*n))])
    o=s.mesh('烟带' if '梁烟' in mat.name else '焰舌',pts,faces,'bronze',(x,y,z),smooth=True)
    o.data.materials[0]=mat
    o.visible_shadow=False


def burning(s):
    r=Random(44)
    colors=[heat('焰心 · 金白',(1,.489,.089),13.6),heat('明焰 · 橙',(1,.148,.008),8.32),
            heat('焰缘 · 暗红',(.924,.064,.007),3.856)]
    smoke=soot()
    for x,y,h,length in [(X-4.836,29.754,.915,1.615),(X-3.715,29.738,.894,.785),
                          (X-4.463,28.762,1.511,2.173),(X-5.501,28.735,2.356,1.732)]:
        for j in range(21):
            u=x+r.uniform(-.281,.281)
            v=y+r.uniform(-.146,.142)
            size=r.uniform(.4,1)*length
            vapor(s,colors[(j+1)%3],(u,v,F+h-.094+r.uniform(0,.18)),r.uniform(.037,.157),size,
                  r.uniform(1,11),r.uniform(-.271,.213))
        vapor(s,smoke,(x,y,F+h+.476),.676,min(3.31,5.6-h),r.random()*8,.591)
        data=bpy.data.lights.new('火光','POINT')
        data.energy=405*length
        data.color=(1,.189,.021)
        data.shadow_soft_size=.515
        s.item('火光',data,(x,y+.164,F+h+.467))
        for _ in range(31):
            u=x+r.uniform(-.613,.621); v=y+r.uniform(-.278,.292)
            q=F+h+r.uniform(.35,2.3)
            o=s.tube('火星',(u,v,q),(u+.013,v,q+r.uniform(.013,.065)),.008,'bronze',.003,5,0.)
            o.data.materials[0]=colors[1]
    for j in range(17):
        s.box('余烬', (X-4.959+r.uniform(-.612,.516),29.915+r.uniform(-.16,.116),F+.909),
              (r.uniform(.018,.116),r.uniform(.038,.102),.031),'iron',.007,r.uniform(-1,1))


def exterior_smoke(s):
    smoke=soot()
    for j in range(6):
        vapor(s,smoke,(X-5.371+j*.273,26.89,F+2.451+.21*sin(j)),.386+j*.095,2.951+j*.64,2.716*j,-.19-j*.443)
    for i in range(2):
        data=bpy.data.lights.new('窗外余光','POINT')
        data.energy=123.5
        data.color=(1,.231,.026)
        data.shadow_soft_size=.725
        s.item('西窗透光',data,(X-5.332+i*.78,26.953,F+2.017))


def add_changes(site,plan,wrappers):
    pigments()
    # Lookup resolves to the linked source materials by their native names.
    RECIPES.update({'lune':('淡灰石','9f9d8f','e9e8de',.769,.843,0,.018),
                    'terra':('赭石砖','824c35','bf8358',.316,.777,0,.016)})
    handlers={('ENV026','refit','quiet-house'):dress_entry,('ENV026','refit','quiet'):fit_out,
              ('ENV026','refit','east-portico'):drying,('ENV026','fire','quiet-house'):exterior_smoke,
              ('ENV026','fire','quiet'):burning}
    groups={}
    for state,row in plan['variants'].items():
        group=bpy.data.collections.new('增量 · '+row['title'])
        group['delta']=state
        group['scope']=row['at']
        group.color_tag='COLOR_01'
        groups[state]=group
        for target,label in row['changes'].items():
            bucket=bpy.data.collections.new('增量 · '+label)
            bucket['target']=wrappers[target].name
            group.children.link(bucket)
            handlers[site,state,target](Layer(bucket))
            for o in bucket.objects:
                o['change_space']=target
                o['variant']=state
    return groups
