"""配音导演本。仅从本集剪辑台词与服务音色快照编排，不发起任何声音任务。"""
from edition import *
from collections import defaultdict,Counter
q=get(V/'timeline.json');tracks=get(V/'voices.json');items={r['sid']:r for r in q}
home=E/'cue/_internal';current=home/'v3';vs=get(current/'voice_source.json');library={a['id']:a['name']for a in vs['voices']}
assign={r['actor']:r['options']['voice_id']for r in get(home/'v2/roles.json')}
for role,sound in {'侍卫':'正义勇士','黑衣人':'厚实男声','军士':'爽快小哥','店伴':'开朗学长'}.items():assign[role]=next(x['id']for x in vs['voices']if x['name']==sound)
assert len(set(assign.values()))==len(assign)==13
profile={
'张十五':'江上说书人。开口清亮能传到人群后排，提到荒井后把尾音收回去。进了店，才露出怕说错话的谨慎。',
'郭啸天':'北方来的猎户，气足，常笑着先把事揽下。看见妻子被挟持以后，控制呼吸再开口。最后几声靠气息支住。',
'杨铁心':'青年，心直，出声常抢在别人之前。用枪时呼吸短。到了柳树下，第一次连一句嘱托也说不圆满。',
'曲三':'酒铺掌柜，惯于藏拙。店里像是顺口插话，林中再见二人时反倒很平静。提到师门收声。',
'李萍':'说话敞亮，有主意，笑里常带三分打趣。被捆后仍会抓住空隙喊人，失手时声音刮破。',
'包惜弱':'说话不抢，照料人时声音有实实在在的力量。病榻上先向内缩，问到丈夫死因便咬住字不肯让过。',
'丘处机':'壮年道人，气息稳，突然转冷也不压嗓。出手后认枪，言语减速，赔罪坦荡。起名两处停顿要分清。',
'颜烈':'青年。声音在雪地、白帽和报出假名之后保持连贯。受伤时气息虚，私下下令字少，面对她则体面温和。不可笑得像已被识破。',
'段天德':'临安军官，对公子顺从，到两家门前才亮出官腔。翻脸时骤然收字。',
'侍卫':'夜林里的追兵。急跑之后换一口气，声音从侧后方来。',
'黑衣人':'随白帽公子的同一方人马。搜人时下令干脆，扮援兵时刻意喊给旁人听。',
'军士':'奉命喊话。迎风向房内高喊，念完威胁即停。',
'店伴':'早晨送来包裹。语气殷勤，禁忌的那一个字说得格外小心。'}
source_notes={
'a02':'能让人围拢的第一个问句，末尾等一声应答。','a03':'“认井”后留出听众想象空村的时间。','a04':'最后几个字轻，不做哭腔。','a05':'见他马上要走，先叫住，再问来处。','a07':'先报自己，再让出同伴，爽朗。','a12':'“山东”是久未遇到同乡的脱口而出。','a13':'像当着朋友的面拆穿一桩小事，笑意只在后半句。','a14':'笑完说出真正想问的话。','a17':'不抬头，问得像是酒价。','a19':'急着拦他，不要把劝阻也喊出去。','a24':'一半解释，一半替小鸡求情。','a27':'边赶蚊虫边自嘲。','a28':'声音突然截住。','a33':'压到彼此刚能听见。','a34':'两个人的名字分别递过去。','a38':'意在拆穿来历。姓氏要清楚。','a40':'话到一半，像是咽住。','b04':'刚忍住反胃，转过身来逗她。','b07':'方向变化极快，惊讶压过说话的礼数。','b12':'手腕被扣住的一瞬卡住气。','b14':'开口时先笑给客人看。','b15':'表面调侃，试探没有撤掉。','b17':'第一声只来得及叫丈夫。','b23':'转身带气。','b27':'解释前先把歉意落下。','b28':'向对方走近，认出后声音放开。','b32':'突然截断家常话，先听到再开口。',
'c01':'从马背上向身后人下令，不能与村中官军混成一个声音。','c13':'病人面前，着急也要收住。','c14':'先说恭喜，留半拍才交代缘由。','c17':'靖、康两个名字分开说，分别递给两位父亲。','c18':'两个字碰在一起才想起来，笑意一点点消下去。','c24':'抢答。','c30':'几乎不愿让人知道自己正在救他。','c34':'刚醒，出气短，字要能听清。','c35':'先制止他，后半句像说给小孩子听。','c36':'他在记名字，她提防门外。','c37':'压低，话赶在脚步声前面。','c38':'只说给自己听，发音不要故意阴沉。','c41':'日常的体贴，别演成诀别。','c42':'说出口又吞回去，提粥接住。',
'd02':'一面躲开量衣的手，一面逗笑。','d03':'记住这句话的家常，后面不要替它做回声。','d04':'报出全名，等对方表态，钱在桌上。','d07':'先把“活着”说清，再解释下一步。','d08':'邀功式揣摩，少许得意。','d09':'不同方向的蹄声让人突然惊醒。','d13':'冲着院门内威吓。','d16':'照公文念，居高临下。','d23':'假意担保，越沉稳越像真的。','d27':'两人距离很近。一个强忍，一个故意让他记牢。','d32':'挣绳时挤出一声，人往前扑。','d35':'不愿承认自己扶不起来。','d36':'把气留给两个人的托付，尾字尽量短。','d37':'再唤一声，得不到回音。',
'e04':'停了很久才说出口。','e07':'把这句话说成商量。','e08':'要她认准地标，回头再看一眼。','e11':'抢在对方转身之前喊出名字。','e12':'冲树后叫人，第二次带上惊慌。','e15':'话音跟不上箭。','e16a':'怕她也出事，吐字要利落。','e19':'表演给马上人听的仗义，略高过平常。','e23':'含混的梦话，仍叫得清丈夫的称呼。','e24':'先向门外，转回来时压低。','e25':'先认出人，再确认脸。','e27':'看她反应才决定怎样把话说完。','e28':'故意等他说错一个字。','e29':'“枪”是他的说法，压平，别作悬疑提示。','e31':'不是哭诉，在追问他的去处。','e32':'假名自然说，解释时不宜停得太久。','e33':'把话说到身侧去。','e34':'“报仇”逼她回头。','e35':'一句一点，迫使他明确答应。','e36':'利落答应，随即用劝食转走话题。','f03':'抢在她前面叫住店伴。','f04':'退一步但不让开底线。','f05':'先讲路引，再提自己的安排。','f07':'声音年轻，交代得仔细。','f09':'勒马后看着他，不放松。','f12':'轻些，先想到丈夫才开口。','f13':'接受同行仍要他记得承诺。','f15':'吸取上一回的经验，先问。','f17':'几乎截住他，后半句被迫中断。','f18':'把推托藏在礼数和玩笑里。'}
def tc(f):
 h,y=divmod(f,24*3600);m,y=divmod(y,24*60);s,g=divmod(y,24);return f'{h:02}:{m:02}:{s:02}:{g:02}'
def group():
 rows=[];by=defaultdict(list);prev=0
 done=set()
 for c in tracks:
  q=items[c['sid']];v=c['take']if c['voice']!='x'else c['speaker'];vid=assign[v];w=c['words']
  assert c['id']not in done;done.add(c['id'])
  assert c['enter']>=q['frame']and c['exit']<=q['frame']+q['frames']and prev<=c['enter']<c['exit']
  assert [c['voice'],w]in q['cues'] and len(w)<300
  prev=c['exit'];cnt=len(re.sub(r'[^\u4e00-\u9fff]','',w))
  assert w.strip() and cnt>0
  a=dict(c,part=q['scene'],key=q['key'],recordAs=v,voiceName=library[vid],options={'voice_id':vid},inTC=tc(c['enter']),outTC=tc(c['exit']),duration=round((c['exit']-c['enter'])/24,3),characters=cnt,tempo=round(cnt*24/(c['exit']-c['enter']),2),direction=source_notes.get(c['sid'],q['title']+'。照场内关系自然说话。'))
  rows.append(a);by[v].append(a)
 # group lines even if interlaced with a partner's replies. The slate retains all original cue IDs and the exit frame is exclusive.
 slates=[]
 for person,cast in by.items():
  for r in cast:
   if not slates or slates[-1]['part']!=r['part']or slates[-1]['role']!=person or len(slates[-1]['text'])+len(r['words'])>218 or len(slates[-1]['cues'])>=4:
    slates.append(dict(slate='T%03d'%(len(slates)+1),role=person,part=r['part'],voice=r['voiceName'],options=r['options'],text='',cues=[]))
   b=slates[-1];b['cues'].append(r['id']);b['text']+=(('\n'if b['text']else '')+r['words']);r['slate']=b['slate']
 assert len(rows)==207 and len(done)==207 and len(by)==13
 meta=dict(source=rel(V/'voices.json'),sha256=sha(V/'voices.json'),model=vs['model'],fps=24,frames=18025,roles=profile,ready_audio=False,planned=rows,grouped=slates,validation=dict(cues=len(rows),roles=len(by),slates=len(slates),textCharacters=sum(x['characters']for x in rows),maxCharactersPerSecond=max(x['tempo']for x in rows)))
 dump(current/'sessions.json',meta)
 print(meta['validation'])
 note=['# 风雪惊变 · 配音导演本','','**未录齐，不能当作声音交付。** 第一集共 31 场，以下是 207 句对白的录音窗口。按 24 帧计时，末列的拍法不念出。每句结束帧留给下一拍。音色来自 SeedAudio 1.5 目录，仍须以实际试音和回听为准。','','## 演员与称谓','','同一位道人报名前后用同一声线。黑衣青年、白帽公子与颜烈的音色相同，只有角色知道的事情才可以从语气里露出来。另给林中侍卫、黑衣随从和放火军士分配不同声音，免得同一个嗓音把三方人马连成一伙。','','| 录音角色 | 备选音色 | 句数 | 表演方向 |','|---|---|---:|---|']
 for k,v in by.items():note.append(f"| {k} | {v[0]['voiceName']} | {len(v)} | {profile[k]} |")
 note+=['','## 逐场对白']
 for i,c in enumerate(rows):
  q=items[c['sid']]
  if not i or rows[i-1]['part']!=c['part']:
   note+=['',f"### {c['part'].upper()}　{q['heading']}",'',q['location']+' · '+q['time'],'','| 分秒帧 | 镜头 | 片中称谓 | 对白 | 拍法 |','|---|---|---|---|---|']
  note.append(f"| {c['inTC'][3:]}–{c['outTC'][3:]} | {c['key']} | {c['speaker']} | {c['words']} | {c['direction']} |")
 write(E/'cue/配音导演本.md','\n'.join(note)+'\n')
if __name__=='__main__':group()