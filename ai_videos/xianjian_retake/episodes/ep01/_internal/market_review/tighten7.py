from finals6 import *
from submit6 import begin
from tools import shot_pack
f=out('s7-s16')/'audio_preview.json'
assert sha(f)==read(b/'check5.json')['entries']['s7-s16']['sheet']and sha(root/read(f)['audio'])==read(b/'asr.json')['audio']
save(w7/'listen.json',dict(approved=True,sheet=sha(f),audio=sha(root/read(f)['audio']),time=stamp(),source=rel(f),reply='已听过，认可，直接出第二集',question='第二集出片已授权。AI Video 制作技能的《出视频前检查清单》还要记录整集听审。你是否已听过并认可刚交付的第二集有声预览（05:04）？',authorization=auth6))
if not(w7/'first_cold.json').exists():shutil.copy2(w7/'cold.json',w7/'first_cold.json')
prom=read(pp);fi=read(ep/'filming.json');s7=prom['content']['scenes'][6];film=fi['content']['scenes'][6]
place7='清晨灶间，逍遥在画左望右，老板娘在画右望左。灶后有两口锅。买虾的五十文已收在衣内，桌上没有钱，全段不摸钱、不交钱，店巾始终搭在青年右肩。'
updated=[]
for j in s7['shots']+s7['groups']:
 ix=int(j['id'].split('_')[-1].lstrip('gst'))
 if '过门前他顺手收起店巾。'in j['text']or ('_st'in j['id']and ix>=4):
  z=j['text'].replace('过门前他顺手收起店巾。','').replace('青年收好铜钱，出门前仍有店巾，过门槛后径直走向井台。','青年空着手跨过门槛，店巾随脚步轻晃，径直往井台去。')
  z=re.sub('空间与连续性：.*','空间与连续性：'+place7,z)
  j['text']=z;updated.append(j['id'])
for i in film['shots'][3:]:i['blocking']=place7
s7['source']=shot_pack.scene_revision(film,fi['source_revision'])
assert '收起店巾'not in str(s7)and '收好铜钱'not in str(s7)
save(ep/'filming.json',fi);save(pp,prom)
for key in updated:shot_pack.run(ep,key,True,False)
assert not shot_pack.run(ep,None,False,True)
cold(w7)
if read(w7/'cold.json')['report']['conclusion'].lstrip('*').startswith('通过'):begin(w7)
