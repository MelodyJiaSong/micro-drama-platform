from axisplan import *
import sys
import time
folder=aa/'native'
def review(name,brief,images):
 viewer.directory=root/'.audit/adhoc_agents/2026-12-23/inn-watch';viewer.directory.mkdir(exist_ok=True,parents=True);viewer.work=folder
 viewer.ask(name,'你是本次唯一独立图像审片人。仅看附件和以下说明，绝不调用工具、不修改文件、不委派。不声称听过声音或看过连续视频。图片按行排列。先给通过或不通过，指出会让普通观众看不懂的必改项和具体画面根据。区分可见问题与抽帧未覆盖的部分，200字内。'+brief,images)
k=sys.argv[1]
if k=='shore':
 review('shore','看第三集林战的预演，从海上到靠岸、入林发现异常、小怪进攻到雾中初见荷塘，中间是刻意保留的两段动作白模，暂未做真人特效。新台词配音还在排队。看观众能否跟上叙事和空间线索，迷宫是否一下暴露了六个目标。',[aa/'shorefull.jpg'])
elif k=='cuts':
 review('nativecuts','第一集三段补拍的选用部分和相邻镜头，按帧号顺序。新原条中没打算入片的部分不在这里。检查迎客时随从和首领、讨酒时醉汉位置、下楼提壶的连续性，图二为迎客段的更密抽样。分别判断能否采用。',[folder/'cuts.jpg',folder/'entry.jpg'])
elif k=='episode':
 review('nativewhole','按全片115个节拍各取一帧。伙计从剑仙梦醒来，招呼住客，打赏、赶人、送菜、把客人不要的酒给门口醉汉，换来夜半学剑之约。故事和场面能否看懂？注意主要动作和人物。',[folder/f'ch{j}.jpg'for j in (0,40,80)])
