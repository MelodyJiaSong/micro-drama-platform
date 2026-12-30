"""余杭客栈交付补图。仅使用同一实例的开口静态对照、抽屉极限位说明与院落实测。"""
from pathlib import Path
from PIL import Image
from evidence698 import cabinet,yard,sha,read
def static_opening(m,required):
 frame=m/'inspection/insert_yuhang'
 log=frame/'rays.json'
 if not required and not log.exists():return []
 record=read(log)
 assert record['project']==sha(m/'yuhang_689.blend')and record['layout']==sha(m/'yuhang_layout.json')
 assert record['rig']==sha(Path('tools/inn_hatch.py'))
 results=[]
 for key,label in [('story','床边闭合'),('story_open','床边开启'),('cut','俯看闭合'),('cut_open','俯看开启')]:
  f=frame/(key+'.jpg')
  assert record['images'][key]==sha(f)
  with Image.open(f)as i:
   assert i.width>=1440 and i.height>=810
   i.verify()
  results.append(dict(label='暗口实测 · '+label,path=f.as_posix(),sha256=sha(f)))
 assert len(set(x['sha256']for x in results))==4
 return results
def checked_court(m,required):
 record=m/'yuhang_court729.json'
 data=read(record);folder=m/'inspection/court_yuhang'
 assert data['project']==sha(m/'yuhang_689.blend') and data['program']==sha(m.parent/('yard741.py' if m.name in ('m51','m52','m53') else 'yard729proof.py'))
 rows={p['label']:p for p in data['parts']}
 assert len(rows)==10 and rows['井心']['origin'][:2]==[7.52,-20.731]
 assert rows['井心']['origin'][0]>rows['门石']['origin'][0]>rows['西舍北门轴']['origin'][0]
 assert [p['pieces']for p in rows.values()if 'pieces'in p]==[28,28]
 result=[]
 for key,title in [('yard','院落与门轴'),('well','井口、提桶和两件事件衣盆'),('apron','院东浅盆与木桶'),('cottage','西舍朝东'),('opened','西舍双门开启')]:
  f=folder/(key+'.jpg');meta=f.with_suffix('.json')
  if not required and not meta.exists():continue
  info=read(meta)
  assert info['source']==sha(record) and info['program']==data['program']and info['project']==data['project'] and info['image']==sha(f)
  with Image.open(f)as im:
   assert im.size==((1920,1080)if key=='yard'else (1440,810));im.verify()
  result.append(dict(label='院落实测 · '+title,path=f.as_posix(),sha256=sha(f)))
 return result
def extra(m,card,required=True):
 if card=='inn'and (m/'yuhang_court729.json').exists():return checked_court(m,required)
 if card=='inn':return yard(m,required)
 if card=='bed':return static_opening(m,required)+cabinet(m,required)
 if card=='store':return static_opening(m,required)
 return []

