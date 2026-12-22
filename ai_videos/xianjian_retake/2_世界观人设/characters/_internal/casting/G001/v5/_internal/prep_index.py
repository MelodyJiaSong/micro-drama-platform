from casting import *
notes={
'X38':['剑眉侠气','眉峰分明，目光很定，嘴角几乎没动。肩背挺拔，像个已经练过几年剑的少年侠客。'],
'X39':['窗边浅笑','眼睛圆而亮，脸型较柔和，微微一笑，显得亲近。'],
'X40':['渡口痞笑','晒过太阳的小麦肤色，眉眼微眯，嘴角只挑起一边。身板结实，站姿松弛。'],
'X41':['清峻有锋','长眉压着眼睛，鼻梁挺直，正脸显得冷峻。平肩、窄腰的轮廓最突出。'],
'X42':['笑里藏招','脸颊有浅浅的笑窝，眼尾带笑，肩膀舒展开。像刚想出一条躲过婶婶的妙计。'],
'X43':['庭中少年','暖肤色，眉眼细长，嘴角轻轻上扬。侧收的腰封显得身形修长。'],
'X44':['眉目清朗','额头开阔，眼神温和，微微偏着头。肩头厚实，腰线清楚。'],
'X45':['恣意飞扬','眉锋斜挑，俊朗的轮廓配上露齿的笑。宽肩窄腰，像个快憋不住得意劲的少年。']}
save(base/'text_first.json',notes)
f=base/'web.py'
src=f.read_text(encoding='utf8').replace('device_scale_factor=1','device_scale_factor=2').replace('page.locator(\'.pc-head a\').get_by_text(label,exact=True) if False else ','')
src=src.replace("  page.screenshot(path=str(base/'gallery.jpg'),type='jpeg',quality=93)","""  page.screenshot(path=str(base/'gallery.jpg'),type='jpeg',quality=88,scale='css')
  page.locator('.cast-grid').screenshot(path=str(dest/'X36-X45.jpg'),type='jpeg',quality=96,animations='disabled')""")
f.write_text(src,encoding='utf8',newline='\n')

