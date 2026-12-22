from finals6 import *
from submit6 import begin
from tools import shot_pack
assert not(w7/'ready.json').exists()
if not(w7/'sixth_cold.json').exists():shutil.copy2(w7/'cold.json',w7/'sixth_cold.json')
p=read(pp)
for n in range(7,17):
 for j in p['content']['scenes'][n-1]['shots']+p['content']['scenes'][n-1]['groups']:
  t=j['text']
  if n==8 and '阿珠'in t and ('_g4'in j['id']or '快快长大'in t):t=re.sub('空间与连续性：.*','空间与连续性：离井边几步的灶房竹篱边，只有阿珠和鸡群，井边洗衣声远远传来。',t)
  for x,y in [('唱到日上三竿，逍遥听出是在唱自己，回头看树下的孩子。逍遥回头，想装凶又忍不住笑。','第一声“小李子”响起，逍遥停下回头看树下的孩子，听到“日上三竿”才忍不住笑，等整首唱完再装凶回应。'),('她拿起一根红椒，笑着打趣他。','她拿起一根红椒，笑着打趣他，随即把红椒放回竹匾，双手空着。'),('秀兰把自己的礼物藏在背后','红椒留在晒椒桌上。秀兰空手背到身后，神秘地提起给他的礼物'),('丁伯搁下锄头，转向逍遥','丁伯仍撑着锄头，转向逍遥'),('逍遥低头应声再看向丁伯。','逍遥先看着丁伯，低头应声后再抬起眼。'),('果摊留下买果的铜钱。一枚红果从荷叶包里装进随身的布袋，露出一小截果皮。买果时他从腰侧另摸出自己的几枚散钱，买虾的整串钱仍在怀里。只将一枚红果收进布袋。','逍遥从腰侧另摸出自己的几枚散钱放在果摊上，买虾的整串钱仍在怀里。摊内老妇将一枚红果递给他，他接过放进腰侧布袋。'),('来福婶在身后夸小虎。逍遥脚步慢了一拍','逍遥继续往前走，听见来福婶在身后夸小虎，脚步慢了一拍'),('她说到菜市场和船家，逍遥眼前掠过鱼棚、码头，目光又落回她脸上。','她说到菜市场和船家，逍遥认真地看她，点了点头。')]:t=t.replace(x,y)
  j['text']=t
save(pp,p)
assert not shot_pack.run(ep,None,True,True)and not shot_pack.run(ep,None,False,True)
cold(w7)
if read(w7/'cold.json')['report']['conclusion'].lstrip('*').startswith('通过'):begin(w7)
