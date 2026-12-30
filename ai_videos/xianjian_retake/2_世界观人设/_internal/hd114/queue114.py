from batch import *
import os
from revisions import *
from batch import w
def folder(i,c,v):return w/i/dest(i,c,v)
def work(i,c,v):
 if stop.is_set():return
 root=folder(i,c,v);root.mkdir(parents=True,exist_ok=True);f=root/(v+'.png');log=f.with_suffix('.log')
 if log.exists() or f.exists():return
 ref=folder(i,c,'front')/'front.png'
 if v!='front' and not ref.is_file():return
 text=prompt(i,c,v)
 if extra(i,c,v):
  if i=='yuhang' or c=='bay':text=text.replace(hints[i],'')
  text+=extra(i,c,v)
 if i=='maze':text+='莲叶巨大厚实，直径数米，足以承载一个人，扁圆略凹，舒展在真实水面。'
 if i=='island' and c in ['spark','forest']:text+='林间小径曲折通往刻有仙灵洞天的立石，石面正对来路。'
 if c=='inn':
  text=text.replace(hints['yuhang'],'只拍江南余杭两层木客栈的室外临街正门，灰瓦、褐木梁柱、白粉墙、幌子、竹帘和门前石阶。摄影师始终站在门外街上，严禁展示室内大堂。')
 if 'after' in i:text+='必须清晰拍到变化：'+reg['buildings'][i]['state']
 args=[sys.executable,'tools/codex_image.py','--out',f.as_posix(),'--prompt',text]
 if v!='front':args+=['--ref',ref.as_posix()]
 print('start',i,c,v,flush=True)
 with log.open('xb') as fp:
  r=sp.run(args,stdout=fp,stderr=sp.STDOUT)
 if r.returncode or not f.is_file():
  if b'timed_out' in log.read_bytes() and b'null' in log.read_bytes():print('UNKNOWN',f,flush=True);return
  stop.set();print('STOP',f,flush=True);return
 with Image.open(f) as im:
  im.verify()
  if im.width<1280 or im.height<720 or im.width<=im.height:stop.set();print('BAD',f,flush=True);return
 print('ok',i,c,v,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(max_workers=5) as pool:
  tasks={}
  while True:
   for task in list(tasks):
    if task.done():task.result();tasks.pop(task)
   if stop.is_set() or (w/'pause').exists():break
   choices=[]
   for i,c in pairs:
    if i!='yangzhou':continue
    for v in views:
     root=folder(i,c,v)
     if (i,c,v) in tasks.values() or (root/(v+'.log')).exists() or (root/(v+'.png')).exists():continue
     if v!='front' and not (folder(i,c,'front')/'front.png').exists():continue
     choices.append((i,c,v))
   if not tasks and not choices:break
   choices.sort(key=lambda a:not extra(*a))
   for args in choices[:5-len(tasks)]:
    tasks[pool.submit(work,*args)]=args
   time.sleep(3)




