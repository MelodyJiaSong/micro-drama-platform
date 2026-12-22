from river11 import *
from tools import scene_board
from PIL import Image,ImageOps
from io import BytesIO
p=read(pp);fi=read(ep/'filming.json');data=read(run11/'timeline.json')
if not(run11/'cold_first.json').exists():shutil.copy2(run11/'cold.json',run11/'cold_first.json')
ref=read(rd/'boardlist.json')['list']
for sid in ['s18','s22']:
 st=next(x for x in fi['content']['scenes']if x['id']==sid)
 ps=next(x for x in p['content']['scenes']if x['id']==sid)
 folder=ep/'scenes'/sid/'board';bk=run11/'board_backup'/sid
 if not bk.exists():shutil.copytree(folder,bk)
 if sid=='s22':
  for name in ['beats','action']:st['shots'][2][name]=st['shots'][2][name].replace('笑意一下消失，扭头看画左，神情惊愕','听到她提起婶婶，眉头一紧，转向画左追问')
 for shot in ps['shots']+ps['groups']:
  s=shot['text'].replace('他脸上的笑意骤失','他听到婶婶两字眉头一紧，向姑娘急切追问').replace('笑意一下消失，扭头看画左，神情惊愕','听到她提起婶婶，眉头一紧，转向画左追问')
  if shot['id']=='ep1_s18_g1':s=s.replace('最后低头看瘪下去的渔网。','最后低头看瘪下去的渔网。青年继续走向水端，张四留在空篓边不动，镜头随青年侧移交代他越过张四时的位置变化。')
  if shot['id']=='ep1_s18_g3':
   s=s.replace('时长：24秒','时长：26秒').replace('桥根左后方石堤','桥根左后方原先放空篓的石堤')
   shot['duration']=26;data[shot['id']]['seconds']=26
  shot['text']=s
  if shot['id']in data:data[shot['id']]['story']=s.split('表演：')[1].split('\n')[0]
 ps['source']=shot_pack.scene_revision(st,fi['source_revision'])
 for g in st['groups']:
  k='ep1_'+sid+'_'+g['id'];dest=pack6(k).parent/'board.png'
  count=len(g['shots']);cols,rows=(1,1)if count==1 else scene_board.grid(count)
  grid=Image.new('RGB',(cols*800,rows*450),'#181615')
  for z,key in enumerate(g['shots']):
   path=next(x['plate']for x in ref if x['key']==sid+'_'+key)
   frame=Image.open(root/path).convert('RGB');grid.paste(ImageOps.fit(frame,(800,450)),((z%cols)*800,(z//cols)*450))
  buf=BytesIO();grid.save(buf,format='PNG')
  if dest.exists():assert dest.read_bytes()==buf.getvalue()
  else:dest.write_bytes(buf.getvalue())
save(pp,p);save(ep/'filming.json',fi);save(run11/'timeline.json',data)
for sid in ['s18','s22']:
 st=next(x for x in fi['content']['scenes']if x['id']==sid)
 scene_board.build(ep,st);assert not scene_board.stale(ep,st)
 assert all(q['board'] for q in scene_board.panels(st,ep))
for sc in p['content']['scenes']:
 if sc['id']not in ('s18','s22'):continue
 for x in sc['groups']+sc['shots']:
  assert not shot_pack.run(ep,x['id'],True,True)
  assert not shot_pack.run(ep,x['id'],False,True)
print('ok',stamp())
