from episode import *
# Every editorial decision uses 1-based slot numbers from the immutable 134B preview.
# Source frame numbers refer to decoded pictures (exclusive end), including VFR heads.
rows=[];total=0
def pick(n,a=None,b=None,take=None,reason=None):
 global total
 start,end=ct[n-1];gid=cgrp[n]['id'];src=film;ver='134B'
 if take:
  gid=take if take!='lake' else gid
  if take=='lake':src=u/'vfx/lake.mkv';ver='135 · 双层合成'
  else:
   ver='128' if gid.startswith('M') else '115'
   src=i/('lotus_take'+ver)/gid/'original.mp4'
 assert src.exists(),src
 a=start if a is None else a;b=end if b is None else b
 assert 0<=a<b and (take or (start<=a<b<=end)),(n,a,b)
 rows.append(dict(index=len(rows)+1,prior=n,key=clips[n-1]['key'],source=src.as_posix(),revision=ver,group=gid,frames=[a,b],timeline=[total,total+b-a],reason=reason or '沿用上版'))
 total+=b-a
for n in range(1,13):pick(n)
pick(13,b=654,reason='收到脚下的信息后切荷叶，缩短仰头发怔。')
pick(14,1,51,'S34-G02-2','随人物蹲下看叶缘，用近水的铜叶承接发现。')
pick(15,52,85,'S34-G02-2','靴尖先试叶缘，切到上叶后找平衡。')
pick(16,a=786,reason='略去起步的反向走位，从重心落到荷叶开始。')
for n in [17,18,19]:pick(n)
pick(21,a=1062,reason='从叶缘靠近台面时入，缩短直立等待。')
pick(22,b=1139,reason='走到石像面前，转向画外之前切近景。')
pick(23,39,91,'S34-G04-1','视线落在面前的石像上，听到关于破天锤的嘱咐。')
pick(24,91,142,'S34-G04-1','看见从包里抽锤，避开松手后锤头悬空的尾帧。')
pick(25,0,29,'S34-G04-2','用实际落锤和开裂替掉踢腿定姿。')
for n in [26,27,28]:pick(n)
pick(29,b=1529,reason='只留辨明第三尊方位的时间。')
pick(30,b=1582,reason='在视线回到镜头前切冲击。')
pick(31,b=1622,reason='水花升起即走，缩短挥锤后的摆姿。')
pick(32,b=1668,reason='只给水中浅白的线索，延后菩萨身份揭晓。')
pick(34,4,31,'S36-G01-1','惯性赶到下一座，动作接着上一锤。')
pick(35,31,54,'S36-G01-1','举到一半看清眼前的对象，停住。')
pick(37,3,62,'S36-G01-2','看见座下刻字，让停手有缘由。略过特写中换手倒握锤头的动作。')
rows[-1].update(key='s36_st3',replacesKey='s36_st6')
pick(36,29,95,'M043','背影看清白像时才说出不能砸，避开对着观众发狠的表情。')
for n in [38,39]:pick(n)
pick(40,0,63,'M046','留出收锤后转身找路的动作。')
pick(44,47,96,'S36-G04-1','脚落在第一片叶上，略去台边向空中猛扑。')
pick(45,96,132,'S36-G04-1','沿原条的同一个方向连续换脚。')
pick(46,132,161,'S36-G04-1','空着手跨到铜叶，落脚时不再突然出现锤子。')
pick(47,3,30,'S36-G04-2','切到下一座的近处再提锤。')
pick(48,30,81,'S36-G04-2','保留原条的连贯发力和撞击。')
pick(50,reason='画外碎石落地，切回他的反应。')
pick(51)
pick(53)
pick(54,reason='看见锤柄，咬紧牙发力，跟到挥锤。')
pick(55)
pick(56,2,37,'lake','保留原条的倒像和水花，底景换成本场紧接着的雾湖。')
pick(57,b=2964,reason='只看他望向水面，切掉近处凸起的方块。')
for n in range(59,64):pick(n)
pick(64,a=3389,reason='从靴子开始发力接上桥。')
pick(65)
for n in range(67,71):pick(n)
removed={20:'重复的微缩俯拍',33:'举锤前已认出菩萨的倒影',41:'台边积木状石堆',42:'迈向空气的侧影',43:'衔接错位的起跳',49:'落下的方块石堆',52:'无动机地再翻包和转身',58:'无动作站在柱阵中的重复交代',66:'跑远后突然回到桥头静立'}
R={r['prior']:r for r in rows}
assert len(R)==len(rows) and set(R)|set(removed)==set(range(1,71))
assert set(R).isdisjoint({20,33,41,42,43,49,52,58,66})
assert not {r['key'] for r in rows}&{'s34_st30','s34_st33','s34_st34','s34_st35','s35_st2','s35_st8'}
def loc(n):return R[n]['timeline'][0]
def dur(n):a,b=R[n]['timeline'];return b-a
if __name__=='__main__':
 assert sha(film)==cur['sha256']
 digests={src:sha(src)for src in set(r['source']for r in rows)}
 write(u/'timeline.json',dict(referenceUse='preview-only',previous=cur['sha256'],fps=24,frames=total,sourceSHA256=digests,removed=removed,rows=rows))
 print(len(rows),total,display(total),{n:display(loc(n))for n in [14,16,19,22,23,25,27,32,34,37,36,40,44,47,50,51,56,59,61,65,67]})
