from pathlib import Path
u=Path(__file__).resolve().parent
exec((u/'复核表面.py').read_text('utf8').split('def ext_measure(')[0])
def deg(x,y):return math.degrees(math.acos(np.clip(unit(x)@unit(y),-1,1)))
d={};rows=[];last=None
for i,(l,m) in enumerate(zip(limbs,motion)):
 aa,hh=arm('R',i)
 sh,el,wr=[xyz('R'+k) for k in 'SEW']
 p,q=hh['palm'][0].mean(axis=0),hh['palm'][-1].mean(axis=0)
 aim=unit(q-p)
 tip=vec(m,'fingertip')
 e=deg(el-sh,wr-el)
 h=deg(wr-el,aim)
 drift=deg(last[0],aim) if last else 0
 d1=1000*np.linalg.norm(tip-last[1]) if last else 0
 d2=1000*np.linalg.norm(el-last[2]) if last else 0
 d3=1000*np.linalg.norm(wr-last[3]) if last else 0
 a=deg(wr-el,tip-wr)
 cross=[]
 for k in ('inner','outer','cuff','fold','bracer','wristBands'):
  for k2,s in hh.items():
   if k2=='wrist':continue
   if bbdist(scale(aa[k]),scale(s))>1e-8:continue
   pts=contacts(aa[k],s)
   if len(pts):cross.append((k,k2,float(((pts-wr)@aim).max()*1000)))
 last=aim,tip,el,wr
 if i>=30 and i<=66 or h>90:print(i,'arm',round(e,1),'wrist',round(h,1),'direction jump',round(drift,1),'tip,elbow,wrist mm',*[round(f,1) for f in [d1,d2,d3]],'tip_angle',round(a,1),'collisions', [(k,k2,round(v,1)) for k,k2,v in cross if v>20])
 rows.append([i,*[round(x,5) for x in [e,h,drift,d1,d2,d3,a]],len(cross),max((v for k,k2,v in cross),default=0)])
with (u/'右腕轨迹.tsv').open('x',encoding='utf8',newline='') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow('U elbow_bend_deg forearm_to_palm_deg palm_step_deg tip_step_mm elbow_step_mm wrist_step_mm forearm_to_tip_deg cuff_surface_hits furthest_palm_axis_mm'.split());w.writerows(rows)
