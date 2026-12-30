"""Survey shots in world coordinates, reproject anchors and export the drawing commands.
No generated plate or actor still is altered. The SVG renderer places optional survey marks as a separate layer.
"""
from timeline import *
from stage import U
from cad_stage import read
import numpy as np,math,cv2,base64,subprocess
from tools.scene_assets import Marker
from collections import defaultdict
aliases=['镇口','路边露草','路边露草','岔口老树','分岔','岔口老树','龙涎草','止血草','门楣','东门柱','外门线','东门柱','东门柱','门前草地','门前草地','门前草地','东门柱','门楣','使者来处','使者来处']
# Positions are support points. +Z to the ribbon on the portrait, to shoulder or sternum otherwise.
# Heading clockwise from north. A voice that has left is distinguished from actors on screen.
LEAD=(.913,-.649,0)
GUEST=(-.721,-3.601,-.1885)
TRAVEL=(-1.198,-3.651,-.19)
FIGURES=[
 [(C1,(60.39,-24.842,.2953),287,1.01)],
 [('小蜂',(50.21,-24.753,1.336),317,0)],
 [(C1,(49.545,-23.835,1.1511),291,1.49)],
 [('近蜂',(46.144,-22.64,2.60),147,0)],
 [(C1,(47.632,-23.138,1.3453),298,1.085)],
 [('蜂巢',(46.582,-24.613,1.3972),0,.118)],
 [(C1,(-2.727,41.766,9.699),53,.65)],
 [(C1,(-24.319,-11.975,9.08),303,.93)],
 [],
 [(C6,LEAD,213,.872)],
 [(C1,GUEST,25,1.20),(C6,(.985,-.74,0),212,.948)],
 [(C6,(1.014,-.61,0),213,.914)],
 [(C6,LEAD,208,1.044),(C1,GUEST,27,1.147)],
 [(C6,(.127,-1.96,-.1796),182,1.574),(C1,(-.154,-7.124,-.3525),11,1.12)],
 [(C1,(-1.04,-3.672,-.19),81,1.49)],
 [(C1,(-1.006,-4.008,-.19),27,1.08),(C6,(.081,-2.125,-.185),209,1.182)],
 [(C6,(.081,-2.125,-.185),209,1.04),(C1,(-1.006,-4.008,-.19),27,1.139)],
 [(C1,TRAVEL,15,1.17),('醉道士画外音',(6.07,1.04,0),86,0)],
 [(C36,(22.159,-.545,-.0861),236,1.329),(C1,(21.184,-1.527,-.089),51,1.298)],
 [(C1,(21.54,-.20,-.0857),123,1.23),(C36,(22.148,-1.462,-.0861),298,1.19)]]
ROUTES={
 0:[(C1,[(58.15,-24.38),(55.23,-23.8)])],3:[('近蜂',[(46.32,-23.38)])],
 4:[(C1,[(47.839,-23.312)])],5:[('蜂巢',[(46.546,-24.665)])],
 7:[(C1,[(-24.566,-12.08)])],
 12:[(C6,[(.663,-1.11),(.35,-1.53),(.127,-1.96)]),(C1,[(-1.29,-5.361),(-.154,-7.124)])],
 13:[(C6,[(.127,-3.70)]),(C1,[(-.154,-7.35)])],
 16:[(C6,[(.62,-2.34),(3.7,-1.26),(6.07,1.04)]),(C1,[(-1.198,-3.651)])], 18:[(C1,[(20.84,-.89),(21.54,-.20)]),(C36,[(22.148,-1.462)])]}
STYLES={
 C1:('#FFB43A','circle','金圆'),C6:('#36BCFC','diamond','蓝菱形'),C36:('#FF6488','triangle','红三角'),
 '醉道士画外音':('#8A98A8','hollow','灰环'), 'set':('#45DAB1','square','绿方'),
 'other':('#FF825A','circle','橘圆')}
def style(n):return STYLES.get(n,STYLES['other'])
DRAFT=get(A/'live.json')['rows']
def survey(i):
 key=KEYS[i];row=DRAFT[key];site=row['instance']
 s=get(Z/f'survey/m11/{site}/measured.json')
 sh=s['shots'][key]
 assert sh['camera']==row['camera']
 l=get(H/f'm11/{site}_layout.json')[site]['anchors']
 if key==HERO:sh=get(Z/'survey/m11/temple/moving/measured.json')['shots'][key]
 c=sh['camera'];eye=np.array(c['eye']);target=np.array(c['target'])
 axis=target-eye;axis=axis/np.linalg.norm(axis)
 right=np.cross(axis,[0,0,1]);right/=np.linalg.norm(right)
 up=np.cross(right,axis)
 def project(p):
  v=np.array(p)-eye;d=np.dot(v,axis)
  mag=c['lensMm']/c['sensorMm']/(d or .0001)
  return [round(x,6) for x in [.5+mag*np.dot(v,right),.5-mag*np.dot(v,up)*16/9,d]]
 name=aliases[i];a=l[name][1:]
 assert np.max(np.abs(np.array(project(a))-np.array(sh['anchors'][name])))<.005,(key,name,project(a),sh['anchors'][name])
 markers=[];picks=[]
 for n,p,face,z in FIGURES[i]+[(name,a,0,0)]:
  tint,shape,title=STYLES['set'] if n==name else style(n)
  pt=np.array(p)+np.array([.204 if i==12 and n==C1 else 0,0,z]);q=project(pt)
  mark=dict(subject=n,color=tint,shape=shape,position=list(p),facing=face)
  Marker.model_validate(mark)
  markers.append(mark)
  picks.append({**mark,'marker':title,'point':pt.tolist(),'uv':q,'d':round(np.linalg.norm(pt-eye),2),
    'visible':bool(0.<q[0]<1 and 0.<q[1]<1 and q[2]>.01 and '画外' not in n)})
 for p in picks:
  if p['subject'] in (C1,C6,C36) and not p['visible']: print('OUT',key,p['subject'],p['uv'])
 return dict(key=key,camera=c,markers=markers,picks=picks,focus=row['focus'],site=site,refs=row['receipt']['refs'],travel=row['camTravel'],
  anchors=name,survey=sh,plate=row['receipt'],path=ROUTES.get(i,[]))
def icon(x,y,k,c,w,stroke='#0C1927',sw=2.9):
 x,y=round(x,2),round(y,2)
 if k=='hollow':return f'<circle cx="{x}" cy="{y}" r="{w}" stroke="{c}" stroke-width="3" fill="none" stroke-dasharray="4 3"/>'
 dims={'circle':f'circle r="{w}"','square':f'rect x="{-w*.86}" y="{-w*.86}" width="{w*1.72}" height="{w*1.72}" rx="3"',
 'triangle':f'polygon points="0,{-1.16*w} {-1.04*w},{.85*w} {1.04*w},{.85*w}"','diamond':f'polygon points="0,{-1.22*w} {-1.1*w},0 0,{1.22*w} {1.1*w},0"'}
 return f'<{dims[k]} transform="translate({x} {y})" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>'
def path(pts):
 return ' '.join([f'{x:.2f},{y:.2f}' for x,y in pts])
def plate_svg(doc):
 f=Path(doc['plate']['path'])
 assert sha(f)==doc['plate']['sha256']
 parts=[];used=[]
 W0,H0=doc['plate']['width'],doc['plate']['height']
 for m in doc['picks']:
  if not m['visible']:continue
  x,y=m['uv'][:2]
  x*=W0;y*=H0
  w=19 if m['shape']!='square' else 15
  if used and min(math.hypot(x-u,y-v)for u,v in used)<51:
   w=42;parts.insert(0,icon(x,y,m['shape'],'none',w,m['color'],7));continue
  used.append((x,y))
  parts.extend([icon(x,y,m['shape'],m['color'],w,'#FFFFFF',7),icon(x,y,m['shape'],m['color'],w)])
 return W0,H0,parts
def mesh(site):
 filepath=U/'Assets/Resources/hill.bytes' if site=='hill' else A/'temple_direct/temple.bytes'
 result=defaultdict(list)
 for name,col,v,t in read(filepath):
  kind=name.split('.')[0]
  if kind not in ['floor','trunk','rootstone','border','wall','prop','ridge','ground','canopy','roots','water']:continue
  if kind=='canopy':t=t[::5]
  if kind=='ground' and '岩壁' in name:kind='rootstone'
  pts=v[t][:,:,[0,2,1]];result[kind].append(pts)
 for k,chunks in result.items():
  tri=np.concatenate(chunks);result[k]=(tri[:,:,:2],tri[:,:,:2].min(1),tri[:,:,:2].max(1),tri[:,:,2].mean(1))
 return result
def top_svg(d,surfaces):
 # Plan north up. Use actual surface contours at 25 cm increments, with the eaves and foliage lifted off.
 c=d['camera'];eye=np.array(c['eye'][:2]);at=np.array(c['target'][:2])
 forward=(at-eye)/np.linalg.norm(at-eye);side=np.array([forward[1],-forward[0]])
 aim=at+.44*forward
 angle=math.atan2(18,c['lensMm'])
 w=np.linalg.norm(aim-eye)*math.tan(angle)
 triangle=[eye,aim+side*w,aim-side*w]
 content=triangle+[m['position'][:2]for m in d['picks']]+[eye+d['travel'][:2]]+[p for n,tr in d['path'] for p in tr]
 hero=d['key']==HERO
 if hero:content+=[(7.39,-4.545),(.127,-6.33),(-1.14,-3.7),(3.798,-6.00)]
 span=np.array(content)
 low,high=span.min(0),span.max(0)
 centre=(low+high)*.5
 factor=min(1280/max(.2,high[0]-low[0]),648/max(.28,high[1]-low[1]),618)
 # Draw vector ground from the measured scene. No scanned scenery is baked into the plan.
 def xy(p):return (np.asarray(p)[...,:2]-centre)*np.array([factor,-factor])+np.array([768,432])
 def point(p):
  return ' '.join(f'{x:.3f}'for x in xy(p))
 dist=np.array([768,432])/factor
 parts=['<rect width="1536" height="864" fill="#12212C"/>']
 def contour(mask,color,stroke,opacity=1,tol=2):
  outlines,tree=cv2.findContours(mask,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
  curves=[]
  for cnt in outlines:
   if cv2.contourArea(cnt)<12:continue
   poly=cv2.approxPolyDP(cnt,tol,True).reshape(-1,2)
   if len(poly)>2:curves.append('M'+'L'.join(str(x)+','+str(y) for x,y in poly)+'Z')
  if curves:parts.append(f'<path d="{"".join(curves)}" fill="{color}" fill-rule="evenodd" stroke="{stroke}" stroke-width="1.45" opacity="{opacity}"/>')
 layers=[('ground','#1F3540','#37505C'),('ridge','#434956','#5A6771'),('rootstone','#3D4C52','#657177'),('border','#354B58','#647782'),('water','#1B5F75','#3E788E'),('roots','#354F51','#4B6A64'),('canopy','#2C514C','#3B6E60'),('trunk','#264746','#81A694'),('floor','#595851','#8E8E7C'),('prop','#524C44','#B7A688'),('wall','#8B7963','#CFB690')]
 for layer,color,stroke in layers:
  if layer not in surfaces:continue
  tri,mins,maxs,h=surfaces[layer]
  visible=((mins<=centre+dist)&(maxs>=centre-dist)).all(axis=1)
  points=xy(tri[visible]).round().astype(np.int32);height=h[visible]
  if not len(points):continue
  mask=np.zeros((864,1536),np.uint8)
  if layer=='canopy':
   use=points.reshape((-1,2));use=use[(use[:,0]>=0)&(use[:,0]<1536)&(use[:,1]>=0)&(use[:,1]<864)]
   if len(use):mask[use[:,1],use[:,0]]=255
   mask=cv2.dilate(mask,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))
   contour(mask,color,stroke,.34,5)
  else:
   for p in points:cv2.fillConvexPoly(mask,p,255)
   contour(mask,color,stroke,.93,2.4)
   if layer=='ground' and height.max()-height.min()>.12:
    step=max(.125,round((height.max()-height.min())*4./18.)/4.)
    for elev in np.arange(math.ceil(height.min()/step)*step,height.max(),step):
     mask.fill(0)
     for p in points[height>=elev]:cv2.fillConvexPoly(mask,p,255)
     mask=cv2.GaussianBlur(mask,(29,29),6)
     contour((mask>128).astype('uint8'),'none','#61767D',.47,4)
 # metre guide dots
 inc=1 if factor<360 else .25
 pitch=inc*factor
 x0,y0=xy([0,0])%pitch
 parts.append(f'<defs><pattern id="grid" x="{x0}" y="{y0}" width="{pitch}" height="{pitch}" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="1.9" fill="#B0D2DA"/></pattern></defs><rect x="-8" y="-8" width="1552" height="880" fill="url(#grid)" opacity=".46"/>')
 parts.append(f'<polygon points="{path(xy(triangle))}" fill="#B6E3FA" fill-opacity=".10" stroke="#D5EDF5" stroke-width="2.25"/>')
 parts.append(f'<path d="M{point(eye)}L{point(aim)}" stroke="#D7EEF6" stroke-width="2.3" stroke-dasharray="9 7"/>')
 if hero:
  # footprint of the landing and a trace of the planned dolly. These are stripped from the model's input.
  p=np.array([(.127,-3.70)])
  x,y=xy(p)[0]
  local=[(-.028,-2.159),(-.274,-2.91),(-.651,-4.38),(-.688,-6.937),(-.51,-6.482),(-.327,-6.15),(.206,-6.124),(.299,-6.32),(.058,-6.638),(-.547,-7.111),(-.845,-7.26),(-.821,-6.909),(-.493,-6.018),(-.772,-6.11),(-1.393,-5.42),(-2.29,-3.671)]
  movement=xy([(.127-b,-3.70+a)for a,b in local])
  d['annotation']=[f'<ellipse cx="{x}" cy="{y}" rx="{1.29*factor}" ry="{2.62*factor}" stroke="#8CB9D9" stroke-width="3" stroke-dasharray="6 5" fill="#4CA6FF" fill-opacity=".135"/>',f'<polyline points="{path(movement)}" stroke="#FFFFFF" stroke-width="4" opacity=".83" fill="none" stroke-dasharray="9 6"/>']
 else:
  travel=d['travel'][:2]
  d['annotation']=[f'<path d="M{point(eye)}L{point(eye+travel)}" stroke="#FFFFFF" stroke-width="4" stroke-dasharray="9 6"/>'] if any(travel)else []
 rot=math.degrees(math.atan2(-forward[1],forward[0]))
 parts.append(f'<g transform="translate({point(eye)}) rotate({rot})" fill="#FFFFFF" stroke="#0A1F30" stroke-width="2.7"><rect x="-32" y="-17" width="38" height="34" rx="5"/><path d="M6 -7 L25 -17 V17 L6 7Z"/></g>')
 used=[]
 for m in d['picks']:
  x,y=xy(m['position'])
  tint=m['color']
  if used and min(math.hypot(x-u,y-v) for u,v in used)<40:
    parts.append(icon(x,y,m['shape'],'none',36,tint,5))
    continue
  if m['subject'] in PACK:
   parts.append(f'<path d="M {-8} -22 L 0 -35 L 8 -22 Z" fill="{tint}" transform="translate({x} {y}) rotate({m["facing"]})"/>')
  parts.append(icon(x,y,m['shape'],tint,17))
  for name,route in d['path']:
   if m['subject']!=name:continue
   v=xy([m['position'][:2],*route])
   d['annotation'].extend([f'<polyline points="{path(v)}" stroke="{tint}" stroke-width="4.3" fill="none" stroke-dasharray="9 7"/>',icon(*v[-1],m['shape'],'none',12,tint,4)])
  used.append((x,y))
 d['plan']={'pixelsPerMetre':factor,'originAtCentre':centre.tolist(),'grid':inc}
 return 1536,864,parts
def svg(w,h,parts):
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'+''.join(parts)+'</svg>'
def note(x,y,s,k=24,color='#E8EEF3',weight=400):
 return f'<text x="{x}" y="{y}" font-family="Microsoft YaHei, SimHei, sans-serif" font-weight="{weight}" font-size="{k}" fill="{color}">{s}</text>'
def render_job(i,surfaces):
 d=survey(i);c=d['camera'];site=d['site'];K=d['key']
 fol=PARTIAL/K;fol.mkdir(exist_ok=True,parents=True)
 plate=plate_svg(d)
 overhead=top_svg(d,surfaces)
 W0,H0,nodes=overhead
 x=d['plan']['pixelsPerMetre'];tick=d['plan']['grid']
 proj=d['survey']['projection'];assert sha(proj['path'])==proj['sha256']
 t=PREV['items'][i]['title']if K!=HERO else '御剑术 · 一镜到底'
 audit=['<rect width="1600" height="900" fill="#101B25"/>',
  note(52,64,f'EP  05     /     S{53+int(K[6])-1}     {K[5:].upper().replace("_","  ·  ")}',23,'#78C9BD',700),
  note(52,130,t+'    /    '+d['focus'],40,'#F8F5EB',700),
  note(1120,70,'十里坡' if site=='hill' else '山神庙',29,'#DFE8EA',600),
  note(1120,112,f'm11      {c["lensMm"]} mm      网格 {tick:g} m',23,'#AAC0CE'),
  '<g transform="translate(52 178) scale(.522)">',*nodes,*d.pop('annotation'),'</g>',
  '<rect x="884" y="178" width="660" height="371.25" fill="#132632"/>',
  note(884,593,'同机位投影    /    Blender',23,'#AAC0CE'),
  note(52,671,'↑  北        白色扇面为初始视野，虚线标记视轴与移动方向',22,'#AAC0CE'),
  '<path d="M52 705H1544" stroke="#3C525D" stroke-width="2"/>']
 for j,m in enumerate(d['picks']):
  x=80+491*j
  q=m['uv']
  note1='画外发声' if '画外'in m['subject']else (f'画左起 {q[0]*100:.0f}%   ·   距机位 {m["d"]:.2f} m'if m['visible']else '画外   ·   见俯视位置')
  audit += [icon(x,773,m['shape'],m['color'],16),note(x+36,781,m['subject'],29,m['color'],600),note(x+36,832,note1,23,'#D2E1E7')]
 put(fol/'survey.json',d)
 return [dict(out=(fol/'overhead.png').as_posix(),svg=svg(*overhead)),dict(out=(fol/'blocking.jpg').as_posix(),under=d['plate']['path'],svg=svg(*plate)),dict(out=(fol/'audit.png').as_posix(),insert=proj['path'],svg=svg(1600,900,audit))]
if __name__=='__main__':
 for n,i in enumerate(KEYS):survey(n)
 if '--test' in sys.argv:sys.exit()
 folder=A/'diagrams';folder.mkdir(exist_ok=True,parents=True)
 for site in ['hill','temple']:
  if '--rev' in sys.argv and site=='hill':continue
  surfaces=mesh(site)
  jobs=[]
  for i,k in enumerate(KEYS):
   if site!=DRAFT[k]['instance']or ('--rev' in sys.argv and i not in (13,15,16,18)):continue
   print(k,flush=True);jobs.extend(render_job(i,surfaces))
  work=folder/f'{site}.json';put(work,jobs)
  del surfaces
  subprocess.run(['node',str(Z/'survey_cards.mjs'),str(work)],check=True)
