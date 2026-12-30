from pathlib import Path
u=Path(__file__).resolve().parent
exec((u/'复核表面.py').read_text('utf8').split('def ext_measure(')[0])
def ray(base,dir,m):
    a,b,c=tri(m).transpose((1,0,2))
    e=b-a;f=c-a;h=np.cross(dir,f);det=dot(e,h)
    idet=np.where(abs(det)>1e-13,1/np.where(det!=0,det,1),0)
    s=base-a;u=idet*dot(s,h);q=np.cross(s,e);v=idet*dot(dir,q);t=idet*dot(f,q)
    hits=(abs(det)>1e-13)&(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)
    return sorted(set(np.round(t[hits]*1000,4)))
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
big=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',21)
def section(a,x,y,n,m):
    t=(tri(m)-a)@np.stack([x,y,n],axis=1)
    p=t[:,[0,1,2]];q=t[:,[1,2,0]]
    mask=(p[:,:,2]>0)!=(q[:,:,2]>0)
    p=p[mask];q=q[mask];part=p+(q-p)*(-p[:,2]/(q-p)[:,2])[:,None]
    return part[:,:2].reshape(-1,2,2)*1000
sheet=Image.new('RGB',(3*526,2*512),(14,25,36))
rows=[]
for i in range(47,55):
    l=limbs[i]
    aa,_=arm('R',i);ll=leg('R',i)
    sh,el,hip,knee,ankle=[xyz(s) for s in ('RS','RE','RH','RK','RA')]
    (gap,g1,g2),lo,hi,lk=min([(segseg(sh,el,hip,knee),hip,knee,'thigh'),(segseg(sh,el,knee,ankle),knee,ankle,'wrap')],key=lambda t:t[0][0])
    a=sh+(el-sh)*g1;b=lo+(hi-lo)*g2
    x=unit(b-a);norm=unit(el-sh);y=unit(np.cross(norm,x))
    ar={name:ray(a,x,mesh) for name,mesh in aa.items()}
    lg={name:ray(a,x,mesh) for name,mesh in ll.items()}
    A=ar['inner'][-1];B=ar['outer'][-1] if ar['outer'] else None;C=lg['thigh'][0] if lg['thigh'] else None
    row=[i,g1,g2,*a*1000,*b*1000,gap*1000,A,B,C,A-C if C else None,B-C if B and C else None]
    rows.append([round(float(x),5) if x is not None else '' for x in row])
    if not (48<=i<=53):continue
    card=Image.new('RGB',(526,512),(14,25,36));d=ImageDraw.Draw(card)
    def pt(z):return 153+round(z[0]*1.28),230-round(z[1]*1.28)
    def center(tag,q,col):
        xx,yy=pt(q);d.ellipse((xx-4,yy-4,xx+4,yy+4),fill=col,outline='white')
        d.text((xx,yy-27),tag,font=font,fill='white',anchor='mt')
    header=card.crop((0,0,526,74))
    for ix in np.arange(-100,301,50):
        d.line((pt((ix,-122)),pt((ix,122))),fill='#223846')
    for iy in np.arange(-100,101,50):
        d.line((pt((-115,iy)),pt((280,iy))),fill='#223846')
    for mesh,c in [(ll['wrap'],'#568991'),(ll['thigh'],'#36F1CB'),(aa['outer'],'#FDB74D'),(aa['inner'],'#F59956')]:
        for p,q in section(a,x,y,norm,mesh):d.line((pt(p),pt(q)),fill=c,width=2)
    card.paste(header,(0,0))
    d.line((pt((0,0)),pt((gap*1000,0))),fill='#D9EBFA',width=2)
    if C==None:continue
    if A>C:d.line((pt((C,0)),pt((A,0))),fill='#FE466B',width=6)
    for v in (A,C):d.line((pt((v,-5)),pt((v,5))),fill='white',width=2)
    center('臂轴',(0,0),'#FDB74D');center('腿轴',(gap*1000,0),'#36F1CB')
    d.text((16,10),f'U{i}   右上臂与右大腿轴距 {gap*1000:.2f} mm',font=big,fill='white')
    d.text((16,45),'内外袖',font=font,fill='#FDB74D');d.text((102,45),'大腿',font=font,fill='#36F1CB')
    d.text((174,45),'小腿',font=font,fill='#719FAA');d.text((244,45),'白线为轴距',font=font,fill='#D9EBFA')
    d.text((400,45),'每格 50 mm',font=font,fill='#D9EBFA')
    d.rectangle((0,391,526,512),fill='#0E1924')
    d.text((16,395),f'臂轴至大腿近面 {C:.2f} mm　至内袖 {A:.2f} mm',font=font,fill='#D9EBFA')
    d.text((16,428),('内袖与大腿重叠 ' if A>C else '内袖与大腿间隙 ')+f'{abs(A-C):.2f} mm',font=big,fill='#FF617C' if A>C else 'white')
    d.text((16,470),(('外袖与大腿重叠 ' if B>C else '外袖与大腿间隙 ')+f'{abs(B-C):.2f} mm' if B else '此截面已越过外袖，详见网格最近距离'),font=font,fill='#FFD289')
    d.rectangle((0,0,525,511),outline='#315165')
    sheet.paste(card,(((i-48)%3)*526,((i-48)//3)*512))
sheet.save(u/'右上臂与大腿截面.png')
if (u/'右上臂与大腿截面.tsv').exists():
    assert [list(map(str,r)) for r in rows]==list(csv.reader((u/'右上臂与大腿截面.tsv').read_text('utf8').splitlines(),delimiter='\t'))[1:]
else:
    with (u/'右上臂与大腿截面.tsv').open('x',encoding='utf8',newline='') as f:
        wr=csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('U shoulderToElbow hipToKnee Ax_mm Ay_mm Az_mm Bx_mm By_mm Bz_mm axisGap_mm innerEnd_mm outerEnd_mm legStart_mm innerOverlap_mm outerOverlap_mm'.split())
        wr.writerows(rows)
for row in rows:print(row)
