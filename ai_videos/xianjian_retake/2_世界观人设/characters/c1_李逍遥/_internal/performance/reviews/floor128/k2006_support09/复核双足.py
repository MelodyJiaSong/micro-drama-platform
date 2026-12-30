from pathlib import Path
R=Path(__file__).resolve().parents[1]
W=R.parents[1]
C=W.parents[1]
import csv,math,subprocess
from PIL import Image, ImageDraw
u=R/'k2006_support09';b=next((C/'actions').glob('k2006_*'))/'Unity/support09'
pf=W/'runtime/blind_floor128_2006_support09/_internal/performance/renders/proof/k2006'
def data(n):return list(csv.DictReader((pf/n).read_text('utf8').splitlines(),delimiter='\t'))
cam=data('cameras.tsv')[0]
tilt=math.radians(float(cam['rx']));scale=540/math.tan(math.radians(float(cam['vfov'])/2))
def project(pt):
    x,y,z=[p-float(cam[t]) for p,t in zip(pt,'xyz')]
    return 960+scale*x/(math.cos(tilt)*z-math.sin(tilt)*y),540-scale*(math.cos(tilt)*y+math.sin(tilt)*z)/(math.cos(tilt)*z-math.sin(tilt)*y)
def point(m,key):return tuple(float(m[key+d]) for d in 'XYZ')
mo=data('motion.tsv');gr=data('ground.tsv');ct=data('contacts.tsv')
rows=[]
for i,(m,g,s) in enumerate(zip(mo,gr,ct)):
    row=[i]
    for side in 'LR':
        p=point(m,side+'heel');prior=point(mo[max(0,i-1)],side+'heel')
        row.extend([float(g[side+'foot'])*1000,*p,*project(p),math.hypot(p[0]-prior[0],p[2]-prior[2])*1000])
    row.extend([float(g['Lhand'])*1000,*point(s,'leftHand'),*project(point(m,'root'))])
    rows.append([round(z,5) for z in row])
with (u/'feet.tsv').open('x',encoding='utf8',newline='') as f:
    wr=csv.writer(f,delimiter='\t',lineterminator='\n')
    wr.writerow(['U',*[s+suffix for s in 'LR' for suffix in ('sole_min_mm','x','y','z','X_px','Y_px','travel_mm')],'Lhand_min_mm','LW_x','LW_y','LW_z','root_px','root_py']);wr.writerows(rows)
for i in [29,31,38,45,50,51,53,54,55,56,57,58,59,60,61]:
    print(i,'L/R min y',rows[i][1],rows[i][8],'Rxy',rows[i][12:14],'Rtravel',rows[i][14],'root',rows[i][-2:],flush=True)
print('U54-57',math.dist(rows[54][9:12],rows[57][9:12]),math.dist(rows[54][12:14],rows[57][12:14]))
for lay in ('Composite','White'):
    path=b/f'k2006_Wide_{lay}.mp4'
    opts=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-threads','1','-i',str(path),'-filter_threads','1','-vf','trim=start_frame=51:end_frame=63,crop=640:320:800:686,format=rgb24','-threads','1','-f','rawvideo','-']
    allvid=subprocess.check_output(opts,creationflags=subprocess.CREATE_NO_WINDOW)
    assert len(allvid)==12*640*320*3
    montage=Image.new('RGB',(3*480,4*264),(30,37,49))
    for j,i in enumerate(range(51,63)):
        seq=640*320*3
        im=Image.frombytes('RGB',(640,320),allvid[j*seq:(j+1)*seq])
        im=im.resize((480,240),Image.Resampling.LANCZOS)
        x,y=(j%3)*480,(j//3)*264
        montage.paste(im,(x,y))
        draw=ImageDraw.Draw(montage)
        for r,color in [(rows[54],(225,156,67)),(rows[i],(65,220,217))]:
            xx=x+round((r[12]-800)*.75)
            draw.line((xx,y+223,xx,y+239),fill=color,width=2)
        draw.text((x+5,y+242),f"U{i}    soles L {rows[i][1]:.2f} mm    R {rows[i][8]:.2f} mm",fill='white')
    montage.save(u/f'foot_{lay}.jpg',quality=97,subsampling=0)
    print(lay,flush=True)