"""机位原图。前一轮的主机位定装通过回执核对后才允许变向。"""
from retakes import *
def select(k,v='hd02'):
 f=locate(k,'front',v);verify(f,[locate(k)] if v=='hd02'else [])
 return f
def variations(key,v='hd02',take='hd01',angles=views[1:]):
 brief=spec(key);f=select(key,v)
 for a in angles:
  yield (key,a,standard+'以照片为唯一实物依据。保持同一组石材、墙缝、大小和每件家具，严禁重复物件，不要沿用上张的机位。禁止增添灯座、牌匾、门窗、墙缝火把、瀑布或新道具。'+brief[views.index(a)],[f],take)
def retouch():
 return [edit('lotuslake','保留原有石桥、莲潭、栏柱、宽度、桃林和山色。把照片里远端的高大立像移到岸上，往里退3米，身高约2.1米，两个莲座间距3.6米。岸上在像后留出10米长的草地卵石小径，门墙在更深处。把整堵深灰墙向左偏移三米，门洞位于墙体正中央。宫门是一座独立低矮的石门厅，细嵌框线浅青灰大石板，头顶完整黛蓝筒瓦双坡顶和平直浅灰脊，两侧到头后有草地与林荫。矩形洞内是暗青石廊，红色毯子。门上小石匾刻水月宮。水平正拍，42mm，退回到离北岸20米的桥面。'),
 edit('courtyard','原图左边缺了一尊像，右边多出一尊。保留画面中的低瓦屋顶与石桥直栏、草地小径、矩形门洞和里面红毯。把两尊石像的站位改成夹住中间的路，分别在小路靠近桥头的左右两侧，垂直对称轴为桥面中线，离开水边三米，不能堵住小路。让矩形入口挪到石墙正中央，石墙整体稍微向画左移，门洞后是暗廊与暗红毯，门额刻水月宮。门左右墙长相等。',v='hd03',anchor='hd02')]
if __name__=='__main__':
 batch=[]
 for k in sys.argv[1:]:
  if k=='correct':batch+=retouch()
  else:batch+=list(variations(k,'hd01'if k in ('vow','tomb')else'hd02'))
 parallel(batch)