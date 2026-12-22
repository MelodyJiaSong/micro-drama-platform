from finals6 import *
from submit6 import begin
from tools import shot_pack
assert not(w7/'ready.json').exists()
if not(w7/'fifth_cold.json').exists():shutil.copy2(w7/'cold.json',w7/'fifth_cold.json')
p=read(pp)
for n in (9,16):
 for j in p['content']['scenes'][n-1]['shots']+p['content']['scenes'][n-1]['groups']:
  j['text']=j['text'].replace('香兰在晾衣竿旁拦住逍遥，一句话说了一半。逍遥停步等下文。','香兰在晾衣竿旁拦住逍遥。逍遥停下脚步转向她，香兰才开口，说到一半欲言又止。逍遥等她说下去。').replace('逍遥望向摊后，刚才想顶嘴的劲头没了。','逍遥仍看着老杨，刚才想顶嘴的劲头没了。')
save(pp,p)
assert not shot_pack.run(ep,None,True,True)and not shot_pack.run(ep,None,False,True)
cold(w7)
if read(w7/'cold.json')['report']['conclusion'].lstrip('*').startswith('通过'):begin(w7)
