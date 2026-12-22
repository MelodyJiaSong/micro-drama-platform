from pathlib import Path
here=Path(__file__).resolve().parent
prior=here.parent/'expressions_v6'
def get(n):return (prior/n).read_text(encoding='utf8')
def put(n,s):(here/n).write_text(s,encoding='utf8')
a=get('publish.py').replace('/arc_v4_cast/linger2','/arc_v4_cast/linger3').replace('range(21,31)','range(31,41)').replace('(title,_,_)','(title,*_)')
put('publish.py',a)
a=get('gallery.html').replace('ZL21 — ZL30','ZL31 — ZL40').replace('十组新面孔','灵儿的十场小戏').replace('赵灵儿 · 灵儿的十场小戏','赵灵儿 · 十场小戏').replace('静听时看眉眼，侧转时看下颌。选两款，并排看她笑起来和藏不住心事的样子。','一瓣酸橘，一片竹叶，一只小鹿。点开任意一张，看她接下来的三个表情。').replace('i+21','i+31').replace('21+i','31+i').replace('i>=21&&i<=30','i>=31&&i<=40').replace('i-21','i-31').replace("'静听','开怀笑','识破玩笑','侧转抬眸'","'初见','可爱','机灵','回眸与欢笑'").replace('静听、开怀笑、识破玩笑、侧转抬眸','初见、可爱、机灵、回眸与欢笑').replace('四格为同一款造型的表演设想，尚未替换正式定妆。','本轮是十种选角设想，原定妆保留。').replace('四十格总览 ↗','四十格总览 ↗').replace('仙剑奇侠传　／　仙灵岛','仙剑奇侠传　／　选角手记').replace('<aside><a class="box" href="lineup.jpg"', '<aside><a class="box" href="faces.jpg" target="_blank">十张正脸 ↗</a><a class="box" href="lineup.jpg"')
a=a.replace('</style>',""" .desc{line-height:1.6;margin-top:4px;letter-spacing:.02em} .frame img{transition:opacity .1s} .frame:hover img{opacity:.96}header h1{font-weight:600} @media(max-width:700px){header small{letter-spacing:.09em}header p{font-size:13px}header aside a.box{padding:6px;font-size:12px}figcaption b{letter-spacing:0}figcaption em{font-size:12px}.desc{font-size:12px}figcaption button{font-size:11px;padding:3px 4px} .bar button{font-size:12px;padding:6px 7px} #modes{flex-wrap:wrap} } </style>""")
put('gallery.html',a)
a=get('browser.py').replace('8779/linger2','8779/linger3').replace("assert 'ZL22'","assert 'ZL32'").replace('pair=22,29','pair=32,39').replace('.desc{float:right;margin-top:-26px}', '.desc{font-size:14px;color:#334d4d}').replace(' pg.close()\n pg=b.new_page()\n pg.goto(url+',""" pg.locator('#modes button').first.evaluate("b=>b.click()")
 pg.locator('main').screenshot(path=str(pub/'faces.jpg'),quality=97)
 pg.close()
 pg=b.new_page()
 pg.goto(url+""").replace('assert not errs,errs[:3]',"""assert not errs,errs[:3]
for name in ['faces.jpg','lineup.jpg']:
 assert (pub/name).stat().st_size>90000
 assert hashlib.sha256(requests.get(url+name,timeout=12).content).hexdigest()==sha(pub/name)""")
put('browser.py',a)
a=get('savepick.py').replace('赵灵儿表情对照第二轮','赵灵儿表情对照第三轮').replace("'lineup.jpg','linger.zip'","'lineup.jpg','faces.jpg','linger.zip'")
put('savepick.py',a)

