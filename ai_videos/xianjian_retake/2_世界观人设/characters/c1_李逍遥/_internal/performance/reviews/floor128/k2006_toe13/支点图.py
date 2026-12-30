from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,math,csv,subprocess
u=Path(__file__).resolve().parent
S=json.loads((u/'verified-unity.json').read_text('utf8'));pf=Path(S['proof']);view=pf.parents[1]/'scrub/k2006'
b=next((u.parents[4]/'actions').glob('k2006_*'))/'Unity/toe13'
assert len(list(view.glob('*.png')))==96
for n,frames in enumerate([[38,40,41,42],[43,45,46,47],[48,49,50,51],[52,53,54,55],[56,57,58,59],[60,61,62,63]],1):
 m=Image.new('RGB',(4*390,len(frames)*325),(17,28,39))
 for j,idx in enumerate(frames):
    for i,angle in enumerate(['Contact','Side','Hand','ThreeQuarter']):
        p=view/(angle+'_'+str(idx)+'.png'); im=Image.open(p).convert('RGB')
        box=(195,34,1115,716) if angle=='Contact' else (345,180,1060,710) if angle=='Side' else (125,10,1155,715) if angle=='Hand' else (292,155,1112,715)
        sub=im.crop(box);sub.thumbnail((390,300));m.paste(sub,(i*390,j*325+5))
        ImageDraw.Draw(m).text((i*390+4,j*325+300),f'{angle}  U{idx}',fill='white')
 m.save(u/f'scrub{n}.jpg',quality=96,subsampling=0)
def data(n):return list(csv.DictReader(n.read_text('utf8').splitlines(),delimiter='\t'))
cam=data(pf/'cameras.tsv')[0]
tilt=math.radians(float(cam['rx']));scale=540/math.tan(math.radians(float(cam['vfov'])/2))
def project(pt):
    x,y,z=[p-float(cam[t]) for p,t in zip(pt,'xyz')]
    return 960+scale*x/(math.cos(tilt)*z-math.sin(tilt)*y),540-scale*(math.cos(tilt)*y+math.sin(tilt)*z)/(math.cos(tilt)*z-math.sin(tilt)*y)
def point(m,key):return tuple(float(m[key+d]) for d in 'xyz')
limbs=data(pf/'limbs.tsv');right=[row for row in data(u/'双靴和小腿.tsv') if row['side']=='R']
old=[row for row in data(u.parent/'k2006_toe12/双靴和小腿.tsv') if row['side']=='R']
toe=[tuple(float(r['toe'+c+'_mm'])*.001 for c in 'XYZ') for r in right]
print('toe world',toe[45],project(toe[45]),toe[57],project(toe[57]),'early drift',math.dist(toe[37],toe[38]),flush=True)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
for lay in ('Composite','White'):
    path=b/f'k2006_Wide_{lay}.mp4'
    opts=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-threads','1','-i',str(path),'-filter_threads','1','-vf','trim=start_frame=51:end_frame=63,crop=640:320:800:686,format=rgb24','-threads','1','-f','rawvideo','-']
    allvid=subprocess.check_output(opts,creationflags=subprocess.CREATE_NO_WINDOW)
    assert len(allvid)==12*640*320*3
    montage=Image.new('RGB',(3*480,4*272),(30,37,49))
    for j,i in enumerate(range(51,63)):
        seq=640*320*3
        im=Image.frombytes('RGB',(640,320),allvid[j*seq:(j+1)*seq])
        im=im.resize((480,240),Image.Resampling.LANCZOS)
        x,y=(j%3)*480,(j//3)*272
        montage.paste(im,(x,y))
        draw=ImageDraw.Draw(montage)
        for r,color in [(toe[45],(225,156,67)),(toe[i],(65,220,217))]:
            xx=x+round((project(r)[0]-800)*.75)
            draw.line((xx,y+219,xx,y+239),fill=color,width=2)
        draw.text((x+5,y+243),f"U{i}    右靴最低点  {float(right[i]['sole_mm']):.2f} mm    右膝高  {float(right[i]['kneeHeight_mm']):.1f} mm",font=font,fill='white')
    montage.save(u/f'foot_{lay}.jpg',quality=97,subsampling=0)
frames=[42,45,51,54,55,56,57,58]
m=Image.new('RGB',(4*390,2*370),(21,30,45));draw=ImageDraw.Draw(m)
for j,i in enumerate(frames):
    x,y=j%4*390,j//4*370
    img=Image.open(view/f'Side_{i}.png').convert('RGB')
    m.paste(img.crop((570,413,960,673)),(x,y))
    draw.text((x+8,y+265),f"U{i}   小腿与鞋头方向夹角 {float(right[i]['angle_ankle_knee_vs_shoe_deg']):.2f}°",font=font,fill='#F5F8FE')
    draw.text((x+8,y+293),f"本帧右膝移动 {float(right[i]['kneeDelta_mm']):.2f} mm",font=font,fill='#4AEAD8')
    draw.text((x+8,y+320),f"toe12 右膝移动 {float(old[i]['kneeDelta_mm']):.2f} mm",font=font,fill='#FEB855')
m.save(u/'右膝与靴尖.png')
print('images',flush=True)
print('transitions',len(data(pf/'transition.tsv')))
print('all ground minima', {key:min((float(x[key]),int(x['U'])) for x in data(pf/'ground.tsv')) for key in data(pf/'ground.tsv')[0] if key!='U'})
print('R45–57',min((float(r['angle_ankle_knee_vs_shoe_deg']),r['U']) for r in right[45:58]))
print('folders',pf,view,flush=True)
