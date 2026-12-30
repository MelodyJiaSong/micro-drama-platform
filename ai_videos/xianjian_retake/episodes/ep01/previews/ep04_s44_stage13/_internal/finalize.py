from pathlib import Path
z=Path(__file__).resolve().parent;prev=z.parents[1]/'ep04_s44_color12/_internal'
for file in ['register.py','publish.py','pack.py']:
 s=(prev/file).read_text('utf-8-sig').replace("person{n}","stage{n}").replace('color12','stage13').replace('彩色站位 12','带景走位与表情 13')
 s=s.replace('几何人物图 · 同色对应，服色以角色参考为准','带景走位图 · 同色人物、物件位置与遮挡').replace('绿门在下方','下方绿色门形代表入口').replace('只限定画内人物的大小、遮挡、朝向与裁切。','为同机位带景走位图，只取人物落位、比例、朝向、景别和前后遮挡，棕环、金六边形、红方标定位柱、炉、供案，不得画入成片。').replace('不画图示、色块、几何人或摄影机。','不画图示、色块、几何人或摄影机。表情板只参考指定神态，勿分屏、复制人物或轮播表情。')
 if file=='pack.py':
  s=s[:s.index(" for r in g['inputs'][1:]:")]+""" faces={
  '李逍遥':('xiaoyao',['惊觉','恳求','紧张'],{1:0,3:2,7:1,8:2}),
  '赵灵儿':('linger',['惊讶','急切维护','柔声求情'],{1:0,3:1,5:2,8:1}),
  '姥姥':('laolao',['喝止','担忧','警惕审视'],{1:2,2:0,4:2,6:1,8:2})}
 for r in g['inputs'][1:]:
  who=r['role'].split(' · ')[0]
  if r['kind']=='audio':
   tag=add(Path(r['path']),r['role'],None,'audio')
   prefix+=tag+' 只取'+who+'的声线，忽略样句。'
   continue
  stem,emotions,choices=faces[who];pick=choices[n]
  source=z/'cast/linger_views.png' if who=='赵灵儿' else Path(r['path'])
  tag=add(source,who+' · 全身三视图','identity')
  em=add(z/'cast'/(stem+'_faces.png'),who+' · 左中右依次为'+'、'.join(emotions),'identity')
  prefix+=tag+' 锁定'+who+'的面容、发型、服色和真人头身比例，'+em+' 是同一人的表情参考，取'+'左中右'[pick]+'图的'+emotions[pick]+'。'
 assert len([r for r in refs if r['kind']=='image'])<=9
"""+s[s.index(" p=folder/'prompt.txt'"):]
 if file=='register.py':
  s=s.replace("t=p.with_suffix", """for name in ['linger_views','linger_faces','xiaoyao_faces','laolao_faces']:
 h=hashlib.sha256((z/'cast'/(name+'.png')).read_bytes()).hexdigest()
 assert h not in data['review']
 uses=data['allowed'].setdefault(h,[])
 if 'identity' not in uses:uses.append('identity')
t=p.with_suffix""")
 (z/file).write_text(s,'utf8')
