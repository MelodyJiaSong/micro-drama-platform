from ovalstory import *
import ovalstory as board
V=U/'wide'
stage=V/'draft';stage.mkdir(exist_ok=True)
# Coordinates in a single 836 by 470 cell. The vertical ordinate is the point of contact with the path.
placements=[
 (172,274,85,'山道尽头，两只黄绿色小妖一低一高，高的那只藏在瀑布前的石头上。'),
 (209,301,92,'右边一只伏低，另一只在更远的高处。人还在榕树这一头。'),
 (192,294,93,'第一只离地，人在原地看见它扑来。留出飞扑距离，等逼到身前再横刀。'),
 (103,273,83,'人从树根旁退到左边。第二只从远端起跳，树干正好隔开了它和人。'),
 (181,298,90,'长树根把两只小妖隔开。人绕过树干，只需先接近前面的一只。'),
 (252,286,91,'第一只被打散，泥点和碎叶落回路上。另一只留在路的远端，转过头来。'),
 (206,295,95,'剩下的一只沿路贴地抢进。人先让出它的扑击路线，再转身追刀。'),
 (218,291,86,'停下喘口气，等水洼平静。刚以为路通了，右边的石头后面又响了一声。'),
 (176,297,90,'裂岩后面露出一对深绿卷角。人停在树下，隔着一整段山路望过去。'),
 (194,281,85,'大妖还在远处，藤鞭已经抽过半条路。等它的梢头到了，人才横刀拦下。'),
 (208,281,88,'风先在右方的落叶间打了个旋。中间的空路留给一道由右向左逼近的竖直龙卷风。'),
 (123,288,84,'风把人打退到榕树根边。大妖还守在远处，一条长路重新露出来。'),
 (167,284,87,'大妖在远处腾空，准备越过山道。人刚站稳，得等它扑到才接这一刀。'),
 (187,283,87,'大妖落地后又从远处甩藤，露出甲片下的根。人挡开藤梢，趁空隙抢上去。'),
 (264,290,85,'一刀斩断主根，人已退出叶甲倒下的范围。远处只剩摊倒的碎叶。'),
 (326,282,76,'人沿山道往前走，水声留在身后。越过这片林子才会到荷池。')]
def prepare():
 board.U=V;board.J=V/'art';board.Z=stage
 board.book=[(*entry[:2],*pos[:3],entry[5],pos[3])for entry,pos in zip(book,placements)]
 board.compose()
 # Near edge of the nearest monster body, not the vine, as judged in the full-size art.
 stops=[576,563,515,515,509,704,501,None,668,654,695,649,563,582,None,None]
 old=rd(U/'index.json');ix=rd(V/'index.json')
 frame=[]
 for i,(m,x0) in enumerate(zip(ix,stops)):
  x,y,w,h=m['ellipse'];assert abs(y-h/2-360)<108 and h<156 and x-w/2>0 and h<old[i]['ellipse'][-1]
  if x0:
   gap=(x0-placements[i][0]-.166*placements[i][2])/836
   assert gap>.31,(m['id'],gap)
   frame.append((m['id'],round(h/720,3),round(gap,3)))
 wr(V/'checks.json',dict(height=[round(k['ellipse'][3]/720,3)for k in ix],edge_clearance=frame))
 print('guard',frame,'height',min(m['ellipse'][3]for m in ix),max(m['ellipse'][3]for m in ix))
if __name__=='__main__':prepare()
