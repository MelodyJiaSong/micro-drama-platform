from finals6 import *
from submit6 import begin
from tools import shot_pack
assert not(w7/'ready.json').exists()
if not(w7/'fourth_cold.json').exists():shutil.copy2(w7/'cold.json',w7/'fourth_cold.json')
p=read(pp)
for n in range(7,17):
 for j in p['content']['scenes'][n-1]['shots']+p['content']['scenes'][n-1]['groups']:
  old=j['text'];t=old
  if n==16 and '买果妇人'in t and '我也会去'not in t:t=t.replace('低头盯着一匾新鲜的果子，问摊后的价钱。','先低头看果子，避开搭话的妇人，随即抬眼对摊内灰头帕老妇询价。').replace('说话先看对方眼睛。','逍遥只和摊内的灰头帕老妇对视交谈，不回应摊外妇人。')
  if '回想'in t:t=t.replace('表情和嘴型随对白。','只有现场说话的人开口。回想是画外声，现场所有人保持闭嘴，不对嘴。')
  t=t.replace('说话先看对方眼睛。','面对面交谈时视线落在说话的对象上，独白、歌声、回忆和明确指定的视线动作除外。')
  j['text']=t
save(pp,p)
assert not shot_pack.run(ep,None,True,True)and not shot_pack.run(ep,None,False,True)
cold(w7)
if read(w7/'cold.json')['report']['conclusion'].lstrip('*').startswith('通过'):begin(w7)
