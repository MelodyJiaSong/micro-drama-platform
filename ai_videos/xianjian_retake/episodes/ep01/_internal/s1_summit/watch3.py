from editing import *
from viewer import ask
movie=stage/'s1_summit_cut.mp4'
ed=read(stage/'edl.json')
def block(n):sheet(movie,'director%d'%n,1,28*n,28,196,6)
with ThreadPoolExecutor(3) as pool:list(pool.map(block,range(5)))
sheet(movie,'impact_v3',4,27.75,10.5,208,5)
sheet(movie,'swipe_v3',10,19.8,3,204,5)
sheet(movie,'insert_v3',5,56.9,2,204,5)
brief='你是本次唯一独立观众。请凭成片连续每秒截图、洞内加密截图、第二击与床脚加密截图和字幕审看真人古装片片段。请从观众视角判断开场上剑快慢、空间与两次追击、剑与跌落关系、梦醒和卧房道具与情绪能否看懂，标明秒数、是否必须改或可给导演审片，限制在250字内。不读其他文件，不使用工具，未听声音不对声音下结论。片子哈希 '+sha(movie)+'\n'+(stage/'zh.srt').read_text('utf8')
ask('director_view',brief,[work/'screen'/('director%d.jpg'%n) for n in range(5)]+[work/'screen/impact_v3.jpg',work/'screen/swipe_v3.jpg',work/'screen/insert_v3.jpg'])

