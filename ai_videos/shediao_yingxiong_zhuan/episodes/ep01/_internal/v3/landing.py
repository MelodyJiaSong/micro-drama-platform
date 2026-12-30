"""为已交付的片段标注观看入口，早期制作资料原样留在下方。"""
from edition import *
from readthrough import public
import sys
def make(stage):
 intro='## 第一集 · 风雪惊变 · 第三剪'
 cut=P/'board_v3'
 active=get(cut/'preview.json')
 board=public(cut)
 items=get(V/'timeline.json');anchors={q['sid']:q for q in items}
 assert len(items)==215 and sha(R/active['video'])==active['sha256']
 def deep(sid,title):
  q=anchors[sid];t=int(q['start'])
  return f'[{t//60:02d}:{t%60:02d} {title}]({board}&scene={q["scene"]}&shot={q["id"]})'
 gray=next(x['file']for x in active['downloads']if '白模'in x['label'])
 assert (cut/gray).exists()and (E/'逐镜审看.html').exists()
 for path,h,prefix in [(E/'README.md','b9255b579c973a1b39f6672ff44d5abbc50414126522fe49d335ac71548a1ab9',''),(D/'README.md','447ae3b458e0bdda8eb33e669f0059a36b888dcb5f888f05c1e63b65726802b2','episodes/ep01/')]:
  page=path.read_text('utf8');first='## 第一集 · 第二轮画面试剪'
  assert first in page
  if intro not in page:assert sha(path)==h
  prev,rest=page.split(first,1)
  front=prev.split(intro)[0].rstrip()
  root=f'{prefix}previews/board_v3/'
  rundown=[
    intro,
    f'**[先看故事板]({board})**　[对看白模]({board}&view=geometry)　[逐镜审看]({prefix}逐镜审看.html)　[第三版分场]({prefix}第三版分场.md)',
    f'12 分 31 秒，31 场，215 镜。逐镜切换独立生成的高清剧照。声音含配乐、环境和动作声，**人物对白暂以字幕呈现**。只供第一集审看，未提交 Seedance。',
    '　·　'.join([deep('a05','遇见张十五'),deep('b24','认出枪法'),deep('d04','银子的去处'),deep('e09','柳下分手'),deep('f20','最后一只碗')])]
  if stage=='F':rundown.append('白模用于核对机位和走位。当前网页仍保留 13 处场地的早一版动作，附件更新中。查找公文的是郭啸天，举起腰牌的是杨铁心。两处说明以逐镜审看中的更正版为准。')
  if not prefix:
   rundown.extend([f'离线时可以直接播放[故事板文件]({root}board.mp4)或[无声白模]({root}{gray})。要对照某一镜，打开[逐镜审看](逐镜审看.html)，用左右键前后移动。可查看原画、场地广角、同位空景与本镜人物。故事板原幅为 1672 × 941，审看片为 1920 × 1080。', 
   '### 第一遍先看故事',
   '说书人和兄弟俩怎样从听客变成一桌酒友？为什么夫妻俩肯让陌生人进门？到了岔路，留在柳树后面的人又为什么等不到丈夫？本次改编沿着这三个问题展开。',
   '建议先看完再读[改编研究](改编研究.md)。独立观众只拿到画面和片内字幕，曾指出旧剪会把圈套看成报恩，后续又找到了雪地认错人的一镜。改后复核者能够复述主要因果。观众按半秒间隔抽看，没听声音，也没有在正常速度下连续观看。网页版本沿用复核过的画面，另换 E 版音轨。',
   '[旧剪首看](_internal/v3/qc/首看原话-v2.md)　[三剪首看](_internal/v3/qc/first-screen/首看原话.md)　[换人问题复查](_internal/v3/qc/recut-viewer/首看.md)　[改后复核](_internal/v3/qc/recut-viewer/verify-C/复核.md)　[声音与出处](cue/声音审看与出处.md)　[配音导演本](cue/配音导演本.md)'])
  else:rundown.append(f'[分集说明与独立观众复核]({prefix}README.md)　[改编研究]({prefix}改编研究.md)　[声音与出处]({prefix}cue/声音审看与出处.md)')
  rundown.append('---\n\n以下为早期试剪及当时的记录，单独保留供比较。')
  write(path,front+'\n\n'+'\n\n'.join(rundown)+'\n\n'+first+rest)
  print(rel(path),sha(path))
 p=E/'改编研究.md'
 if '## 雪夜的两件证物' not in p.read_text('utf8'):
  assert sha(p)=='68b89a8907a0b06917423a79a9f3917c2384ab01d654a651a25a246825b224c2'
  write(p,p.read_text('utf8').rstrip()+'''

## 雪夜的两件证物

第一回第 221 行把两个人的动作分开。郭啸天从倒下的黑衣人怀中取出公文，杨铁心发现腰牌。公文说明官府也在找刺客，腰牌让兄弟俩知道敌人已经到了自家门前。摄影先跟纸从衣襟里出来，再让观众看到系绳垂下。对白分别由兄弟俩说。

三维道具采用本机楷书轮廓拟写案由和朱记。腰牌的孔、窄身、分栏和几处刻纹参考[金代女真文银牌摹图](https://commons.wikimedia.org/wiki/File:Shaigino-Jurchen-paizi.png)，[查阅图](_internal/v3/source/jin/Shaigino-Jurchen-paizi.png)随本集留存。铜色、系绳、刻字取舍和公文格式均为美术设计。摹图没有提供剧中人的姓名和差事，片中不作逐字翻译。独幅故事板另画，牌形和字迹与动画道具仍有差别。
''')
if __name__=='__main__':make(sys.argv[1])
