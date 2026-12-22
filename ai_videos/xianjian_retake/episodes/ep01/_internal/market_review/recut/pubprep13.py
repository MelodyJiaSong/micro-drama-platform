from pathlib import Path
rd=Path(__file__).resolve().parent
def doc(n):return (rd/(n+'10.py')).read_text('utf8').replace('route10','route13').replace('deliver10','deliver13').replace('ep02_river_cut','ep02_river_mix').replace('ep02_river_market','ep02_market_mix')
def put(n,s):(rd/(n+'13.py')).write_text(s,'utf8')
s=doc('publish').replace('ep02_recut_v3','ep02_river_cut').replace('ep02_market_recut','ep02_river_market').replace('browser10','browser13')
s=s.replace(" title='第 2 集 · 我也会去'"," start=o['split']/24;clock='%02d:%04.1f'%(start//60,start%60)\n title='第 2 集 · 我也会去 · 剪辑预览'").replace(" tag='从买虾到香兰报急。前 2 分 58 秒为动态画面，码头起为有声分镜。'", " tag='从灶间到鱼市为实拍风格动态镜头，'+clock+' 起为码头与报急的有声故事板。'").replace('为实拍风格动态镜头','为动态镜头')
s=s.replace("['02:57.6 逍遥问","[clock+' 逍遥问").replace("井边的人刚说起小虎，他就一路追到了果摊。","小虎刚跟逍遥约好改天掏鸟窝，一旁的摊主就拿他作榜样。").replace('小虎刚跟逍遥约好改天掏鸟窝','小虎刚追问明天能不能掏鸟窝').replace("上一剪保留 S19 的身世往事和 S21 的买刀段落。","对照上一剪可看到这次略去的买果子一段。")
s=s.replace('我也会去 · 重剪','我也会去 · 剪辑预览').replace('灶间到鱼市 · 动态版','灶间到鱼市 · 动态剪辑')
put('publish',s)
put('web',doc('web').replace("'browser'+'10'","'browser'+'13'"))
put('nav',doc('nav').replace("w/'tenth/","w/'mix13/"))

