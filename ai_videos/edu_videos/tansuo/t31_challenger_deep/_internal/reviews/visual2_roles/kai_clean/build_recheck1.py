from pathlib import Path
import copy
import hashlib
import json
import re

BASE = Path('edu_videos/tansuo/t31_challenger_deep')
DIR = BASE / '_internal/reviews/visual2_roles'
OLD = DIR / 'kai_clean_report.json'
OUT = DIR / 'kai_recheck1.json'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
old_sha = sha(OLD)
old = json.loads(OLD.read_text(encoding='utf-8'))
expected = {'script.md':'cb092d8bdb126aba583aa8aadcba60cb4f346f32e0d278e7dffd3a7397abe8b5','script.en.md':'a52f402ecc6b6ca13c66a6aa67039a4d2310957c26c853bbce72f54a9fdd047a'}
assert {n:sha(BASE/n) for n in expected} == expected
rx = re.compile(r'^- (l\d+):\s*\[([^]]+)\]\s*(.+)$',re.M)
scripts = {n:rx.findall((BASE/n).read_text(encoding='utf-8-sig')) for n in expected}
comments = {
'l01':('l02仍直接回答看不见海底时怎样知道深浅；新中文“这一来一回”把计时对象说清，英文结尾改成shape of the seabed，均不改变凯只提出问题的知识边界。','中从“看不见”问“怎么知道”，英We can’t see后问How do we know，仍像人在海面上索取办法；林的新解释能接住这个疑问。'),
'l04':('凯原句未改；l03目的地及深度未改，l02说高低起伏而不再强调立体地图也不影响接受出发。','“那就下去看看/Let’s go down and have a look”仍是对已经给出目的地的行动提议，不需要重复刚听过的数字。'),
'l05':('凯原句及回答l06均未改；l02的地图用词调整不向凯提前提供太阳光分层信息，原问答仍完整。','“外面越来越暗了/It’s getting darker out there”先给当下缘由，再问阳光多深，口语顺序未变。'),
'l07':('中文首个“它”改成“这条鱼”，在首次指鱼时更明白；第二个“它”已有同句锚点。英文未改。l06到l08仍是暗处看见亮点、问光源、林确认，未提前知道发光器。','中“这条鱼肚子下面那些亮点”先把对象指出来，再问是不是自己发光；英指出little lights后问来源，仍是观察后的自然求证。实际鱼画面未在本次核验。'),
'l10':('凯原句未改；l09英文Look at it from below比旧句更明确要求看同一条鱼，随后凯注意漂下白点，l11回答海雪，观察切换仍自然。','中用“往下飘的小白点”，英用white bits drifting down through the light，都是不知道名称时按外观发问；没有为了接l09硬复述发光结论。'),
'l13':('l12现是林分享研究者在另处拍到的水母影像，凯接着问眼前姿态，来源与当前观察分开。英改成Is it hanging there like that, waiting for prey?，只猜测是否等猎物；l14仍以It could be限定，不是凯已知捕食事实。','中“伸着触手停在那里”后问“是在等猎物吗”顺口；英hanging there like that描述悬在水中的姿态，waiting for prey提出猜测，短问比旧长串更易说。未实际听音；hanging的词典义未经MCP核验。'),
'l16':('凯原句未改；l15由“继续下潜”改为林想看看更深动物，仍把注意力带向更深处。凯这时问下潜体感差异，l17直接回答舱压与壳，未抢说泡沫杯。','中先说外面水压大、舱里没变化，再问为什么；英How come是直接口语追问。l15谈更深处后提出自己正感受到的疑问，有真实当下动机。'),
'l19':('凯原句未改；l18现在先接压力更大仍有鱼，再分享研究者在另一处约八千米拍到狮子鱼的资料。由八千米鱼问是否能到本次最深目的地，逻辑更连贯；l20仍只说尚未确认。','“那这些鱼能游到……吗/Can these fish go all the way down…”自然追问范围，不是在声称最深处必有或必无鱼；八千米资料已由林刚刚给出。'),
'l21':('凯原句未改；l20中文变口语说“还没人确认”但仍答应到海底找小动物。看见海底呼叫林、l22确认并停艇的次序未变。','“林，看，海底！/Lin, look! There’s the bottom!”仍是让同伴注意新见目标的短呼叫，没有增加世界纪录总结；可见海底需制作画面落实。'),
'l23':('凯原句未改；l24仍答声呐补充旧区域地图，新中文明说真正测量要开艇一片片经过，英文add those measurements指代更清楚。没有改变凯从有限灯光问远处地形的动机。','先说灯只能照这一小块，再问远处能不能测，理由与问题直接相连；英文beyond them仍指灯光范围外，林回答的是测量方法。'),
'l25':('凯原句未改；l24新中文明确真测量要移动，但同时说明这里过程加速，l26看见动物后让艇停在这儿并拉近，寻找地形到观察活动小点之间没有要求凯知道尚未识别的物种。','“那里有个小东西在动，你看见了吗/There’s something tiny moving over there. Do you see it?”是请同伴共同辨认，l26直接应答，口语承接仍完整。'),
'l28':('凯原句、l27识别端足类、l11碎屑食物知识均未变；l29只把英文into here改为into the trench，明确食物沿斜坡到海沟，不改变“是不是也吃碎屑”的问答。','中“是不是我们刚才看见的”回忆共同观察，英Do they eat those bits…直接问食物；不把猜测说成食谱结论，l29“也是/part”保留限定。'),
'l30':('凯原句未改，l17早已给泡沫杯压小演示。l31中文更明确说细胞适应并能正常工作，依然先回答气泡与水的差别，再补高压影响；凯没有提前说出这一答案。','“刚才那个泡沫杯……这个小家伙怎么……”是用先前演示比较当前动物；英Why doesn’t it shrink this little creature too?正问压小这件事，l31接得住。'),
'l32':('凯原句未改；l33现在先解释板块是地球外层巨大岩石块，再讲太平洋板块下弯，能回答海沟形成问题且不要求凯预先知道plate。l34才返航，因此仍不把场标题当已见阳光。','“这么深的一条海沟，是怎么形成的/How did this trench get so deep?”是完成下潜后自然追问原因；凯没复述俯冲术语，林从普通词解释plate后回答。'),
'l35':('凯原句未改；l34返航和放配重未改，l36缩成“存好了/I’ve saved it.”直接确认保存，删除回去再看不影响凯明确表达的保存目的。','“帮我存一下吧，我还想再看看/Could you save that video…? I’d like to watch it again.”仍是给同行人可执行的请求，l36现在只答已保存，回应更直接。')
}

report = {k:copy.deepcopy(old[k]) for k in ('review_version','worker_id','improv_worker_id','runtime','character','independent','review_materials','rewrite_first','blind_evidence','source_version_boundaries','dictionary_mcp','actual_audio_listening')}
report.update({'status':'complete','verdict':'pass','input_sha256':expected,'scope':'局部复核；15行索引继承原有效盲写，不重跑盲写或冒称对新稿重新盲写。当前只读取双稿及本人kai_clean_report.json；未读他人报告、研究或创作稿。','predecessor_report':{'file':'kai_clean_report.json','sha256':old_sha,'input_sha256':old['input_sha256']},'limitations':old['limitations'],'blocking_issues':[],'rows':[]})
report['source_version_boundaries'].append({'phase':'recheck1_after_reveal','input_sha256':expected,'state':'已揭稿后的本人局部复核，继承原15句冻结第一反应；新措辞不回填进旧盲写。仅凯l07中文、l13英文措辞改变，其余本角色句逐字核对未变；对手变动另行核对。'})
changes = []
for src in old['rows']:
    row = copy.deepcopy(src)
    key = row['id']
    row['reason'],row['spoken_reason'] = comments[key]
    row['inherited_blind_row'] = {'report':'kai_clean_report.json','id':key,'unchanged_fields':['heard_or_seen','intent','natural_zh','natural_en']}
    for name, script in scripts.items():
        pos = next(i for i,(k,w,t) in enumerate(script) if k == key)
        now = script[pos][2]
        if now != src['original'][name]:
            changes.append({'id':key,'language':name,'previous':src['original'][name],'current':now})
        row['original'][name] = now
        row['adjacent_opponent_turns'][name] = {'previous':next(({'id':k,'text':t} for k,w,t in reversed(script[:pos]) if w in ('林','Lin')),None),'next':next(({'id':k,'text':t} for k,w,t in script[pos+1:] if w in ('林','Lin')),None)}
    if key == 'l07':
        row['talkstyle']['D4']['reason'] = '中文首次明说“这条鱼”，后文“它”同句有锚点；英文同句明说fish。亮点仍需画面对应，实际画面未核。'
    if key == 'l13':
        row['talkstyle']['D1']['reason'] = '等猎物/waiting for prey是明确行为猜测；英文hanging there描述水中悬停，不赋予动物人的情感，词典义未由MCP验证。'
        row['talkstyle']['D3']['reason'] = '中触手、猎物与英文hanging/waiting都是当前水母姿态的普通说法，英文不再长串嵌入触手说明。'
        row['talkstyle']['D5']['reason'] = '英文hanging there like that给猜测所据姿态，waiting for prey给所问用途，二者不重复；中文姿态也有依据功能。'
    if key == 'l35':
        row['talkstyle']['D4']['reason'] = '录像/video及刚才的小动物有明确前文锚点，l36“I’ve saved it”直接承接录像。'
    report['rows'].append(row)
assert [(x['id'],x['language']) for x in changes] == [('l07','script.md'),('l13','script.en.md')]
report['own_line_changes'] = changes
for row in report['rows']:
    assert all(row.get(k) for k in ('id','heard_or_seen','intent','natural_zh','natural_en','reason','spoken_reason'))
    assert len(row['talkstyle']) == 6
assert len(report['rows']) == 15
assert {r['id'] for r in report['rows']} == {k for k,w,t in scripts['script.md'] if w == '凯'}
assert sha(OLD) == old_sha
assert {n:sha(BASE/n) for n in expected} == expected
OUT.write_text(json.dumps(report,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
print(json.dumps({'report':str(OUT),'sha256':sha(OUT),'rows':len(report['rows']),'verdict':report['verdict'],'own_line_changes':[(x['id'],x['language']) for x in changes],'old_report_unchanged':sha(OLD)==old_sha,'input_sha256':expected},ensure_ascii=False,indent=2))
