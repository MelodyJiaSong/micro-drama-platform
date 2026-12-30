from pathlib import Path
J=Path(__file__).parent;H=J.parent/'lotus_seed119'
def get(name):return (H/name).read_text('utf8')
def put(name,s):(J/name).write_text(s,'utf8')
s=get('core.py').replace('lotus_seed119','lotus_direct120').replace('==95','==91').replace('range(3566,3575)','range(3393,3402)').replace('(6,29,30,31,33,34,66,88)','(6,29,30,31,35,36,66,88)')
s=s[:s.index('def encode():')]+s[s.index('def stills():'):]
s=s[:s.index("if __name__")]+"if __name__=='__main__':stills()\n"
put('core.py',s)
s=get('metadata.py')
s=s.replace("def assets():",'''notes[28]='俯拍渐近|褐叶顺水滑向石柱，柱脚露出一朵莲蓬|柱边褐叶'
notes[30]='手部特写|一颗雪莲子从蓬心落到掌心，随手抬到眼前|柱边褐叶'
notes[35]='换叶全景|褐叶顺水抵达东岔，前方两片青叶正好能接到另一条水道|东岔褐叶'
notes[81]='斜俯全景|他想起初上八角台时那片平整的石面|八角台'
notes[83]='后侧全景|视线越过柱间，看向最初入阵的石台|返程褐叶'
overrides.update({28:'他拨开挡住视线的荷叶，望见柱脚一朵低垂的莲蓬。',35:'前方两片青叶连向另一片褐叶。李逍遥看准落脚处，侧身准备跨过去。',49:'他摊开左手，雪莲子还带着水，右手的锤垂在身侧。',51:'他收好给婶婶的雪莲子，握紧短柄，转身去找下一处缺口。',81:'石刻闪过，他想起八角台中央那四块暗砖。',83:'他站直身子，越过柱间的水雾望向最初那座石台。'})
def assets():''').replace("他拨开挡住视线的荷叶，望见柱脚一朵低垂的莲蓬。","褐叶擦过一排石柱。他低头，望见柱脚一朵莲蓬。")
s=s.replace("gid=g['id']","gid=g['id']=f'M{j:03}'")
s=s.replace("   items.append(item)","""   if n in (28,35,49,81,83):item['title']=' · '.join(item['title'].split(' · ')[:2]+[{28:'柱脚的莲蓬',35:'前方能换道',49:'给婶婶的雪莲子',81:'想起第一座石台',83:'望向阵心'}[n]])
   items.append(item)""")
s=s.replace("chapters.append(copy.deepcopy(next(x for x in ref['chapters'] if x['id']==item['chapter'])))","chapters.append(dict(id=item['chapter'],t=item['t'],title={'s33':'S33 · 出林','s34':'S34 · 荷叶水阵与雪莲子','s35':'S35 · 换叶过水','s36':'S36 · 回头是岸','s37':'S37 · 最后一锤与升桥','s38':'S38 · 桃林里'}[item['chapter']]))")
s=s.replace("仙灵岛水阵 · 双层预演119","仙灵岛水阵 · 双层预演120").replace('雪莲子与空莲蓬','摘莲换叶').replace('共 95 镜。第 29–34 镜更新了摘莲子和认路的反应。','共 91 镜。收好雪莲子后直接换叶，敲碎六像后回到阵心。')
s=s.replace("navigation=[dict(label='原版 95 镜与俯视图',href='/episode-preview?path='+V.as_posix()),ref['navigation'][2]]","navigation=[ref['navigation'][2]]")
s=s.replace("n in (30,31,33)","n in (30,31)")
put('metadata.py',s)
s=get('deliver.py').replace("id='s35-s38',title='荷叶水阵 · 雪莲子 · 完整 95 镜'","id='s36-s38',title='荷叶水阵 · 摘莲换叶 · 91 镜'").replace("s.index('ep03_lotus_full118'","s.index('ep03_lotus_seed119'").replace('.p119','.p120')
s=s.replace("('认出空莲蓬','s34','st36')","('换叶前进','s35','st2')").replace("第 29–34 镜先审摘取、收好和认路的反应。新增三句暂以字幕标时，配音未到。原有台词和音乐保留。","收好雪莲子后直达东岔，换叶前进。保留原声和配乐，新增两句暂以字幕标时，录音待回。")
s=s.replace("95 个摄影机","91 个摄影机").replace("1 4943","1 4726")
put('deliver.py',s)
s=get('check_pair.py').replace('4943','4726').replace('4944','4727').replace('3566,3575','3393,3402').replace('j==95','j==91')
put('check_pair.py',s)
s=get('checkweb.py').replace('lotus_seed119','lotus_direct120').replace('178.75','169.708333').replace("any('雪莲子'in it","any('摘莲换叶'in it").replace("86,95","86,91")
put('checkweb.py',s)
s=get('watch.py').replace("61.68,63.24,69.742,72.19","61.68,63.24,66.41,69.34").replace('73.27','71.84')
put('watch.py',s)
