from pathlib import Path
import json, shutil
w=Path(__file__).resolve().parent;v=w/'r2';v.mkdir(exist_ok=True)
a=w.parents[1]/'input_completion'
rows=json.loads((w/'design.json').read_bytes())['ep03_s8']
for r in rows[:2]:r['props']=['仙灵洞天']
(v/'design.json').write_text(json.dumps(dict(ep03_s8=rows),ensure_ascii=False),'utf8')
s=(a/'layout.py').read_text('utf-8-sig').replace("  r['posts']=", """  if r['props']:
   p=box('迎向李逍遥的刻石',(-.94,.27,.835),(.64,.28,1.67),col)
   p.rotation_euler[2]=-.73
   def face(u,z):return screen(-1.034+u*.745,.166-u*.667,z)
   r['tablet']=[face(-.32,1.62),face(.32,1.62),face(.32,0),face(-.32,0)]
   r['letters']=[face(0,z) for z in (1.47,1.29,1.11,.93)]
  r['posts']=""")
(v/'layout.py').write_text(s,'utf8')
s=(a/'frame_v3.js').read_text('utf-8-sig').splitlines()
for j,line in enumerate(s):
 if line.startswith(' r.props.forEach'):
  s[j]=(""" if(r.tablet){const x=X(-.94),y=Y(.27);shape([[x-23,y-5],[x-10,y-18],[x+23,y+6],[x+10,y+19]],'#72796e');shape([[x-23,y-5],[x+10,y+19],[x+8,y+23],[x-26,y]],'#a03829');text('刻石 · 朱面朝来人',x+38,y+10,18,'#8d301e')}""" if 'Y(-1.1)' in line else """ if(r.tablet){const [a,b,d,e]=r.tablet;shape([a,b,d,e],'#68756be8','#cbd6bd',3);shape([a,[a[0]+46,a[1]-6],[b[0]+40,b[1]-6],b],'#a2b292');shape([b,[b[0]+40,b[1]-6],[d[0]+40,d[1]-20],d],'#404d44');r.letters.forEach(([x,y],i)=>text('仙灵洞天'[i],x,y+(b[0]-a[0])*.1,(b[0]-a[0])*.29,'#ff9c79','center'))}""")
(v/'frame.js').write_text('\n'.join(s),'utf8')
s=(w/'refs.py').read_text('utf-8-sig').replace("rows=read(w/","w=w/'r2'\nrows=read(w/").replace("a/'frame_v3.js'","w/'frame.js'")
(w/'refs2.py').write_text(s,'utf8')

