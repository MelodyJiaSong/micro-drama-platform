from episode import *
# Every editorial decision uses 1-based slot numbers from the immutable 134B preview.
# Source frame numbers refer to decoded pictures (exclusive end), including VFR heads.
rows=[];total=0
def pick(n,a=None,b=None,take=None,reason=None):
 global total
 start,end=ct[n-1];gid=cgrp[n]['id'];src=film;ver='134B'
 if take:
  gid=take if take not in ('lake','depart') else gid
  if take=='lake':src=u/'vfx/lake.mkv';ver='138 · 同场水面合成'
  elif take=='M023R133':src=l/'M023R133/original.mp4';ver='133 · 补拍原条'
  elif take=='depart':src=u/'vfx/depart3.mkv';ver='138 · 上叶合成'
  else:
   ver='128' if gid.startswith('M') else '115'
   src=i/('lotus_take'+ver)/gid/'original.mp4'
 assert src.exists(),src
 a=start if a is None else a;b=end if b is None else b
 assert 0<=a<b and (take or (start<=a<b<=end)),(n,a,b)
 extra={22:31,24:18,57:64}.get(n,0)
 rows.append(dict(index=len(rows)+1,prior=n,key=clips[n-1]['key'],source=src.as_posix(),revision=ver,group=gid,frames=[a,b],timeline=[total,total+b-a+extra],reason=reason or '沿用上版'))
 if n==22:rows[-1]['inserts']=[dict(source=film.as_posix(),frames=[1108,1139],purpose='人物入画接回 134B 已校正比例与抬头动作的镜头。')]
 if n in (16,18,19,21):rows[-1]['prop']={'frame':72,'source':(i/'lotus_take115/S34-G02-2/original.mp4').as_posix(),'matte':'vfx/petal.json','purpose':'保持先前落在铜叶中心的白色花瓣，柱后按遮挡裁切。'}
 if n==24:rows[-1]['inserts']=[dict(source=src.as_posix(),frames=[73,91],purpose='取出破天锤后，切回所见的坚硬石像，略去两手重新抓握的时间。')]
 if n==57:
  rows[-1]['inserts']=[dict(source=src.as_posix(),frames=[146,174],purpose='接空水面，背影入画。'),dict(source=next(r['source']for r in rows if r['prior']==37),frames=[14,50],purpose='切回此前刻字的后半句，作为回忆。')]
 total+=b-a+extra
pick(1)
pick(2,reason='沿视线切到水面与前路的荷叶，不露后面石像所处的位置。')
pick(3)
pick(4,reason='背面远景与正面接同一侧斜挎包。')
pick(5,reason='集中在靴底试探，贴着水面看叶子承重。')
pick(6,b=379,reason='脚下站住即切，省去平举双臂再放下的动作。背面接正面同侧挎包。')
pick(7,b=421,reason='只留一瞬睁眼，疑问的后半句接到再次压叶。')
pick(8,b=479,reason='近看两靴再次轻压，最深的下蹲之前接起步。')
pick(9)
pick(10)
pick(12,reason='从青叶上迈步直接接脚踩上石面，去掉接岸处突然换成褐叶的俯拍。')
pick(13,b=648,reason='收到脚下的信息后切荷叶，缩短仰头发怔。')
pick(14,1,51,'S34-G02-2','随人物蹲下看叶缘，落在叶上的花瓣做插入，给他伸脚的时间。')
pick(15,52,81,'S34-G02-2','靴尖先试叶缘，切到上叶后找平衡。')
pick(16,12,68,'depart','从后脚离开台边切入。他在褐叶上站起后失去重心。石台沿用同场上一条空景，保留本条原有演员及褐叶运动。')
for n in [17,18,19]:pick(n)
pick(21,a=1062,reason='从叶缘靠近台面时入，缩短直立等待。')
pick(22,0,28,'M023R133','先单看石武士，人物出场接回已校正比例与抬头动作的湿石台。')
pick(23,28,73,'S34-G04-1','视线落在面前的石像上，听到关于破天锤的嘱咐。')
pick(24,91,142,'S34-G04-1','取锤后插入一眼石像，略去调整握法。避开松手后锤头悬空的尾帧。')
pick(25,0,29,'S34-G04-2','用实际落锤和开裂替掉踢腿定姿。')
pick(26,b=1372,reason='先跟石甲倾倒，切向落水的碎石，水响延入下一尊。')
pick(28,b=1484,reason='靠近人物与石像，少露周边短柱。直接衔接树林下第二尊崩塌，脚边碎石落下就走。')
pick(27,a=1385,b=1417,reason='第二尊之后从褐叶看向堤尾的第三尊，省掉模型感重的俯拍。')
pick(30,b=1579,reason='蓄力后切到锤头和石臂，撞击时不再看到他望向镜头。')
pick(31,b=1609,reason='水花升起即走，缩短挥锤后的摆姿。')
pick(32,b=1668,reason='只给水中浅白的线索，延后菩萨身份揭晓。')
pick(34,9,31,'S36-G01-1','惯性赶到下一座，动作接着上一锤。')
pick(35,31,54,'S36-G01-1','举到一半看清眼前的对象，停住。')
pick(37,5,57,'S36-G01-2','举锤看见白衣才停，刻字留给观众。念出菩萨时仍在座铭特写。')
rows[-1].update(key='s36_st3',replacesKey='s36_st6')
pick(36,49,95,'M043','台词在座铭上已经开始。只留向上看到白像的背面，剪掉侧脸可见却不张嘴的前段。')
pick(38,a=2002,reason='叶子驶向第四尊。去掉重复正面全景，让到岸与上台在两镜之间发生。')
pick(40,0,46,'M046','用近景接向侧面挥锤，避开和第一尊相同的莲花与全台，留到手腕卸力。')
pick(44,60,89,'S36-G04-1','脚落在第一片叶上，略去台边向空中猛扑。')
pick(45,109,130,'S36-G04-1','从重心前倾接入第二步，压短中途重复停顿。')
pick(46,133,156,'S36-G04-1','跟着脚下的方向看他跨到铜叶。三步都用同一条，省略收锤和再取的过程。')
pick(47,3,30,'S36-G04-2','切到下一座的近处再提锤。')
pick(48,30,76,'S36-G04-2','发力到石甲开裂，跟随飞屑切碎落。')
pick(49,22,38,'M046','局部借用第四尊原条中倒下的石裙与落石，左右翻转接第五尊的方向。没有人物。')
rows[-1].update(group='M046_insert',sourceGroup='M046')
pick(50,a=2554,reason='碎响未止就看向手里的锤子，去掉正对镜头发怔。')
pick(51,reason='先看锤柄的裂痕，再见他抬头找最后一尊。')
pick(53)
pick(54,reason='看见锤柄，咬紧牙发力，跟到挥锤。')
pick(55)
pick(56,2,37,'lake','保留原条的倒像和水花，底景换成本场紧接着的雾湖。')
pick(57,107,131,'S37-G02','先见锤断后低头的反应，抬眼看到水面仍是空的。想起刚才看过的后四字，转向起点。')
pick(58,0,21,'S37-G03','剪出脚落上叶片的第一步，避开后面长期静止和身后的柱子。')
pick(59,a=3084,reason='略过前景遮挡和等待，只看白光亮起。')
pick(60,b=3146,reason='只看发白的方砖，舍去人还在台边起步的一瞬。')
pick(61,a=3170,reason='靴底落向方砖，白光转为金色。')
for n in [62,63]:pick(n)
pick(64,a=3375,b=3404,reason='只看他先踏稳，再转到跑上石桥中段，省去强接同一步造成的空间跳动。')
pick(65)
pick(67,reason='跑到路边临水望远，接他视线里的木桥。')
pick(68,a=3645,reason='回到人俯身辨字，缩短无声空看。')
for n in [69,70]:pick(n)
removed={11:'走过青叶后接岸处却变成了铜叶',20:'重复的微缩俯拍',29:'游戏地图式折堤俯视',33:'举锤前已认出菩萨的倒影',39:'同机位看见人瞬移到台上的重复远景',41:'台边积木状石堆',42:'迈向空气的侧影',43:'衔接错位的起跳',52:'无动机地再翻包和转身',66:'跑远后突然回到桥头静立'}
# [source frame start, exclusive stop, picture treatment]. Crop and mirror are local edit operations.
treatments={
 2:[(96,157,'crop=640:360:640:30')],
 4:[(234,301,'hflip')],5:[(301,364,'crop=864:486:240:200')],6:[(364,379,'hflip')],7:[(400,421,'crop=896:504:202:16')],
 8:[(445,479,'crop=864:486:166:232')],13:[(637,648,'crop=928:522:176:34')],
 14:[(32,51,'crop=640:360:324:350')],15:[(52,81,'crop=832:468:444:220')],
 22:[(0,28,'crop=640:360:550:0')],
 26:[(1316,1358,'crop=768:432:398:38'),(1358,1372,'crop=544:306:702:290')],28:[(1419,1484,'crop=992:558:134:46')],
 32:[(1634,1668,'crop=992:558:244:76')],34:[(9,31,'crop=768:432:84:0')],35:[(31,54,'crop=768:432:84:0')],
 37:[(5,57,'crop=768:432:240:180')],36:[(49,95,'crop=800:450:478:0')],
 24:[(73,91,'crop=576:324:704:0')],30:[(1566,1579,'crop=672:378:608:168')],
 40:[(0,46,'crop=832:468:270:34')],
 44:[(60,89,'crop=736:414:52:304')],45:[(109,130,'crop=704:396:268:324')],46:[(133,156,'crop=736:414:114:142')],
 49:[(22,38,'crop=512:288:712:296,hflip')],
 51:[(2577,2596,'crop=640:360:68:354')],
 57:[(107,131,'crop=640:360:322:80'),(14,50,'crop=416:234:632:246')],
 58:[(0,21,'crop=736:414:82:246')],
 60:[(3124,3146,'crop=832:468:158:186')],
 67:[(3594,3617,'crop=544:306:724:68')]
}
for r in rows:
 if r['prior']in treatments:r['grade']=[list(a)for a in treatments[r['prior']]]
R={r['prior']:r for r in rows}
assert len(R)==len(rows) and set(R)|set(removed)==set(range(1,71))
assert set(R).isdisjoint({11,20,29,33,39,41,42,43,52,66})
assert not {r['key'] for r in rows}&{'s34_st30','s34_st33','s34_st34','s34_st35','s35_st2','s35_st8'}
def loc(n):return R[n]['timeline'][0]
def dur(n):a,b=R[n]['timeline'];return b-a
if __name__=='__main__':
 assert sha(film)==cur['sha256']
 digests={src:sha(src)for src in set(r['source']for r in rows)}
 write(u/'timeline.json',dict(referenceUse='preview-only',previous=cur['sha256'],fps=24,frames=total,sourceSHA256=digests,removed=removed,rows=rows))
 print(len(rows),total,display(total),{n:display(loc(n))for n in [14,16,19,22,23,25,27,32,34,37,36,40,44,47,50,51,56,59,61,65,67]})
