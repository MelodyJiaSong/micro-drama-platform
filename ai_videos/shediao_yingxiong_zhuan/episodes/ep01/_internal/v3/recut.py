"""按首看反馈重剪。始终取第一次审看的源本，运行两次不叠改。"""
from edition import *
first=V/'qc'/'first-screen'
lines=(first/'story.cut').read_text('utf8').splitlines()
base={x['sid']:x for x in get(first/'timeline.json')}
dialogues={
 'a38':'4郭盛的双戟，杨再兴的枪。两位好汉，是瞧不起我？',
 'a39':'3那就收下了。曲三哥，这身功夫跟谁学的？',
 'a41':'2不接，走不了。埋深些，谁也别动。',
 'c29':'6难道是来捉道长的？',
 'c41':'3一个人吃没滋味。陪我吃一碗？',
 'e18':'6我丈夫会回来！我得等他！'
}
actions={
 'a39':'深蓝衣的杨铁心双手接下金壶，米袖郭啸天弯身拾起同套小金杯，曲三望着他们。林间月冷。',
 'b16':'紧贴桌面。一只套着乌纱帽、隐约散出发丝的沉重布包滚出皮囊，撞翻了酒。桌沿遮住其余部分。',
 'b17':'包惜弱猛抓住丈夫杨铁心的胳膊，惊得说不出话，杨侧身护在她面前，两人朝桌下看。',
 'c01':'一队黑衣骑手出现在雪村房前，领头的靛青衣青年指着积雪上的足印叫同伴搜屋，手里的长弓正要举起。',
 'c41':'炉边的杨铁心端给包惜弱一碗刚煮好的粥。桌上另一碗正冒着热气。妻子有话要说，先接过碗。',
 'e17':'李萍被拽下马，甲兵上前拿住她，远处衣背中箭的杨铁心已随惊马没入晨雾。',
 'e19':'素灰衣包惜弱被押在栗马上。戴盔甲兵与一队蒙面黑衣人对峙，后者假借救人拦下去路。'
}
out=[]
e18=next(q for q in lines if q.startswith('e18 '))
lines.remove(e18)
idx=next(j for j,q in enumerate(lines)if q.startswith('e11 '))
lines[idx:idx]=['@turn|拂晓，另一条路|还在等他|老柳树下',e18,'@road|拂晓|迟了一步|村外岔路']
for q in lines:
 if q.startswith('@turn|同一刻'):q='@turn|拂晓，押送途中|安排好的援兵|柳树下至官道'
 sid=q.partition(' ')[0]
 if sid in dialogues or sid in actions:
  meta,act,dialog=q.split('|')
  if sid in dialogues:
   h=meta.split();h[5]='%.6f'%(base[sid]['frames']/24);meta=' '.join(h)
  q='|'.join([meta,actions.get(sid,act),dialogues.get(sid,dialog)])
 out.append(q)
write(V/'story.cut','\n'.join(out)+'\n')
write(V/'conform.py',(first/'conform.py').read_text('utf8').replace("e18='与此同时　老柳树下'","e18='老柳树下',e19='官道上'"))
write(V/'score_mix.py',(first/'score_mix.py').read_text('utf8').replace("'ashes','e18','e23'","'ashes','e19','e23'").replace("'fraud','e08','e17',24,-1","'fraud','e08','e19',24,-1"))
for p in ['conform','continuity']:sp.run([sys.executable,V/(p+'.py')],cwd=V,check=True)
b=get(V/'timeline.json')
print([(x['sid'],x['frames']-base[x['sid']]['frames'])for x in b if x['frames']!=base[x['sid']]['frames']])
print('handoff',[(q['sid'],q['key'],round(q['start'],2)) for q in b if q['sid']in ['e10','e18','e11','e12','e17','e19']])
