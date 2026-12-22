from river11 import *
from tools import scene_board
if not(run11/'cold_second.json').exists():shutil.copy2(run11/'cold.json',run11/'cold_second.json')
p=read(pp);fi=read(ep/'filming.json');tim=read(run11/'timeline.json');w=next(x for x in p['content']['scenes'] if x['id']=='s22');fm=next(x for x in fi['content']['scenes'] if x['id']=='s22')
for x in w['shots']+w['groups']:
 x['text']=x['text'].replace('他听到婶婶两字眉头一紧','他听到“李大娘”时眉头一紧').replace('听到她提起婶婶','听到她说“李大娘”')
 if x['id']in tim:tim[x['id']]['story']=x['text'].split('表演：')[1].split('\n')[0]
for name in ['beats','action']:fm['shots'][2][name]=fm['shots'][2][name].replace('听到她提起婶婶','听到她说“李大娘”')
w['source']=shot_pack.scene_revision(fm,fi['source_revision'])
save(pp,p);save(ep/'filming.json',fi);save(run11/'timeline.json',tim);scene_board.build(ep,fm)
for z in w['shots']+w['groups']:
 assert not shot_pack.run(ep,z['id'],True,True)
 assert not shot_pack.run(ep,z['id'],False,True)
print('verified')
