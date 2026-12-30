from make import *
s=(old/'export.py').read_text(encoding='utf8')
s=s[:s.index(' if locate(2)')]+""" from page import page
 html=page()
"""+s[s.index(" (out/'index.html')"):]
s=s.replace('expressions_v14','expressions_v15').replace("used={sha(base)}","used={sha(base(j)) for j in range(21,31)}").replace("shutil.copyfile(base,out/'source.png')","shutil.copyfile(refs/'source.png',out/'source.png')").replace('range(10)','range(21,31)').replace('sha(base)','sha(base(i))').replace('  f=locate(i)','  shutil.copyfile(base(i),out/base(i).name)\n  f=locate(i)').replace("'LY11-20.zip'","'LY21-30.zip'").replace("'-start_number',11","'-start_number',21").replace("'-vf',\"scale=440:660,setsar=1,crop=440:474:0:0","'-vf',\"scale=440:660,setsar=1")
(w/'export.py').write_text(s,encoding='utf8')
s=(old/'test.py').read_text(encoding='utf8').replace('linger10','linger11').replace('j+11','j+21').replace('LY11.png','LY21.png').replace('LY12.png','LY22.png').replace("'source.png'","'LY11.png'").replace('   assert pg.locator(\'#current\').evaluate',"""   assert pg.locator('#white').get_attribute('src')==f'LY{j+11:02}.png'
   assert pg.locator('#current').evaluate""")
(w/'test.py').write_text(s,encoding='utf8')
