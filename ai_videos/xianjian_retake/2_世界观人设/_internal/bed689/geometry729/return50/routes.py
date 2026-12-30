"""m50 两条新路的人体、机身和剖面实测。另用反向、密集联络点及偏航角抽查。"""
data={'lines':{},'turns':{},'sections':{},'counter':{},'thresholds':{}}
paths={
 'westKitchen':[(-5.12,-8.55),(-7.684,-8.55),(-10.501,-8.55),(-13.534,-8.55),(-13.534,-5.311),(-13.534,-4.25),(-13.534,-2.02),(-13.239,-1.624),(-13.239,-1.0),(-13.239,.18)],
 'cook':[(-10.501,-8.55),(-10.501,-7.6),(-10.501,-6.53),(-10.501,-3.09),(-10.42,-2.719),(-8.03,-2.719)],
 'south':[(3.4,-13.65),(3.79,-18.01),(7.03,-18.601),(9.51,-18.679),(9.978,-18.668),(9.95,-20.16),(9.934,-23.47),(10.95,-24.421),(10.95,-26.58),(10.95,-29.852),(10.95,-34.531),(10.95,-37.716),(10.95,-39.471),(6.41,-39.471)],
 'east':[(3.4,-13.65),(5.421,-15.49),(9.22,-15.76),(11.22,-16.03),(13.69,-16.03),(16.09,-16.03),(18.348,-16.03)]}
for route,pts in paths.items():
 seq=[];tests=[];walls=[]
 for j,(p,t) in enumerate(zip(pts,pts[1:])):
  a=atan2(t[1]-p[1],t[0]-p[0]);dist=math.dist(p,t);n=math.ceil(dist/.072)
  for i in range(n+1):
   x,y=[a0+(a1-a0)*i/n for a0,a1 in zip(p,t)]
   floor=support((x,y,0),.14,.23);z=floor[0]if floor[0]is not None else 0
   ceiling=ray((x,y,z+.34),(0,0,1),8)
   lateral=V((-sin(a),cos(a),0))
   width=[]
   for h in (.114,.318,.572,.794,1.012,1.151,1.305,1.444,1.58,1.682,1.771,1.889):
    lr=[ray((x,y,z+h),lateral*sign,4)[:2]for sign in (-1,1)]
    width.append([rr(lr[0][0]+lr[1][0]),h,*lr])
   poses=[place(x,y,z,a+u) for u in (0,pi)]
   cam=[[h,*near((x,y,z+h),1)]for h in (1.24,1.56,1.78)]
   seq.append(dict(segment=j,point=v3((x,y,z)),heading=rr(a),ground=floor,ceiling=[rr(.34+ceiling[0]),ceiling[1]],narrow=min(width),left=min(width,key=lambda l:l[2][0]),right=min(width,key=lambda l:l[3][0]),poses=poses,cam=cam))
  for r in range(36):
   tests.append(place(*t,0,a+(r+.27)*pi/18))
  if j>=8 and route=='south' or j>=2 and route=='east':
   walls.append([list(t),section(*t,0,'Y' if route=='south'and j<12 else 'X',.28)])
 data['lines'][route]=seq;data['turns'][route]=tests;data['sections'][route]=walls
 print('LINES',route,len(seq),len(tests),sum(bool(p['contact'])for t in seq for p in t['poses']),sum(bool(p['contact'])for p in tests),flush=True)
for lab,xy in [('counterOld',(-2.88,-10.612)),('counterSide',(-3.599,-10.66)),('ledge',(-5.091,-9.651)),('clearA',(-10.501,-8.55)),('clearB',(3.4,-8.531))]:
 data['counter'][lab]=[place(*xy,0,i*pi/18,None if lab.startswith('counter')else 'carry')for i in range(36)]
for label,x,y,z,h in [('wellA',7.93,-19.52,0,-1.8),('wellB',9.978,-18.668,0,-1.49),('door',3.4,-12.5,0,pi/2),('bedDoor',7.75,-.5,3.6,pi/2)]:
 data['thresholds'][label]=[place(x,y,z,h+i*pi)for i in [0,1]]

