from pathlib import Path
u=Path(__file__).resolve().parent
exec((u/'复核表面.py').read_text('utf8').split('def ext_measure(')[0])
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16);title=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',21)
data=list(csv.DictReader((u/'右臂右腿净空.tsv').read_text('utf8').splitlines(),delimiter='\t'))
def section(base,x,y,n,m):
    t=(tri(m)-base)@np.stack([x,y,n],axis=1)
    p=t[:,[0,1,2]];q=t[:,[1,2,0]]
    mask=(p[:,:,2]>0)!=(q[:,:,2]>0)
    p=p[mask];q=q[mask];vec=p+(q-p)*(-p[:,2]/(q-p)[:,2])[:,None]
    return vec[:,:2].reshape(-1,2,2)*1000
board=Image.new('RGB',(1512,840),'#121F2E')
for i in range(48,54):
    l=limbs[i];d=data[i]
    sh=xyz('RS');el=xyz('RE')
    aa,_=arm('R',i);ll=leg('R',i)
    p,q=[np.array([float(d[k+a+'_mm'])*.001 for a in 'XYZ']) for k in ['arm','leg']]
    delta=np.linalg.norm(q-p)*1000;assert abs(delta-float(d['gap_mm']))<.00005
    x=unit(q-p);n=unit(np.cross(x,el-sh));y=np.cross(n,x);base=(p+q)*.5
    card=Image.new('RGB',(504,420),'#121F2E');g=ImageDraw.Draw(card)
    def pt(z):return 252+int(round(z[0]*1.34)),232-int(round(z[1]*1.34))
    for k in range(-200,201,50):
        g.line((pt((k,-146)),pt((k,119))),fill='#233748')
        g.line((pt((-188,k)),pt((188,k))),fill='#233748')
    for mesh,color in [(ll['wrap'],'#4B8DB2'),(ll['thigh'],'#44D5CA'),(aa['outer'],'#FFBA54'),(aa['inner'],'#DD805A')]:
        for a,b in section(base,x,y,n,mesh):g.line((pt(a),pt(b)),color,width=2)
    g.rectangle((0,0,504,77),fill='#121F2E')
    g.text((14,8),f'U{i}     外袖与大腿相隔 {delta:.2f} mm',font=title,fill='white')
    for j,k,c in [(15,'外袖','#FFBA54'),(75,'内袖','#DD805A'),(135,'右大腿','#44D5CA'),(225,'两面最近点','#D3DEEB'),(393,'每格 50 mm','#AABCDA')]:
        g.text((j,47),k,font=font,fill=c)
    p1=pt((-delta*.5,0));q1=pt((delta*.5,0));g.line((p1,q1),fill='white',width=3)
    for x0,y0 in (p1,q1):g.ellipse((x0-3,y0-3,x0+3,y0+3),fill='white')
    g.rectangle((0,0,503,419),outline='#3F5063')
    board.paste(card,(((i-48)%3)*504,((i-48)//3)*420))
board.save(u/'右袖与右腿最近点.png')
