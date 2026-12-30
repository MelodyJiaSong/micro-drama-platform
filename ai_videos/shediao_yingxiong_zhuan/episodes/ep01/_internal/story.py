import json
from pathlib import Path
I=Path(__file__).resolve().parent; E=I.parent
def get(n):return json.loads((I/n).read_text('utf8'))
def write(p,s):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,'utf8',newline='\n')
def dump(p,x):write(p,json.dumps(x,indent=2,ensure_ascii=False)+'\n')
tl=get('timeline.json');sc=get('scenes.json')
vision='从两家替孩子取名的喜悦，走到一个父亲不得不松开妻子的手。'
intent=['说书人的井台让两兄弟想起故乡','把没能打回去的遗憾留在酒桌','曲三认识郭杨的来历，郭杨却猜不透他','好客的人遇见一个疑心重的道人','门外的冷意进了屋','一杆枪让对手认出故人之后','把靖康的国耻变作两个孩子的名字','一个善念留下日后的变数','她以为一碗汤的事已经过去了','缴械的代价来得比许诺更快','救嫂与护妻，只能先做一件','同一碗粥倒转施救关系','为了报仇，只能听信陌生人','服丧的人听见了不该有的玩笑']
wait=['老者是否愿意坐下来讲','谁还在听','曲三会不会灭口','他为什么冷笑','囊中之物引出的误会能否解开','追兵为谁而来','这对未出世的孩子将如何相处','她是否敢救他','他究竟是谁','官兵是否守信','两人能否再见','铁心究竟是否已死','她能回来安葬丈夫吗','这份殷勤要什么回报']
foe='听众 张十五 张十五 张十五 曲三 张十五 郭杨二人 张十五 曲三 郭啸天 杨铁心 曲三 郭杨二人 郭杨二人 郭杨二人 郭杨二人 丘处机 郭杨二人 丘处机 丘处机 杨铁心 丘处机 郭杨二人 追兵 丘处机 杨铁心 郭杨二人 杨铁心 包惜弱 伤者 伤者 伤者 包惜弱 郭杨二人 郭啸天 郭杨二人 杨铁心 杨铁心 段天德 郭啸天 杨铁心 杨铁心 包惜弱 杨铁心 杨铁心 包惜弱 颜烈 包惜弱 包惜弱 包惜弱 颜烈 包惜弱 颜烈 包惜弱 包惜弱 包惜弱'.split()
assert len(foe)==56
def tab(cols,rows):return '\n|'+'|'.join(cols.split())+'|\n|'+'---|'*len(cols.split())+'\n'+''.join('|'+'|'.join(map(str,row))+'|\n' for row in rows)+'\n'
msg="""# 第一回　风雪惊变

本集体验：先记得一双短剑，再看一双放开的手。
Vision："""+vision+'\n\n## 体验地图\n'+tab('段 体验 事件',[(s['id'],intent[j],s['shots'][-1]['action'])for j,s in enumerate(sc)])+'## 观众轨\n'+tab('段 知道 在等 处理',[(s['id'],s['shots'][0]['action'],wait[j],intent[j])for j,s in enumerate(sc)])+'## 目标影响\n'+tab('事件 影响',[('取名','父辈不能雪的耻，交给下一代记住。'),('柴房救人','受伤青年有机会再次出现。'),('缴械','郭啸天失去防身的双戟。'),('救嫂','铁心和妻子分离，颜烈趁机接近。'),('答应报仇','惜弱随颜烈北行。')])+'## 台词逐句\n'+tab('镜 说者 对谁 台词 为什么 新信息',[(r['key'],r['speaker'],foe[r['n']-1],r['text'],intent[int(r['scene'][1:])-1],r['title']+'。'+r['action'])for r in tl if r['text']])+'## 站位与视线\n'+tab('场 谁 在哪 看得见',[(r['key'],r['actorNames'][str(r['lead'])],r['location']+str(r['actors'][str(r['lead'])][:2]),r['action'])for r in tl])
write(E/'decisions/story.md',msg)
write(E/'decisions/filming.md','# 第一集改编\n\nVision：'+vision+'\n\n江边、酒桌、夜林逐次缩小知情者的圈子。雪地与火夜用同一院门，先迎客，再迎追兵。柴房的汤碗在避难处反向交接。最后一镜留在惜弱脸上，死讯只出自颜烈之口。\n\n压缩了张十五的历史讲述、官兵追逐与沿途停留。台词是试剪改写。机位见 _internal/timeline.json，坐标以米计，朝负 Y 为零度。色彩版和白模共用各自场地的同一个时间轴。纸影另行表演，不参与三维位置校准。\n')
script='# 风雪惊变\n\n据下载本第一回压缩改编 · 台词试读稿\n'
for j,s in enumerate(sc):
 s['purpose']=intent[j]
 script+='\n## '+s['id'].upper()+'　'+s['location']+' · '+s['time']+'\n\n'
 write(E/'scenes'/s['id']/'decisions.md','# '+s['location']+'\n\nVision：'+vision+'\n\n## 观众\n\n'+intent[j]+'。留给下一拍的问题是，'+wait[j]+'？\n\n'+tab('镜 原文 拍法',[(r['id'],'L'+str(r['line']),str(r['lens'])+' mm，'+r['action']) for r in s['shots']]))
 for z,r in enumerate(s['shots']):
  script+='**'+r['id']+'**　'+r['action']+'\n\n'+('> '+r['speaker']+'　'+r['text']+'\n\n' if r['text'] else '')
  s['shots'][z]={**r,'camera':str(r['lens'])+' mm，从 '+str(r['eye'])+' 看向 '+str(r['at']),'cast':['c'+k for k in r['actors'] if int(k)<=9],'blocking':str(r['actors']),'lighting':r['time'],'dialogue':[{'who':('c'+str(r['who'])),'text':r['text']}] if r['who'] else []}
write(E/'story.md',script)
dump(E/'filming.json',{'title':'风雪惊变','status':'preview','content':{'scenes':sc}})
