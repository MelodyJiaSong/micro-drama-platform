from core import *
# The staging notes refer to actual pilot framing. Keep image/audio references isolated per generation group.
notes={
4:'随行全景|背后三分之四跟拍，少年从石堤深处向第一片青叶走。两侧是水，尽头无路|入阵石堤',
5:'越肩远景|肩后抬高，堤头在下，固定的青叶一道接一道通向远处。先让他停步，再向上揭开莲池|入阵石堤',
6:'落脚特写|堤边在左，第一片青叶在右。蓝块只定腰胯投影，左脚留在石堤，右靴尖试压叶缘|左脚石堤，右脚首叶',
7:'侧面中全景|人朝青叶方向把重心移向右脚，左脚离开石堤，双脚在同一片叶上站住|青叶01',
8:'侧前中景|两靴都在第一片青叶上，身体略向前探，看着脚尖|青叶01',
9:'俯拍近景|只在原叶上屈膝试压，不换叶。叶面受压下沉，随后回弹|青叶01',
10:'中全景|从首叶往相邻青叶跨出一步，石堤留在身后|青叶02',
11:'升高远景|跟着他连续跨过第三片青叶，人物逐渐变小，露出前方叶列和未激活的石台|青叶03至04',
28:'俯拍渐近|少年乘褐叶来到裂柱南面，莲蓬在柱脚，粉瓣留在裂缝里。褐叶与柱保持一臂距离|裂柱南侧褐叶',
29:'过肩近景|莲蓬在右，白点在蓬心，上方是粉瓣。手指靠近，取籽前仍在孔里|裂柱南侧褐叶',
30:'手部特写|手心白点是刚取出的唯一一颗莲子，蓬心留暗孔。手只向包的方向收回|裂柱南侧褐叶',
31:'高位全景|把莲子收进右胯包。褐叶从柱子西侧绕走，画右的裂柱和粉瓣留下|绕柱褐叶',
32:'俯拍转中景|省去远处绕行，褐叶从柱阵再回到同一裂柱南面。莲蓬里的白点已经消失|裂柱南侧褐叶',
33:'重复过肩近景|复用取籽时的机位，暗孔代替白籽，裂口与粉瓣在同一个位置。手悬在空孔上方|裂柱南侧褐叶',
34:'侧面中景|人直起身，往上看同一瓣粉花，收手摸右后方的包，褐叶停在原处|裂柱南侧褐叶',
69:'斜后全景|省去途中的几座石台。少年举着有裂纹的短柄锤沿东北窄堤接近第六尊，石像在画左|东北折堤',
70:'低机位中景|沿窄堤走上石台，双脚踩稳后两手举锤，红色锤头仍连在柄上，石武士始终高过他|第六石台',
71:'侧面中景|左侧石武士，右侧少年。锤面打实石膝前的石甲才开裂，先有接触再有碎块，不能隔空碎石|第六石台',
72:'落地近景|锤头和断柄在脚尖前分开落定，碎石向台外滚。靴子与锤头保持距离|第六石台',
73:'中近景|他屈膝只拾起木柄，红色锤头一直在地上，无完整锤子|第六石台',
74:'斜上方近景|从手上跟到地面，半截木柄放回锤头旁边。两个部件没有接合|第六石台',
75:'拉远全景|双手空着退开一步，两截断锤留在碎甲外侧，远处还没有通路|第六石台',
84:'斜俯全景|省去折返的中段。空手乘褐叶从东南侧驶近八角台。台上四砖仍暗，断锤留在远处的第六石台|返程褐叶',
85:'落脚中景|褐叶在后，石台在前，双脚依次从叶缘踏上台沿，四砖尚未亮起|八角台外圈',
86:'俯拍转侧景|他走到交缝中央，脚踩实后四边才亮。转向东北，眼前尚无路|四砖交点',
87:'台沿中全景|他向台边迈出几步停下，只有紧贴台沿的第一根白柱从水下升至齐平|八角台内圈',
88:'起重机远景|人留在台上向台边移近，镜头顺着水花抬高。柱顶由近及远依次升出水面，落幅才连成路|八角台外圈',
89:'侧面中景|跨过台边试踩第一根已经停稳的石柱，脚下平台与柱顶等高|白柱桥首柱',
90:'侧后跟拍|他从第一根柱顶起跑，随镜头沿桥前进，身后石柱保持原位|白柱桥',
91:'越肩远景|省去桥中段，方向不变。前方露出桃林岸线与落花，身后仍是齐平的桥面|白柱桥近岸'}
overrides={6:'靴尖抵上叶子，叶面往下一沉，又慢慢托了回来。',9:'他试着屈膝往下压。叶子颤了颤，水面荡开两圈，他站住了。',11:'他加快脚步，往前连跨几片叶。再往前的路，在雾里只看得见一半。',28:'池上又是一排高柱。其中一根柱子有道旧裂痕，里头嵌了瓣粉色的花。',31:'他把白莲子收进右胯包，褐叶贴着柱侧滑过去。',32:'水道转了几个弯，眼前又有一只莲蓬。他俯身去摘。',69:'窄堤尽头只剩最后一尊。少年握着开裂的锤柄，朝它走去。',71:'锤头撞上石膝前的石甲，石身先裂，锤柄跟着折断。',72:'锤头在脚边砸出一声闷响。木柄滚了半圈，停在他面前。',75:'他退开一步等着。水面慢慢平了，路却没出现。',84:'褐叶把他带回了开头那座八角台。',85:'他从褐叶跨上石台外圈，看着正中那四块砖。',86:'靴底踩实，四块砖之间透出一线光。水下传来沉响，他转过身。',87:'第一根白柱破水，升到台面一样高的位置，停了。',89:'他先探一脚。这一次，脚下的白石纹丝不动。'}
def angle(v):
 x,y,z=[a-b for a,b in zip(v['target'],v['eye'])];az=math.degrees(math.atan2(x,y))%360;tilt=math.degrees(math.atan2(-z,math.hypot(x,y)))
 return (round(az,2),round(tilt,2))
layout116=read(H.parent/'lotus_space116/calibration.json')
for r in layout116['shots']:
 n=r['index']
 if n not in notes:
  v0=r['view']
  label={3:'跟拍远景',12:'俯拍全景',13:'脚步特写',16:'试探近景',21:'高位全景',25:'持锤中景',26:'锤击特写',35:'换叶全景',36:'侧拍全景',37:'大远景',39:'大远景',43:'临台全景',46:'铭文特写',47:'仰拍近景',49:'莲子特写',50:'病榻近景',52:'俯拍远景',55:'隔水远景',66:'取符特写',68:'大远景',77:'倒影近景',79:'铭文特写',80:'莲蓬特写',93:'石碑近景',95:'背侧中全景'}.get(n,r['size'])
  pos={14:'四砖仍暗，台外只有开阔水面',47:'白玉像高于少年，取脸和身后光轮',64:'少年立在第五尊石像旁，右手举起带裂纹的短柄',43:'从褐叶望去，白玉像立在水面前方的八角石台上',46:'镜头正对石座下的铭板，字只在审看层显示，实拍字样为「苦海无涯，回头是岸」',50:'回忆中卧于枕上的是婶婶，水阵里的少年不入画',55:'近岸脚下到对面石台之间是深水，无法直接迈过',77:'隔水望向白玉台，水面能看到白玉像的倒影',79:'闪回石座铭板，画面重心在下面一行「回头是岸」',80:'闪回同一只空莲蓬，白莲子已被取走',93:'石碑在少年前侧，四字自上而下读作「仙灵洞天」'}.get(n,r['event']or ref['items'][n-1]['detail'])
  notes[n]='|'.join([label,pos,v0['support']])
notes[30]='手部特写|从莲蓬带到掌心，白点是摘下的雪莲子。掌心抬到眼前，保留空孔作对照|裂柱南侧褐叶'
notes[31]='中近景拉至全景|先看他低头端详，跟住右手收进右后胯包的动作，再拉开看褐叶绕过裂柱|绕柱褐叶'
notes[33]='过肩近景|先重复摘取前的构图，再从空孔向上移到裂缝里夹着的粉色花瓣|裂柱南侧褐叶'
notes[34]='侧面中景|手从空莲蓬收回，摸到右后方的包，目光转向来路|裂柱南侧褐叶'
overrides.update({
29:'他俯下身，一颗饱满的雪莲子露在莲蓬中央。右手伸近，指尖刚碰到它。',
30:'他摘出最后一颗雪莲子，摊在掌心，惊奇地低声说「这么大的雪莲子？」',
31:'他瞧着手里的雪莲子，神色一软，轻声说「留着，给婶婶。」右手把它轻轻放进布包。褐叶带着他绕过柱子。',
32:'褐叶拐了几道弯。又一朵莲蓬映入眼帘，他习惯性地探手去摘。',
33:'指尖摸了个空。他一愣，疑惑道「咦？空的？」手停在空孔上方，顺着裂纹看见熟悉的粉色花瓣。',
34:'他摸了摸刚装进雪莲子的右胯包，回头看向来路，懊恼地低声说「怎么又绕回来了？」'})
notes[28]='俯拍渐近|褐叶顺水滑向石柱，柱脚露出一朵莲蓬|柱边褐叶'
notes[30]='手部特写|一颗雪莲子从蓬心落到掌心，随手抬到眼前|柱边褐叶'
notes[35]='换叶全景|褐叶顺水抵达东岔，前方两片青叶正好能接到另一条水道|东岔褐叶'
notes[81]='斜俯全景|他想起初上八角台时那片平整的石面|八角台'
notes[83]='后侧全景|视线越过柱间，看向最初入阵的石台|返程褐叶'
overrides.update({28:'褐叶擦过一排石柱。他低头，望见柱脚一朵莲蓬。',35:'前方两片青叶连向另一片褐叶。李逍遥看准落脚处，侧身准备跨过去。',49:'他摊开左手，雪莲子还带着水，右手的锤垂在身侧。',51:'他收好给婶婶的雪莲子，握紧短柄，转身去找下一处缺口。',81:'石刻闪过，他想起八角台中央那四块暗砖。',83:'他站直身子，越过柱间的水雾望向最初那座石台。'})
notes.update({
 13:'脚步特写|先看靴底压住四砖交点。交缝始终暗着，给后来认路留一个清楚的画面|入口八角台四砖',
 45:'中景|少年抬起的锤停在白玉台边，锤面始终与莲座隔开|观音台',
 48:'中景|面向白玉观音，右手把锤头降到膝旁，身子向后让半步|观音台',
 52:'俯拍远景|接下一个水口，人物已经离开白玉台，褐叶载他靠近西北面的石武士|第四尊近岸褐叶',
 65:'俯拍中景|切到东边柱墙旁的荷叶支路。褐叶在左，右边的矮石柱上有一只包铜小木箱，箱盖尚未打开|支路褐叶',
 66:'取符特写|承接同一只已经掀开的木箱，盖子朝远离少年的一侧翻开。五张符在木箱里|支路褐叶',
 67:'中近景|沿左手把符纸带到腰间，铜褐叶贴着矮柱，箱子留在原处|支路褐叶',
 79:'铭文特写|闪回白玉台上的同一幅刻字，读清下半句「回头是岸」|观音台铭牌',
 82:'脚步特写|与初登八角台时同一片暗砖。记忆中砖缝无光，石柱并未升起|回忆中的八角台',
 83:'后侧全景|回到此刻。少年空着双手站在褐叶上，视线转向来时的那座石台|返程褐叶'})
overrides.update({
 13:'他在四块石砖正中的十字缝上踩了一脚。砖缝没亮，水面也没动静。',
 45:'他认出莲座，猛地收住锤，险些失了平衡。目光往下一扫，看到台座上有字。',
 48:'他这才认出是观音。退半步，垂下锤子，带着一点后怕，小声赔礼「菩萨恕罪，差点砸错了。」',
 52:'绕过一段柱墙，第四尊石武士挡在前方的石台上。他抬眼看清这回是一身石甲。',
 65:'第五尊已碎。沿另一条荷叶支路，褐叶贴近一根矮石柱。李逍遥俯下身，用左手挑开柱顶的小木箱。',
 66:'箱盖已经翻开。他伸手捏住箱底的黄纸，取出五张朱砂灵符。',
 67:'他把五张符一起塞入腰间布包。小木箱敞着，留在柱顶。',
 79:'他想起观音台上那八个字。画面停在「回头是岸」。',
 81:'顺着「回头」二字，他想起入阵时最先踏上的那座八角台。',
 82:'闪回当初。靴底正踩在四砖交点，脚下那道十字缝没有亮。',
 83:'他一下直起身，越过柱列看向来路，脱口而出「对了，进来时那座石台！」'})
titles={45:'险些落锤',48:'菩萨恕罪',52:'第四尊在柱墙后',65:'支路石柱上的木箱',66:'从箱中取出五张灵符',67:'收符入包',83:'进来时那座石台'}
def assets():
 layout=put(H/'full.blend',U/'full.blend')
 cal=F/'calibration.json';base=dict(layoutSha256=sha(layout),geometry=audit['geometry'],fps=24,frameCount=track['frames'],predecessor=track['prior'],shots=[])
 last=None;draft=[];chapters=[];items=[]
 with (F/'angles.csv').open('w',encoding='utf-8-sig',newline='')as fd:
  log=csv.writer(fd);log.writerow(['镜号','机位','入帧','出帧','参考帧','机位XYZ','朝向目标XYZ','焦距mm','方位角','俯角','角度说明','支撑'])
  for j,row in enumerate(shots,1):
   n=row['n'];item=copy.deepcopy(ref['items'][n-1]);g=copy.deepcopy(ref['seedance']['groups'][n-1]);s=g['shots'][0];gid=g['id']=f'M{j:03}'
   label,pos,support=notes[n].split('|');v=row['sample'];act=overrides.get(n,item['detail'])
   az,tilt=angle(v);focal=int(v['lens'])
   ca=label+f'，{focal}mm，'+('俯拍' if tilt>=0 else '仰拍')+f'{abs(tilt):.1f}°。'+pos
   log.writerow([item['key'],row['camera'],row['a'],row['b'],v['fr'],v['eye'],v['target'],focal,az,tilt,pos,support])
   contacts={('婶婶' if n==50 else '少年'):support};stage=dict(view='@图片1',positions=ca,contacts=contacts,changes={('婶婶' if n==50 else '少年'):pos},camera=row['camera'],key=item['key'])
   ca=ca.rstrip('。')
   s.update(item=j,referenceTime=(v["fr"]-.58)/24,staging=stage,text='@图片1 '+ca+'。'+(act if not ca.endswith(act.strip('。'))else ''))
   if n in (30,31,48,83):
    template=ref['seedance']['groups'][33]
    voice=copy.deepcopy(next(x for x in template['inputs'] if x['kind']=='audio'))
    assert all(x['kind']!='audio'for x in g['inputs'])
    g['inputs'].append(voice)
    g['prefix']=g['prefix'].replace('。造型图只取外观','，李逍遥 · 声线@音频1。造型图只取外观')
    g['suffix']=template['suffix']
   if n in (65,66,67):
    g['prefix']=g['prefix'].replace('红块为锤头，短棕条为锤柄。','深棕色块代表小木箱，浅棕色是箱盖。黄块为符纸。短锤收在腰后，不占用左手。')
    g['prefix']=g['prefix'].replace('五灵符@','五张灵符@')
    g['prefix']+='\n木箱为深褐色木板包铜角，双铜箍，约半米宽，始终固定在支路的八棱矮柱上。符纸只从箱里取一次。'
   if n==48:g['prefix']+='\n始终朝向观音赔礼。白玉观音保持完好，身边只有垂下的短锤。'
   if n==83:g['prefix']+='\n手上空着。先认出方向，水面仍旧平静。'
   home=F/gid;upload=home/'upload'
   for i,file in enumerate(g['inputs']):
    source=Path(file['path'])
    if i==0:
     source=pp(v['fr'],True);file.update(width=960,height=540,role='机位位置图 · 只取空间、支撑和遮挡，不固定肢体和表情')
    else:assert sha(source)==file['sha256']
    target=put(source,upload/(('%02d_audio1.mp3'%(i+1))if file['kind']=='audio' else Path(file['path']).name))
    file.update(path=target.as_posix(),sha256=sha(target),bytes=target.stat().st_size)
   if n==87:g['prefix']+='\n升桥后景图只参考石材和池岸。本镜只升靠近石台的第一根，后面仍是开阔水面。'
   if n==88:g['prefix']+='\n位置图和升桥后景图说明的是结束时的桥面。承接第一根已升起，余下柱子由近及远依次出现。'
   if n==72:g['prefix']+='\n整身石武士图只取石材、造型和体量。承接石身已碎的状态，禁止恢复为完整立像。'
   if n in (29,30,33):g['prefix']=g['prefix'].replace('体块颜色只区分身份。','白点是莲子，深色圆孔是取籽后留下的空位。蓝块省去手臂，接触动作由演员完成。')
   if 69<=n<=75:g['prefix']=g['prefix'].replace('红块为锤头，短棕条为锤柄。','红块为锤头，短棕条为锤柄。蓝块不画手臂，持锤时手必须实际握住木柄。')
   if 28<=n<=34 or n in (49,51,80):
    g['prefix']=g['prefix'].replace('白点是莲子','白点是雪莲子')
   if n==33:g['prefix']=g['prefix'].replace('白点是雪莲子，深色圆孔是取籽后留下的空位。','莲蓬已空，中央只留一个深色空孔。')
   if n==31:g['prefix']+='\n画面里的这一颗从上一镜掌心接来，收好后再离开。'
   pr=home/'prompt.txt';pr.write_bytes(('\n'.join((g['prefix'],s['text'],g['suffix']))).encode('utf8'))
   g.update(promptPath=pr.as_posix(),promptSha256=sha(pr));draft.append(g)
   init=row['samples'][0];end=row['samples'][-1];before=init if last is None else last
   base['shots'].append(dict(index=j,shot=item['key'],camera=row['camera'],fixed=audit['geometry'],eye=v['eye'],target=v['target'],lens=focal,az=az,tilt=tilt,enter=before,start=init,view=v,exit=end,event=pos,contacts=contacts,imageSha256=g['inputs'][0]['sha256'],range=[row['a'],row['b']]))
   last=end
   item.update(image=(F/'cards'/f"{n:03}.png").as_posix(),t=(row['a']-1)/24,end=row['b']/24,detail=act,note=ca,badge=f'{gid} · {label} · {focal} mm',referenceUse='review-only')
   if not chapters or chapters[-1]['id']!=item['chapter']:chapters.append(dict(id=item['chapter'],t=item['t'],title={'s33':'S33 · 出林','s34':'S34 · 荷叶水阵与雪莲子','s35':'S35 · 换叶过水','s36':'S36 · 回头是岸','s37':'S37 · 最后一锤与升桥','s38':'S38 · 桃林里'}[item['chapter']]))
   if 29<=n<=34:item['title']=' · '.join(item['title'].split(' · ')[:2]+[{29:'莲蓬里最后一颗',30:'这么大的雪莲子？',31:'留着，给婶婶',32:'又见莲蓬',33:'空的？',34:'绕回来了'}[n]])
   if n in (28,35,49,81,83):item['title']=' · '.join(item['title'].split(' · ')[:2]+[{28:'柱脚的莲蓬',35:'前方能换道',49:'给婶婶的雪莲子',81:'想起第一座石台',83:'望向阵心'}[n]])
   if n==42:item['title']=item['title'].replace('绕回雾里','穿过雾中柱列')
   if n in titles:item['title']=' · '.join(item['title'].split(' · ')[:2]+[titles[n]])
   g['title']=item['title']
   items.append(item)
 write(cal,base)
 for g in draft:
  g['space'].update(place='仙灵岛水阵 · 双层预演121',layout=layout.as_posix(),sha256=sha(layout),calibration=cal.as_posix(),calibrationSha256=sha(cal))
 data=dict(version=3,part='ep03',lang='zh',title='第 3 集 · 荷叶水阵 · 观音指路',tagline='出林至桃林水声，共 88 镜。观音台读题，东侧支路开箱取符，六像破后回到入口。切换电影预演、几何走位与逐镜参考时保留播放进度。',duration=track["frames"]/24,items=items,chapters=chapters,navigation=[ref['navigation'][2]],images=[dict(path=(U/'comparison.jpg').as_posix(),caption='同帧对照 · 左侧仅供审看，右侧演示几何简化')],seedance=dict(model='Seedance 2.5',format='16:9 · 各镜独立 · 未提交',groups=draft))
 return data
if __name__=='__main__':
 meta=assets();write(H/'metadata.json',meta)
 print('inputs',sum(len(g['inputs'])for g in meta['seedance']['groups']))
