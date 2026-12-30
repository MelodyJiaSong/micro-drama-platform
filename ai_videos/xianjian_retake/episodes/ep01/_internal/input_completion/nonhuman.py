from base import *
def creature(pid):
 p=packs[pid];f=folder(p);anchor=linkpath(p,'portrait')
 if pid.startswith('c40'):
  views=f/'views.png'
  if generate(views,'为图中同一位银发老年女妖演员制作完整全身三视图，最左正面，中间向右侧面，右边背面。按参考图原本宽颊、尖牙、灰发和发簪，交领深葡萄紫粗麻宽袖长袍，布鞋，手臂自然垂下，不要剑，不拿武器。人物从头到脚完整入画，三人等高，站在同一基线上，写实电影定妆照，无影棚标识，灰色背景，横幅16:9，无字。',[anchor]):return
 else:views=linkpath(p,'views')
 return generate(f/'expressions.png','为参考图同一个角色拍摄一排等宽三格肩部特写表情照，浅灰影棚柔光，正面近景、无字，横幅3:1。左格开心，中间悲伤，右格愤怒。固定原本的轮廓、色彩、材质与身体结构。禁止增加任何参考不存在的器官或装饰。'+('银发鬼婆的年龄、眉眼、发簪、牙齿按定妆原照，衣服按全身三视图。' if pid.startswith('c40') else '原本的植物精怪，没有人类五官。必须仅以叶片轻快向上舒展、叶片下垂收拢、前叶压低根须绷紧张开的三种变化体现情绪，不要画嘴巴或人脸。'),[anchor,views])
def voices():
 q=read(w/'remote_catalog.json');vs={i['name']:i['id'] for i in next(j for j in q['models'] if j['id']==q['default_voice_model'])['voices']}
 for cid,who,line in [('c40','神厨老佛爷','哼，往哪里逃？还不给我站住！'),('c72','超萌小奶音','咦？嘻嘻，嘘……呀！'),('c73','搞怪鸭子嗓','呼……哼！嘿，哈！')]:
  f=folder(packs[cid+'_base-01'])/'voice';p=f/'manifest.json'
  if p.exists():continue
  save(p,dict(voice=dict(voice_id=vs[who]),items=[dict(id='sample',text=line)]))
  with (f/'audit.log').open('w',encoding='utf8') as log:
   job=subprocess.run([sys.executable,'tools/media_audio.py',p],stdout=log,stderr=subprocess.STDOUT)
  print(cid,job.returncode,flush=True)
with concurrent.futures.ThreadPoolExecutor(2) as pool:
 a=pool.submit(voices)
 for k in ['c40_base-01','c72_base-01','c73_base-01']:creature(k)
 a.result()
