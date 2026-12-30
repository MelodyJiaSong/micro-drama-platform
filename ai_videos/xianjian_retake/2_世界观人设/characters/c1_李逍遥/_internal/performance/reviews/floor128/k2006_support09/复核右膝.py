from pathlib import Path
u=Path(__file__).resolve().parent
src=(u/'复算左膝与左臂.py').read_text('utf8')
exec(src.split('rows=[];h=[];drift=[];clamps=[];zmax=0')[0])
from PIL import Image,ImageDraw
def lathe(sections,N,pleat=0,depth=0):
    V=[]
    for j,(y,rx,rz,z) in enumerate(sections):
        t=j/(len(sections)-1);ring=[]
        for i in range(N):
            a=2*math.pi*i/N;k=1+depth*(sin(pleat*a+.75*t)+.33*sin((pleat*2+1)*a-.64*t))
            ring.append([sin(a)*rx*k,y,z+cos(a)*rz*k])
        V.append(ring)
    return np.array(V)
boot=lathe([(-.084,.059,.133,.069),(-.06,.061,.135,.07),(-.028,.058,.126,.062),(.001,.054,.073,.018),(.055,.055,.062,0),(.085,.048,.048,0)],36)
wrap=lathe([(t,r,r,0) for t,r in ((.15,.068),(.22,.079),(.42,.071),(.83,.052),(.96,.057),(1.024,.05))],56,7,.014)
def tri(v):
    a=v[:-1];b=np.roll(a,-1,axis=1);c=v[1:];d=np.roll(c,-1,axis=1)
    return np.stack([a,b,c,b,d,c],axis=2).reshape(-1,3,3)
def dot(a,b):
    return (a*b).sum(axis=-1)
def crosses(seg,tri):
    # Finite wrap edge vs finite boot face in boot coordinates, excluding parallel or coincident faces.
    base=seg[:,0,None,:];vec=(seg[:,1]-seg[:,0])[:,None,:]
    a,b,c=tri.transpose((1,0,2));e=b-a;f=c-a;h=np.cross(vec,f);det=dot(e,h)
    idet=np.where(abs(det)>1e-13,1/np.where(det!=0,det,1),0)
    s=base-a;u=idet*dot(s,h);q=np.cross(s,e);v=idet*dot(vec,q);t=idet*dot(f,q)
    hit=(abs(det)>1e-13)&(u>1e-8)&(v>1e-8)&(u+v<1-1e-8)&(t>1e-8)&(t<1-1e-8)
    a,b=np.nonzero(hit)
    return base[a,0]+vec[a,0]*t[a,b,None]
def sample(hip,knee,ankle,dir,side,bend):
    axis=unit(ankle-knee)
    pole=face@rot(y=dir+bend)@np.array([0,0,1])
    raw=joint(hip,ankle,pole,.431,.43)
    if side=='R' and raw[1]<.097:
        ab=unit(ankle-hip);center=hip+np.dot(raw-hip,ab)*ab
        pole=unit(knee-center)
    forward=unit(pole-np.dot(pole,axis)*axis)
    right=np.cross(axis,forward)
    foot=face@rot(y=dir);trans=np.stack([right,ankle-knee,forward],axis=1)
    wrap_in_boot=((wrap@trans.T)+knee-ankle)@foot
    hits=crosses(np.concatenate([np.stack([wrap_in_boot[:-1],wrap_in_boot[1:]],axis=2).reshape(-1,2,3),np.stack([wrap_in_boot,np.roll(wrap_in_boot,-1,axis=1)],axis=2).reshape(-1,2,3)]),tri(boot))
    return hits,raw[1],np.degrees(math.acos(np.clip(np.dot(-axis,foot[:,2]),-1,1))),ankle+foot@np.array([0,-.092,.201])
rows=[];prior={};saved=[]
for i,(l,g) in enumerate(zip(limbs,ground)):
    v={name:curve(i/50,knots) for name,knots in fields.items()}
    turn=v['turn']
    ly=-21-5*turn+(-58+21+5*turn)*v['leftStep'];ry=6+12*turn
    for side,angle in (('L',ly),('R',ry)):
        bend=(-3-86*gate(32,41,53,62,i)-ly)*gate(29,36,55,64,i) if side=='L' else 0
        hip,knee,ankle=[xyz(side+k) for k in 'HKA'];h=float(g[side+'foot'])
        hits,raw,sep,toe=sample(hip,knee,ankle,angle,side,bend if abs(bend)>.001 else 0)
        if len(hits):
            idx=int(np.argmax(hits[:,2]));p=hits[idx];x,y,z=p*1000
        else:x=y=z=0
        pk,pa,pt,ph=prior.get(side,(knee,ankle,toe,1));prior[side]=(knee,ankle,toe,h)
        row=[i,side,h*1000,angle,sep,raw*1000,knee[1]*1000,1000*np.linalg.norm(knee-pk),1000*np.linalg.norm((ankle-pa)[[0,2]]),1000*np.linalg.norm((toe-pt)[[0,2]]),int(h==0 and ph==0),len(hits),int((hits[:,2]>.105).sum()),x,y,z,*list(toe*1000)]
        rows.append([round(float(z),5) if isinstance(z,(float,np.floating)) else z for z in row])
        if i in (45,51,53,54,55,56,57,58,59,60) and side=='R':print(rows[-1][:16])
        if side=='R' and 51<=i<=60:saved.append((i,knee,ankle,toe,sep))
with (u/'双靴和小腿.tsv').open('x',encoding='utf8',newline='') as f:
    wr=csv.writer(f,delimiter='\t',lineterminator='\n')
    wr.writerow('U side sole_mm yaw_deg angle_ankle_knee_vs_shoe_deg rawKneeHeight_mm kneeHeight_mm kneeDelta_mm ankleHorizontal_mm toeHorizontal_mm plantedPair surfaceHits hitsZgt105 farthestX_mm farthestY_mm farthestZ_mm toeX_mm toeY_mm toeZ_mm'.split());wr.writerows(rows)
for side in 'LR':
    part=[r for r in rows if r[1]==side]
    print(side,'ground gap ranges',[i for i,r in enumerate(part) if r[2]>0])
    print('count fixed ground',sum(r[10] for r in part),'worst planted ankle, toe',*[max((r[c],r[0]) for r in part if r[10]) for c in [8,9]])
    print('min angle',min((r[4],r[0]) for r in part),'forward hits',[(r[0],r[15]) for r in part if r[12]])
    print('peak knee movement',max((r[7],r[0]) for r in part))
    if side=='R':
        print('R toe drift 54–57',math.dist(part[54][-3:],part[57][-3:]))
        print('R toe drift 45–57',math.dist(part[45][-3:],part[57][-3:]))
view=local.parents[1]/'scrub/k2006'
frames=[51,54,55,56,57,58]
sheet=Image.new('RGB',(3*480,2*400),(20,28,37));draw=ImageDraw.Draw(sheet)
for j,i in enumerate(frames):
    _,knee,a,toe,sep=next(s for s in saved if s[0]==i)
    img=Image.open(view/f'Side_{i}.png').convert('RGB')
    x,y=j%3*480,j//3*400
    crop=img.crop((556,442,1036,692));sheet.paste(crop,(x,y));draw.text((x+10,y+253),f'U{i}   Side   Angle {sep:.1f} deg',fill='white')
    def project(pt):return x+92+int(530*(pt[0]-a[0])),y+292-int(530*(pt[2]-a[2]))
    q=lambda pt:(x+340+int(490*(pt[0]-a[0])),y+330-int(490*(pt[1]-a[1])))
    def top(pt):return x+271+int(365*(pt[0]-a[0])),y+392-int(305*(pt[2]-a[2]))
    for pt,clr in [(knee,'#f6bb55'),(toe,'#4cd7d4')]:
        draw.line((top(a),top(pt)),fill=clr,width=3)
        xx,yy=top(pt);draw.ellipse((xx-4,yy-4,xx+4,yy+4),fill=clr)
    draw.text((x+292,y+285),'top view',fill='white')
    draw.text((x+292,y+301),'ankle to knee',fill='#f6bb55')
    draw.text((x+292,y+317),'ankle to toe',fill='#4cd7d4')
sheet.save(u/'右膝与足背.png')
