from finals6 import *
from submit6 import begin
from tools import shot_pack
if not(w7/'second_cold.json').exists():shutil.copy2(w7/'cold.json',w7/'second_cold.json')
p=read(pp);f=read(ep/'filming.json');modified=[]
for n,start,bl in [(9,8,'晒场的三个孩子已经在玩跳绳唱歌，歌声先响。逍遥经过晒场时听见自己的名字才停下回头。'),(16,6,'菜摊紧挨河埠，摊子靠右，画面左侧两步就是通往码头的石岸。老杨在画右，逍遥靠画左，红果已经装进布袋。')]:
 s=p['content']['scenes'][n-1];film=f['content']['scenes'][n-1]
 for j in s['shots']+s['groups']:
  if j['id']!=s['groups'][-1]['id']and ('_st'not in j['id'] or int(j['id'].split('_st')[-1])<start):continue
  j['text']=re.sub('空间与连续性：.*','空间与连续性：'+bl,j['text']).replace('逍遥终于抬头说完“我也会去”。','逍遥从菜摊迈出两步到河口石岸，停下来，抬头朝水面说完“我也会去”。').replace('最后停在青年目光的变化，他望着码头，不是对着镜头喊话。','走出菜摊前他一直望着老杨，最后转身看码头。').replace('平常眼神','放松眼神')
  modified.append(j['id'])
 for i in film['shots'][start-1:]:i['blocking']=bl
 s['source']=shot_pack.scene_revision(film,f['source_revision'])
save(ep/'filming.json',f);save(pp,p)
for key in modified:shot_pack.run(ep,key,True,False)
assert not shot_pack.run(ep,None,True,True)and not shot_pack.run(ep,None,False,True)
cold(w7)
if read(w7/'cold.json')['report']['conclusion'].lstrip('*').startswith('通过'):begin(w7)
