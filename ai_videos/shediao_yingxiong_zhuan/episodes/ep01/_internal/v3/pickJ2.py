"""按单个会话和图盘复核的补镜。未知的原近门镜头仍等原回执，增加另一个桥面远景。"""
from pickupJ import *
import re
def confirm(item):
 f=V/'new_stills'/item/'take.log'
 home=Path.home()/'.codex'
 msg=f.read_text('utf8',errors='ignore')
 thread=re.findall('thread_id.{0,9}?([0-9a-f-]{36})',msg)[0]
 ses,=(home/'sessions/2026/12/27').glob('*'+thread+'*.jsonl')
 payload=[json.loads(l)['payload']for l in ses.open(encoding='utf8') if json.loads(l)['type']in('event_msg','response_item')]
 gens=[x['item']['status']for x in payload if x.get('item',{}).get('kind')=='image_gen.generation']
 failed=gens==['failed']
 unresolved='workspace routing discovery failed'in msg and not gens and not any(x.get('type')=='custom_tool_call'for x in payload)
 detail=dict(thread=thread,receipt=sha(f),imageGen=gens,routeFailed=unresolved,hasFiles=any((home/'generated_images'/thread).glob('*.png')))
 dump(f.parent/'check.json',detail)
 assert not detail['hasFiles'] and (failed or unresolved),detail
 return detail
bridge=('b07 b09 b06','南宋雪夜的最后一线蓝暮色，摄影机从图3同一个昏暗雪村土屋穿过敞开的门直望村外，前景仅见极虚的两侧木门缘和一支腊梅，远景是一座矮石拱小桥横过结冰的小溪，石桥有两排石栏，桥的一头朝着我们，一条铺雪小路从桥的这一头弯过两三间茅屋直通镜头。唯一行人是图2那位圆斗笠，棕色长蓑衣，斜背剑挂黄穗的道人，刚刚大步走上桥正中间，斗笠轮廓清晰，在画心占全图高度约十分之一。全景，漫天大雪，有纵深的远处，桥外有几户人家点了暖灯。用长焦隐约读到姿态。画面中只有桥面上这一个人影，没有屋里的其他人物。')
work['bridgeJ']=bridge
def shoot(x):
 if x=='bridgeJ':return make(x)
 proof=confirm(x);work[x+'2']=work[x]
 print(x,proof['thread'],proof['imageGen'],proof['routeFailed'],flush=True)
 make(x+'2')
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as pool:list(pool.map(shoot,sys.argv[1:]))
