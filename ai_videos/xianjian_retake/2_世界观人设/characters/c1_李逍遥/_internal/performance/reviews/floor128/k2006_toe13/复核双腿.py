from pathlib import Path
import sys
u=Path(__file__).resolve().parent
exec((u/'复核右膝.py').read_text('utf8').split('def sample(')[0])
trouser=lathe([(.037,.032,.032,0),(.19,.054,.057,0),(.65,.07,.078,0),(.92,.078,.086,0),(1.055,.076,.076,0),(1.12,.055,.055,0)],56,7,.045)
loose=lathe([(t,r,r,0) for t,r in ((-.112,.06),(.024,.086),(.076,.092),(.115,.079),(.153,.084),(.204,.066))],56,8,.037)
def map_world(mesh,start,end,pole):
    axis=unit(end-start)
    forward=unit(pole-np.dot(pole,axis)*axis)
    right=np.cross(axis,forward)
    return mesh@np.stack([right,end-start,forward],axis=0)+start
def world(sk,side,i):
    hip,knee,ankle=[xyz(side+k) for k in 'HKA']
    ang=float(sk['yaw_deg']);heel=float(sk['heel_deg']);adj=gate(38,44,57,66,i)
    bend=(-3-86*gate(32,41,53,62,i)-ang)*gate(29,36,55,64,i) if side=='L' else -11*adj+18*gate(46,57,57,64,i)
    up=.45*adj+.5*gate(46,57,57,64,i) if side=='R' else 0
    rotfoot=face@rot(y=ang)@rot(x=heel)
    pole=face@rot(y=ang+(bend if abs(bend)>.001 else 0))@np.array([0.,0,1])+np.array([0.,up,0])
    raw=joint(hip,ankle,pole,.431,.43)
    if side=='R' and raw[1]<.097:
        ab=unit(ankle-hip);center=hip+np.dot(raw-hip,ab)*ab
        pole=unit(knee-center)
    return dict(boot=boot@rotfoot.T+ankle,sole=sole@rotfoot.T+ankle,wrap=map_world(wrap,knee,ankle,pole),knee=map_world(loose,knee,ankle,pole),thigh=map_world(trouser,hip,knee,pole))
def bounds(v):return v.min(axis=(0,1)),v.max(axis=(0,1))
def crossmesh(a,b):
    la,ha=bounds(a);lb,hb=bounds(b)
    if np.any(la>hb) or np.any(lb>ha):return np.empty((0,3))
    return np.vstack((intersects(edges(a),tri(b)),intersects(edges(b),tri(a))))
sk=table0=list(csv.DictReader((u/'双靴和小腿.tsv').read_text('utf8').splitlines(),delimiter='\t'))
rows=[];details=[];samples={}
for i,(l,g) in enumerate(zip(limbs,ground)):
    al=world(sk[i*2],'L',i);ar=world(sk[i*2+1],'R',i)
    if 53<=i<=58:samples[i]=(al,ar)
    knee_ankle=np.linalg.norm(xyz('LA')-xyz('RK'))*1000
    err=[]
    for n,surf in [('L',al),('R',ar)]:
        calc=min(m[:,:,1].min() for name,m in surf.items() if name in ('knee','thigh','wrap'))
        err.append(abs(calc-float(g[n+'leg']))*1000)
    row=[i,round(knee_ankle,5),*[round(x,5) for x in err]]
    for lname,left in al.items():
        for rname,right in ar.items():
            hits=crossmesh(left,right)
            row.append(len(hits))
            if len(hits):
                details.append([i,lname,rname,len(hits),*[round(x,4) for x in np.r_[hits.min(axis=0),hits.max(axis=0),hits[0]]*1000]])
    rows.append(row)
    if max(row[4:])>0:print('U',i,'left-right separation',round(knee_ankle,1),'pairs',[(r[1],r[2],r[3]) for r in details if r[0]==i],flush=True)
print('max contact profile error mm for L and R',*[max((r[k],r[0]) for r in rows) for k in [2,3]],flush=True)
for fn,cols,tab in [('双腿交叉.tsv',['U','LA_RK_mm','Lmesh_ground_delta_mm','Rmesh_ground_delta_mm',*[f'L{a}_R{b}' for a in al for b in ar]],rows),('双腿交点.tsv','U L R hits xMin_mm yMin_mm zMin_mm xMax_mm yMax_mm zMax_mm hit0X_mm hit0Y_mm hit0Z_mm'.split(),details)]:
    if (u/fn).exists():
        stored=list(csv.reader((u/fn).read_text('utf8').splitlines(),delimiter='\t'))
        assert stored==[cols]+[[str(x) for x in r] for r in tab]
        continue
    with (u/fn).open('x',encoding='utf8',newline='') as f:
        wr=csv.writer(f,delimiter='\t',lineterminator='\n');wr.writerow(cols);wr.writerows(tab)
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
big=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',21)
view=local.parents[1]/'scrub/k2006'
m=Image.new('RGB',(3*480,2*632),(14,25,36));draw=ImageDraw.Draw(m)
for j,(idx,(al,ar)) in enumerate(samples.items()):
    l=limbs[idx];x,y=j%3*480,j//3*632
    im=Image.open(view/f'Contact_{idx}.png').convert('RGB')
    m.paste(im.crop((270,215,750,505)),(x,y))
    draw.text((x+13,y+294),f"U{idx}    左踝至右膝 {rows[idx][1]:.1f} mm",font=big,fill='white')
    draw.text((x+13,y+330),'左靴',font=font,fill='#2CDDD3')
    draw.text((x+80,y+330),'右膝裤料',font=font,fill='#FDB74D')
    draw.text((x+185,y+330),'两面交点',font=font,fill='#FF4668')
    draw.text((x+362,y+330),'水平俯视',font=font,fill='#E1EBF3')
    def top(a):return (x+241+round(376*(a[0]-.06)),y+486-round(376*(a[2]+.235)))
    for mesh,clr in [(al['boot'],'#2CDDD3'),(ar['knee'],'#FDB74D')]:
        for ring in mesh:
            pts=[top(p) for p in ring];draw.line(pts+[pts[0]],fill=clr,width=1)
        for k in range(0,mesh.shape[1],6):draw.line([top(p) for p in mesh[:,k]],fill=clr,width=1)
    hits=crossmesh(al['boot'],ar['knee'])
    for p in hits:
        xx,yy=top(p);draw.ellipse((xx-1,yy-1,xx+1,yy+1),fill='#FF4668')
    for key,col in [('LA','#2CDDD3'),('RK','#FDB74D')]:
        xx,yy=top(xyz(key));draw.ellipse((xx-4,yy-4,xx+4,yy+4),fill=col,outline='white')
    draw.text((x+13,y+598),f"靴面{'相交' if len(hits) else '未见相交'}　绑腿{'相交' if len(crossmesh(al['wrap'],ar['knee'])) else '未见相交'}",font=font,fill='#D7E2E9')
m.save(u/'双腿净空.png')
