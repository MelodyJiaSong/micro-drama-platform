from pathlib import Path
here=Path(__file__).resolve().parent
prior=here.parent/'expressions_v5'
def get(name):return (prior/name).read_text(encoding='utf8')
def put(name,txt):(here/name).write_text(txt,encoding='utf8')
a=get('publish.py').replace('/arc_v4_cast/linger\'','/arc_v4_cast/linger2\'').replace('range(11,21)','range(21,31)').replace('(title,_)','(title,_,_)').replace("shutil.copyfile(original,pub/'smile.png')","").replace("shutil.copyfile(c/'_internal/recast_ZL10/expressions/ZL10_0.png',pub/'original.png')","").replace(" (pub/'index.html').write_text", " html=html.replace('DESCRIPTIONS',json.dumps([x[1]for x in options],ensure_ascii=False))\n (pub/'index.html').write_text")
put('publish.py',a)
a=get('gallery.html').replace('十组试镜','十组新面孔').replace('仙剑奇侠传　／　仙灵岛','仙剑奇侠传　／　仙灵岛　　ZL21 — ZL30').replace('先看静下来时的美，再看笑起来的可爱，最后看她识破玩笑时的机灵。','静听时看眉眼，侧转时看下颌。选两款，并排看她笑起来和藏不住心事的样子。').replace('<button id="previous">原版 ZL10</button>','<a class="box" href="lineup.jpg" target="_blank">四十格总览 ↗</a>').replace('i+11','i+21').replace('11+i','21+i').replace("$('#previous').onclick=()=>pop([-1,-2]);",'').replace("'想到办法'","'侧转抬眸'").replace('想到办法','侧转抬眸').replace('titles=NAMES','titles=NAMES,desc=DESCRIPTIONS').replace("a.querySelector('a').onclick", """const label=document.createElement('div');label.className='desc';label.textContent=desc[i];a.append(label);a.querySelector('a').onclick""")
a=a.replace('</style>',""".desc{font-size:13px;color:#607570;letter-spacing:.08em;padding-top:1px}#wall{row-gap:18px}header small{letter-spacing:.17em}body{background:#f6f5ef}.bar{background:#f6f5effa}.frame img{object-fit:cover}body.four .frame img{object-fit:contain}
</style>""")
a=a.replace('mode(0);selection();',"""const param=new URLSearchParams(location.search);mode(Math.max(0,Math.min(4,Number(param.get('view'))||0)));
const pair=(param.get('pair')||'').split(',').map(Number).filter(i=>Number.isInteger(i)&&i>=21&&i<=30);
if(pair.length===2&&pair[0]!==pair[1]){pair.forEach(i=>picked.add(i-21));pop([...picked])}selection();""")
put('gallery.html',a)
a=get('browser.py').replace('8779/linger/','8779/linger2/').replace("assert 'ZL12'","assert 'ZL22'").replace("  pg.locator('#previous').click()\n  pg.evaluate(\"()=>Promise.all([...document.querySelectorAll('#stage img')].map(i=>i.decode()))\")\n  pg.locator('#close').click()\n",'')
a=a.replace(' b.close()',""" pg=b.new_page(viewport=dict(width=1640,height=1160),device_scale_factor=1.6)
 pg.goto(url,wait_until='load')
 pg.locator('#modes button').nth(4).click()
 pg.evaluate("()=>Promise.all([...document.images].map(i=>i.decode()))")
 pg.add_style_tag(content='header aside,.bar,footer,figcaption button{display:none} .four #wall{grid-template-columns:repeat(5,1fr);margin-top:18px}main{padding:0 2% 24px}h1{font-size:32px}header{padding-top:20px;padding-bottom:12px} .desc{float:right;margin-top:-26px}header p{display:none}')
 pg.locator('main').screenshot(path=str(pub/'lineup.jpg'),quality=96)
 pg.close()
 pg=b.new_page()
 pg.goto(url+'?pair=22,29')
 assert pg.locator('dialog[open] #stage img').count()==2
 pg.close()
 b.close()""")
put('browser.py',a)
a=get('savepick.py').replace("赵灵儿表情对照","赵灵儿表情对照第二轮").replace("'original.png','smile.png'","'lineup.jpg'")
put('savepick.py',a)

