from base import *
new=read(w/'revised.json')
new['s21']=read(w/'design.json')['s21']
next(r for r in new['s21'] if r['id']=='st3')['props']=['长身佩刀']
save(w/'revised.json',new)
src=(w/'only439.py').read_text('utf-8-sig').replace("k!='s439'","k!='s21'")
(w/'knife.py').write_text(src,'utf8')
