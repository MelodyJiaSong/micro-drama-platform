from pathlib import Path
here=Path(__file__).resolve().parent
prior=here.parent/'expressions_v7'
def get(n):return (prior/n).read_text(encoding='utf8')
def put(n,s):(here/n).write_text(s,encoding='utf8')
a=get('publish.py').replace('/arc_v4_cast/linger3','/arc_v4_cast/linger4').replace('range(31,41)','range(41,51)').replace(" pub.mkdir(exist_ok=True,parents=True)",""" pub.mkdir(exist_ok=True,parents=True)
 for k,f in originals.items():shutil.copyfile(f,pub/f'base{k}.png')
 shutil.copyfile(costume,pub/'costume.png')""")
put('publish.py',a)
a=get('gallery.html').replace('ZL31 — ZL40','ZL41 — ZL50').replace('十场小戏','蓝白定妆').replace('一瓣酸橘，一片竹叶，一只小鹿。点开任意一张，看她接下来的三个表情。','ZL41–45 源自桃花笺，ZL46–50 源自雪中梅。同一场戏，两种神韵。').replace('i+31','i+41').replace('31+i','41+i').replace('i>=31&&i<=40','i>=41&&i<=50').replace('i-31','i-41').replace("'初见','可爱','机灵','回眸与欢笑'","'正脸','可爱','机灵','半身'").replace('初见、可爱、机灵、回眸与欢笑','正脸、可爱、机灵、半身').replace('label.textContent=desc[i]','label.textContent="ZL"+desc[i]').replace('<div id="wall"></div>',"""<nav id="scenes"><span>同场对照</span><a class="src" href="base37.png" target="_blank">原图 ZL37 ↗</a><a href="base39.png" target="_blank">原图 ZL39 ↗</a><a href="costume.png" target="_blank">戏服 ↗</a></nav><div id="wall"></div>""")
a=a.replace('</style>',"""#scenes{padding:0 0 19px}#scenes span{color:#845e3a;margin-right:8px;font-size:14px;letter-spacing:.09em}#scenes button{font-size:14px;padding:5px 11px;border-radius:15px;background:#e7eeef;border-color:transparent}#scenes button:hover{background:#cae1e9}#scenes a{color:#466473;font-size:13px}#scenes a.src{margin-left:auto}button[aria-pressed=true],.primary{background:#224777;border-color:#224777}.desc{color:#486793}.bar{margin-bottom:1px}#stage a{text-decoration:none}#stage a:hover{text-decoration:underline}dialog nav b{font-size:15px} @media(max-width:1050px){#scenes a.src{margin-left:0}#scenes button{font-size:12px;padding:5px 8px}#scenes span{display:none}#wall{grid-template-columns:repeat(2,minmax(0,1fr))}body:not(.four) article:nth-child(-n+5){order:calc(var(--i)*2)}body:not(.four) article:nth-child(n+6){order:calc((var(--i) - 5)*2 + 1)}}@media(max-width:700px){#scenes{gap:6px}#scenes a{font-size:12px;padding:1px 6px}#stage.pair img{max-height:32vh}dialog nav b{font-size:13px}dialog button{padding:4px 8px}} </style>""")
a=a.replace("a.append(label);","a.style.setProperty('--i',i);a.append(label);").replace("$('#back').hidden=$('#next').hidden=indices.length>1;focus=indices[0];","""focus=indices[0]; const linked=indices.length===2&&Math.abs(indices[0]-indices[1])===5;
 $('#back').hidden=$('#next').hidden=indices.length>1&&!linked;
 $('#back').textContent=linked?'上一场':'上一款';$('#next').textContent=linked?'下一场':'下一款';stage.dataset.linked=linked?'1':'0';""")
a=a.replace("$('#back').onclick=()=>pop([(focus+9)%10]);$('#next').onclick=()=>pop([(focus+1)%10]);","""function jump(step){if(stage.dataset.linked==='1'){let k=(focus+step+5)%5;pop([k,k+5])}else pop([(focus+step+10)%10])}
$('#back').onclick=()=>jump(-1);$('#next').onclick=()=>jump(1);
desc.slice(0,5).forEach((d,i)=>{let b=document.createElement('button');b.textContent=d.split(' · ')[1];b.onclick=()=>pop([i,i+5]);$('#scenes').insertBefore(b,$('#scenes a.src'))});""")
put('gallery.html',a)
a=get('browser.py').replace('8779/linger3','8779/linger4').replace("assert 'ZL32'","assert 'ZL42'").replace('pair=32,39','pair=41,46').replace('.bar,footer,figcaption button','.bar,footer,#scenes,figcaption button')
a=a.replace("  pg.locator('#clear').click()", """  pg.locator('#clear').click()
  pg.locator('#scenes button').first.click()
  for i in range(5):
   pg.evaluate("()=>Promise.all([...document.querySelectorAll('#stage img')].map(i=>i.decode()))")
   assert pg.locator('#stage img').nth(0).get_attribute('src')==f'ZL{41+i}.png'
   assert pg.locator('#stage img').nth(1).get_attribute('src')==f'ZL{46+i}.png'
   assert pg.locator('dialog').evaluate("(d)=>d.scrollWidth<=d.clientWidth+2")
   if i==0:pg.screenshot(path=str(work/f'twins{wid}.jpg'))
   pg.locator('#next').click()
  pg.locator('#close').click()""")
a=a.replace("for name in ['faces.jpg','lineup.jpg']:","for name in ['faces.jpg','lineup.jpg','base37.png','base39.png','costume.png']:")
put('browser.py',a)
a=get('savepick.py').replace('赵灵儿表情对照第三轮','赵灵儿表情对照第四轮').replace("'faces.jpg','linger.zip'","'faces.jpg','base37.png','base39.png','costume.png','linger.zip'")
put('savepick.py',a)

