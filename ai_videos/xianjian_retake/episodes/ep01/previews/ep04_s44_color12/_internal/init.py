from pathlib import Path
z=Path(__file__).resolve().parent
old=z.parents[1]/'ep04_s44_real11/_internal'
s=(old/'diagrams.py').read_text('utf-8-sig')
s=s[:s.index('def overhead')]+(z/'over.py').read_text('utf-8-sig')+s[s.index('def figures'):]
s=s.replace('colors=[97,165,42]',"colors=['#1462c7','#d95a09','#8436ac']").replace("'L',(1920,1080),255","'RGB',(1920,1080),'white'").replace('fill=245',"fill='white'").replace("cfg=emit(n,i)","cfg=tomllib.loads((e/f'scenes/s44/shots/st{n}/planning/overhead.toml').read_text('utf8'))")
(z/'diagrams.py').write_text(s,'utf8')
for f in ['pack.py','publish.py']:
 s=(old/f).read_text('utf-8-sig').replace('real11','color12').replace('拟用输入 11','彩色站位 12')
 s=s.replace('黑色机位朝向灰色视野，人物尖端指向面朝方向。','浅蓝扇区为机位视野，黑尖角为人物朝向。绿门在下方，棕色双环为柱，金色六边形为铜炉，砖红长条为供案。').replace('中灰为李逍遥，浅灰为灵儿，深灰为姥姥。','两图同色对应，俯视图中蓝圆为李逍遥，橙色菱形为赵灵儿，紫方块为姥姥。人物色码仅用于识别，服色以角色参考为准，不渲染图例和文字。').replace('空圈是姥姥的起点','紫色空框是姥姥的起点，虚线为走位').replace('机位俯视图 · 站位、朝向与视野','机位俯视图 · 蓝圆李逍遥、橙菱形赵灵儿、紫方块姥姥').replace('几何人物图 · 画面构图与视线','几何人物图 · 同色对应，服色以角色参考为准')
 (z/f).write_text(s,'utf8')
