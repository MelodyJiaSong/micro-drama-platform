from pathlib import Path
import csv,math, json
from PIL import Image,ImageDraw,ImageFont
u=Path(__file__).resolve().parent
rec=json.loads((u/'verified-unity.json').read_text('utf8'))
proof=Path(rec['proof']); view=proof.parents[1]/'scrub/k2006'
def table(p):return list(csv.DictReader(p.read_text('utf8').splitlines(),delimiter='\t'))
limbs=table(proof/'limbs.tsv')
feet=table(u/'双靴和小腿.tsv')
angles=[v for v in feet if v['side']=='R']
frames=[45,51,54,55,56,57]
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
m=Image.new('RGB',(3*480,2*470),(21,30,45));draw=ImageDraw.Draw(m)
for j,i in enumerate(frames):
    limb=limbs[i];foot=angles[i]
    assert int(foot['U'])==i
    x,y=j%3*480,j//3*470
    img=Image.open(view/f'Side_{i}.png').convert('RGB')
    m.paste(img.crop((556,442,1036,692)),(x,y))
    draw.text((x+13,y+257),f"U{i}   小腿与鞋头方向夹角 {float(foot['angle_ankle_knee_vs_shoe_deg']):.2f}°",font=font,fill='#F5F8FE')
    draw.text((x+13,y+282),f"靴面相交点最远前伸 {float(foot['farthestZ_mm']):.2f} 毫米",font=font,fill='#D0DFEF')
    yaw=math.atan2(-2.8,.61)+math.radians(float(foot['yaw_deg']))
    ax,az=(float(limb['RA'+d]) for d in 'xz')
    kx,kz=(float(limb['RK'+d]) for d in 'xz')
    px=(kx-ax)*math.cos(yaw)-(kz-az)*math.sin(yaw)
    pz=(kx-ax)*math.sin(yaw)+(kz-az)*math.cos(yaw)
    center=(x+314,y+357)
    point=lambda u,v:(center[0]-v*520,center[1]+u*520)
    draw.line((center,point(px,pz)),fill='#FEB855',width=6)
    draw.line((center,point(0,.201)),fill='#4AEAD8',width=3)
    for pt,clr in [(point(px,pz),'#FEB855'),(point(0,.201),'#4AEAD8'),(center,'#F9FBFE')]:
        xx,yy=pt;draw.ellipse((xx-4,yy-4,xx+4,yy+4),fill=clr)
    draw.text((x+342,y+321),'以靴为准俯视',font=font,fill='white')
    draw.text((x+342,y+346),'右踝至膝',font=font,fill='#FEB855')
    draw.text((x+342,y+371),'右踝至鞋尖',font=font,fill='#4AEAD8')
m.save(u/'右腿穿插核验.png')
print('ankle chart',flush=True)
for p in [Path(rec['pr'])/'Assets/C1/Workshop.cs']:
    lines=p.read_text('utf8').splitlines()
    for i,l in enumerate(lines):
        if 'Section(' in l and ('public Section(' in l or 'internal Section(' in l):print(lines[i:i+5])
for n in ('LK','RK','RW','LW'):
    print(n,min((float(m[n+'y']),i) for i,m in enumerate(limbs)))
g=table(proof/'ground.tsv')
print({k:min((float(m[k]),i) for i,m in enumerate(g)) for k in g[0] if k!='U'})
print('new0',angles[0]);print('R55',angles[55])
print('cameras',len(table(proof/'cameras.tsv')))
print('angles',rec['autocompare'])
print('old current')
for v in ('support07','support09'):
    rows=table(u.parent/('k2006_'+v)/'feet.tsv')
    print(v,math.dist([float(rows[54]['R'+d]) for d in 'xyz'],[float(rows[57]['R'+d]) for d in 'xyz'])*1000)
print('video')
q=json.loads((u/'playback.json').read_text('utf8'))
for c in [q['ref']]+q['clips']:print(c['file'],c['pid'],c['rc'],c['wall_s'],c['meta'])
print('summary',rec['score'])
