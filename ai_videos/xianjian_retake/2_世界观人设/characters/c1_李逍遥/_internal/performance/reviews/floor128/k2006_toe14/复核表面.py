from pathlib import Path
u=Path(__file__).resolve().parent
exec((u/'复核双腿.py').read_text('utf8').split('rows=[];details=[];samples={}')[0])
def rings(cols,n=56,p=0,d=0):
    return lathe([(a,b,b,0) for a,b in cols],n,p,d)
def binding(side,leg):
    hand=1 if side=='R' else -1
    count=54 if leg else 63
    row=np.arange(count+1)[:,None];u=row/count
    a=np.arange(42)[None,:]*(2*np.pi/42)
    f=np.clip(u+.027*np.sin(a*hand+u*5)*np.sin(np.pi*u)+.008*np.sin(3*a+7*u),0,1)
    lift=.0022*((row%9)/9)**1.45+.00075*np.cos(17*a-32*u)+.0008*np.sin(4*a+22*u)
    h=(.191+.701*f) if leg else (.35+.636*f)
    r=(.0795-.0277*f if leg else .058-.0239*f)+lift
    return np.stack([r*np.sin(a),h,r*np.cos(a)],axis=-1)
band={(s,k):binding(s,k) for s in 'LR' for k in (False,True)}
inner=rings([(-.05,.074),(.16,.088),(.57,.075),(.73,.072),(.84,.081),(1.06,.064),(1.125,.052),(1.18,.023),(1.19,.001)],56,7,.028)
outer=rings([(-.279,.009),(-.205,.063),(-.084,.088),(.06,.101),(.36,.104),(.60,.109),(.623,.097),(.61,.088)],56,8,.019)
cuff=rings([(.563,.109),(.583,.11),(.599,.109)],56,8,.022)
fold=rings([(-.183,.001),(-.164,.034),(-.102,.061),(-.029,.072),(.084,.074),(.134,.068),(.202,.073),(.28,.063),(.338,.065),(.43,.047)],56,7,.022)
bracer=rings([(.32,.052),(.412,.054),(.75,.038),(.97,.034),(1.012,.029)],36)
palm=lathe([(-.014,.026,.02,0),(.036,.039,.018,0),(.076,.038,.014,0),(.085,.026,.011,0)],36)
sphere=rings([(sin(t),max(.0001,cos(t))) for t in np.linspace(-math.pi/2,math.pi/2,17)],24)
def slerp(a,b,t):
    v=unit(a);w=unit(b)
    theta=math.acos(float(np.clip(v@w,-1,1)))
    if theta<1e-6:return v
    return v*cos(theta*t)+unit(w-v*(w@v))*sin(theta*t)
def arm(side,i):
    st=-1 if side=='L' else 1
    sh,el,wr=[xyz(side+s) for s in 'SEW']
    vals={k:curve(i/50,v) for k,v in fields.items()}
    low=gate(31,45,51,66,i);stretch=vals['send']
    lean=-7-2*vals['turn']+9*stretch-6*low
    grip=(.45-.414*low)*(.84 if side=='L' else 1.)
    sweep=gate(28,39,52,69,i)
    pitch=-(1-sweep)*math.atan(.72*stretch)+2.315*sweep
    inward=.96*gate(27,34,39,45,i)+.98*gate(55,62,64,70,i)-.82*gate(30,36,39,46,i)
    up=slerp(np.array([0,-.61*stretch,1]),np.array([.1,0,1]),low) if side=='L' else unit(np.array([-inward,-sin(pitch),cos(pitch)]))
    facing=slerp(rot(y=lean)@np.array([1.,0,.08]),np.array([0,-1.,0]),low) if side=='L' else rot(y=lean)@np.array([-1.,0,.08])
    normal=unit(facing-up*(facing@up));x=unit(np.cross(up,normal))
    matrix=face@np.stack([x,up,normal],axis=1)
    surfaces={}
    for key,m in [('inner',inner),('outer',outer),('cuff',cuff)]:
        surfaces[key]=map_world(m,sh,el,face[:,2])
    for key,m in [('fold',fold),('bracer',bracer),('wristBands',band[side,False])]:
        surfaces[key]=map_world(m,el,wr,face[:,0])
    hand={'wrist':(sphere*np.array([.032,.037,.026]))@matrix.T+wr,'palm':palm@matrix.T+wr}
    for d in range(5):
        thumb=d==4
        x=-.032 if thumb else (d-1.5)*.018
        y=.025 if thumb else .067 if d==3 else .074
        size=.057 if thumb else .061 if d==3 else .088 if d==1 else .079
        r=.0118 if thumb else .00935
        pos=wr+matrix@np.array([x*st,y,.009 if thumb else 0])
        pro=matrix@(rot(32+24*grip,0,st*(24-41*grip)) if thumb else rot(9+66*grip,0,st*(1.5-d)*(1+6*.28)))
        distal=pos+pro[:,1]*(.5*size)
        ti=pro@rot(35+38*grip if thumb else 4+86*grip,0,0)
        hand['knuckle'+str(d)]=(sphere*np.array([r*.973,.0121,r*.934]))@pro.T+pos+(pro[:,0]*(.006*st) if thumb else 0)
        hand['proximal'+str(d)]=rings([(-.004,r),(.31*size,.94*r),(.58*size,.98*r)],36)@pro.T+pos
        hand['knuckle2_'+str(d)]=sphere*r@ti.T+distal
        hand['distal'+str(d)]=rings([(0,.97*r),(.36*size,.85*r),(.48*size,.72*r),(.5*size,.002)],36)@ti.T+distal
    return surfaces,hand
def leg(side,i):
    rec=sk[2*i+int(side=='R')]
    out=world(rec,side,i);an=xyz(side+'A');kn=xyz(side+'K')
    # Derive the exact wrap frame from the ring at angle 0 and at 90 degrees.
    axis=an-kn;origin=kn+.15*axis
    f=unit(out['wrap'][0,0]-origin);r=unit(out['wrap'][0,14]-origin)
    out['lace']=band[side,True]@np.stack([r,axis,f],axis=0)+kn
    return out
def compact(mesh,bb,slack=0):
    lt,ht=bb
    a=tri(mesh)
    return a[((a.max(axis=1)+slack>=lt)&(a.min(axis=1)-slack<=ht)).all(axis=1)]
def tri_edges(a):
    return np.concatenate((a[:,[0,1]],a[:,[1,2]],a[:,[2,0]]),axis=0)
def contacts(a,b):
    left=compact(a,bounds(b));right=compact(b,bounds(a))
    if len(left)==0 or len(right)==0:return np.empty((0,3))
    out=[]
    for first,second in [(left,right),(right,left)]:
        e=tri_edges(first)
        for group in range(0,len(e),128):
            out.append(intersects(e[group:group+128],second))
    return np.vstack(out)
def scale(mesh):
    v=mesh.reshape(-1,3);return v.min(axis=0),v.max(axis=0)
def bbdist(a,b):
    return np.linalg.norm(np.maximum(np.maximum(a[0]-b[1],b[0]-a[1]),0))
def ext_measure():
    result=[];events=[];checks=0
    for i,t in enumerate(limbs):
        global l
        l=t
        groups={}
        for s in 'LR':
            groups[s+'a'],groups[s+'h']=arm(s,i);groups[s+'l']=leg(s,i)
        stats=[]
        for s in 'LR':
            for label,name in [('a','forearm'),('h','hand'),('l','leg')]:
                meshes=groups[s+label]
                keys=['fold','bracer','wristBands'] if label=='a' else list(meshes) if label=='h' else ['knee','wrap','thigh','lace']
                delta=1000*(min(meshes[key][:,:,1].min() for key in keys)-float(ground[i][s+name]))
                stats.append(round(delta,6))
        hits=0;prox=None;offset=[]
        boxes={label:{key:scale(surf) for key,surf in meshes.items()} for label,meshes in groups.items()}
        for aa,bb in [('La','Ll'),('La','Rl'),('Ra','Ll'),('Ra','Rl'),('Lh','Ll'),('Lh','Rl'),('Rh','Ll'),('Rh','Rl'),('Ll','Rl'),('Ll','Ll'),('Rl','Rl')]:
            for name,a in groups[aa].items():
                for key,b in groups[bb].items():
                    if aa==bb and not (name in ('lace','wrap','knee','thigh') and key in ('boot','sole')):continue
                    checks+=1
                    dist=bbdist(boxes[aa][name],boxes[bb][key])
                    if dist>1e-8:continue
                    pts=contacts(a,b)
                    if aa==bb and name in ('wrap','lace') and key=='boot' and len(pts):
                        rec=sk[2*i+int(aa[0]=='R')]
                        bootq=face@rot(y=float(rec['yaw_deg']))@rot(x=float(rec['heel_deg']))
                        pts=pts[((pts-xyz(aa[0]+'A'))@bootq)[:,2]>.105]
                    if len(pts):
                        events.append([i,aa+name,bb+key,len(pts),*[round(x,5) for x in pts[0]*1000]])
                        hits+=1
        result.append([i,*stats,hits])
        if i%10==0 or hits:print(i,'deviation',stats,'hits',events[-hits:][:10] if hits else [],flush=True)
    print('check total',checks,'hit groups',len(events),'max absolute deviations',np.abs(np.array(result)[:,1:7]).max(axis=0),flush=True)
    for name,titles,rows in [('表面交叉.tsv','U Lforearm_diff_mm Lhand_diff_mm Lleg_diff_mm Rforearm_diff_mm Rhand_diff_mm Rleg_diff_mm unexpected_hits',result),('表面交点.tsv','U first second hit_count hitX_mm hitY_mm hitZ_mm',events)]:
        with (u/name).open('x',encoding='utf8',newline='') as f:
            wr=csv.writer(f,delimiter='\t',lineterminator='\n');wr.writerow(titles.split());wr.writerows(rows)
if __name__=='__main__':ext_measure()
