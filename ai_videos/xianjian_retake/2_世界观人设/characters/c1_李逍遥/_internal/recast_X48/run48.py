from boards import *
a=[600,601,603,604,605,611,613,614,618,620,621,622,623,626,627,629,632,633,634,635,637,639,640,641,642,644,646,647,648,649,650,662,663,665,668,669,671,672,675,676,679,681,683,689,692,693,696,699,701,704,706,707,710,711,712,715,717,718,719,722,735,900,902]
allrows.extend([None]*(903-len(allrows)))
for row in read(ward/'extra.json'):allrows[row['code']-1]=row
sel.extend(a)
custom.update({601:'惊觉的青年。保留他在梦境里的装束，表情警醒。',605:'持剑青年。只调整面部，剑的长度和飞行路径、镜头景别完全保留。',614:'闭眼熟睡中的青年。不能让他睁眼。',618:'闭着眼的青年。不能让他看向镜头。',900:'梦中警觉回头的青年，不改变光线、镜头裁切、动作、服饰、眼神。',902:'画面左侧起身的青年。右侧妇人、室内构造和道具保持原样。'})
for k in [626,629,634,640,641,642,672,675,706,711,735]:
 custom[k]='左侧的年轻男主角。保留他此刻穿的全部衣服，不动其他人物，尤其是不改旁人的头脸。'
lock=threading.Lock()
def launch(t):
 with lock:
  time.sleep(1.25)
 return make(t)
old=[191,197,210,213,235,307,332,385,450,518,558,184,189,196,206,209,212,215,217,221,223,227,230]
order=[900,902,604,618,627,635,637,639,663,679,719,601,326]+a
if __name__=='__main__':
 tsks=inventory();print(len(tsks),sum(len(t['keys'])for t in tsks),flush=True)
 if len(sys.argv)>1:
  target={t['code']:t for t in tsks if t['code']not in old and not (root/t['out']).exists() and not (ward/'logs'/(t['key']+'.log')).exists()}
  batch=[target[i] for i in list(dict.fromkeys(order+list(target))) if i in target]
  if len(sys.argv)>2:batch=batch[:int(sys.argv[2])]
  print('scheduled',len(batch),flush=True)
  with ThreadPoolExecutor(int(sys.argv[1]))as pool:print(collections.Counter(pool.map(launch,batch)),flush=True)

