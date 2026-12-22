from finals6 import *
from submit6 import begin
from tools import shot_pack
assert not(w7/'ready.json').exists()
if not(w7/'third_cold.json').exists():shutil.copy2(w7/'cold.json',w7/'third_cold.json')
p=read(pp)
for n in (14,16):
 s=p['content']['scenes'][n-1]
 for j in s['shots']+s['groups']:
  old=j['text']
  if n==14:j['text']=old.replace('沿岸鱼棚。','海船因风浪没有渔获。鱼嫂在内河自钓两尾小鲫鱼，鱼案边斜靠一根钓竿，远处海船空网停靠。').replace('刚卖出的鱼','内河刚钓的小鲫鱼').replace('银亮的鱼','内河小鲫鱼').replace('鱼嫂眼睛亮起来','鱼嫂看了一眼河边的鱼竿，眼睛亮起来')
  elif j['id'].endswith('_g2')or ('_st' in j['id']and int(j['id'].split('_st')[-1])>=6):j['text']=old.replace('说话先看对方眼睛。','在摊前交谈时先看对方眼睛。末句“我也会去”是离开菜摊后对自己说的，目光留在水面。')
  if j['text']!=old:print(j['id'])
save(pp,p)
assert not shot_pack.run(ep,None,True,True)and not shot_pack.run(ep,None,False,True)
cold(w7)
if read(w7/'cold.json')['report']['conclusion'].lstrip('*').startswith('通过'):begin(w7)
