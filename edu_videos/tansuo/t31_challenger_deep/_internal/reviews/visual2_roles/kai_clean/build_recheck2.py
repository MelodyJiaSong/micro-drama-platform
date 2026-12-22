from pathlib import Path
import copy, hashlib, json, re

B=Path('edu_videos/tansuo/t31_challenger_deep'); D=B/'_internal/reviews/visual2_roles'
oldp=D/'kai_recheck1.json'; out=D/'kai_recheck2.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
oldsha=sha(oldp); old=json.loads(oldp.read_text(encoding='utf-8'))
fp={'script.md':'67f7826d67faaf6d2428caa336aa3b3aa3e88ab55ebf00522291d9d34580c331','script.en.md':'0792148c3ca8cc961c646edd250cdffb1333ae4a3a1b7f60846bb747a5edfc4c'}
assert {n:sha(B/n) for n in fp}==fp
rx=re.compile(r'^- (l\d+):\s*\[([^]]+)\]\s*(.+)$',re.M)
scripts={n:rx.findall((B/n).read_text(encoding='utf-8-sig')) for n in fp}
report=copy.deepcopy(old)
report['input_sha256']=fp
report['predecessor_report']={'file':'kai_recheck1.json','sha256':oldsha,'input_sha256':old['input_sha256']}
report['scope']='R2局部复核；只看当前双稿与本人kai_recheck1.json，逐字比对确认凯15句中英均未改。继承原冻结盲写与既有限制，非重新盲写、非实际听审；未读他人报告或创作研究材料，未改主稿、收费或再委派。'
report['source_version_boundaries'].append({'phase':'recheck2_after_reveal','input_sha256':fp,'state':'当前双稿15句凯台词逐字与kai_recheck1 original字段比对，全部相同。林改动的相邻接话重新按凯处境局部复核，旧盲写heard/intent/natural字段保持历史原样。'})
report['own_line_changes']=[]
updates={
'l13':('l12现在先说按过去影像还原，再拆开地点与深度，明确不是本次现场水母。凯仍可看所示水母的姿态，猜测是否等猎物；l14以“可能/It could be”接住，未将猜测变事实。','中“伸着触手停在那里”问“是在等猎物吗”，英Is it hanging there like that, waiting for prey?都从所示姿态发问；林先说明复原来源也不妨碍观察性提问。hanging的词典义仍未经MCP验证。'),
'l16':('l15想看看更深动物未改，凯由下潜体感提问；l17英文把四面水压与气泡压小拆成两句，但仍先回答舱压为何不变，再演示泡沫杯，凯没有抢说实验或细胞信息。','中外面水压大而舱里没变化、英How come都直接表达当下反差；林先解答舱内感觉，后引出演示，拆句不改变问答对象。'),
'l19':('l18先接更大水压仍有鱼生活，明确狮子鱼是另一处调查的复原，并把马里亚纳另一地点、八千米深度、诱饵相机拆开。凯有了八千米鱼记录才问能否到既定最深目的地；l20中文改成尚无确定鱼类发现，仍属证据状态，没让凯提前知道答案。','“那这些鱼能游到……吗/Can these fish go all the way down…”在八千米鱼资料后自然追问分布范围；地点与深度拆句让“这些鱼”和“我们要去的最深处”各有清楚前文锚点。'),
'l21':('l20中文现说最深处至今无确定鱼类发现，仍紧接那里有别的小动物、到了找找看。凯发现海底后呼叫林，l22确认并停艇，未把尚未确认见鱼听成所有动物不存在。','“林，看，海底！/Lin, look! There’s the bottom!”仍只叫同伴看新到的海底，不重复鱼类证据结论；需实际镜头落实可见海底，本次只审文字承接。'),
'l23':('凯从灯只能照一小块问远处形状；l24仍答声呐补区域地图，英文把加速说明拆为This part is sped up，再说逐条扫描，清楚回答测量方式，不要求凯知道新方法。','先讲眼前光照有限再问测量，中文“远处”与英文beyond them指灯照范围外；林新短句仍在解释同一测量过程，语流能接上。'),
'l25':('l24英文加速演示与逐条扫描拆句，未改变凯随后看见小东西在动的顺序；l26仍说看见、拉近并停艇。凯未将小东西提前命名，也未把模拟加速误当实际瞬时测完。','“那里有个小东西在动，你看见了吗/There’s something tiny moving over there. Do you see it?”是向同伴索取共同确认，l26直接回应；新测量说明不与这一观察冲突。'),
'l28':('l11碎屑食物背景与l27端足类识别未改。l29英文现直说they eat some of that debris，中文仍说“也是”；两种语言都确认这是部分食物，不把所有碎屑或唯一来源说死，能接凯的食物联想。','中“是不是我们刚才看见的”与英Do they eat those bits…都把已看过的下沉碎屑拿来求证；林新的they指刚认出的端足类，that debris接凯的bits，指代顺畅。'),
'l30':('l17已展示泡沫杯压小，l27已指出端足类，凯原问只比较为何动物没有像泡沫杯一样压小。l31中文先说明气泡与水的压缩差别，再说水多仍不足以活在高压处、细胞也受影响；英文保留细胞适应。两版都回答形变差异并保留高压影响，凯未提前掌握这些解释。','中“刚才那个泡沫杯……这个小家伙怎么……”及英Why doesn’t it shrink this little creature too?均有已见两对象作依据。l31的水多不足以保证生存是对回答范围的明确限定，不使凯的具体形变疑问失去回应。'),
'l32':('l31中文现在明确水多不能充分说明在深海生存，高压也影响细胞；凯下一句问海沟形成，未把上一答复总结成“水多就能抗高压”。l33仍先介绍板块再答成因，l34才返航，凯无须先知道plate或已经见阳光。','“这么深的一条海沟，是怎么形成的/How did this trench get so deep?”在观察完小动物后转向所在海沟成因，属新的具体问题；不以大段感想打断林的限定，也不复述其细胞知识。')
}
for r in report['rows']:
    key=r['id']
    r['inherited_blind_row']={'report':'kai_clean_report.json','id':key,'unchanged_fields':['heard_or_seen','intent','natural_zh','natural_en'],'immediate_recheck':'kai_recheck1.json'}
    if key in updates:r['reason'],r['spoken_reason']=updates[key]
    for n,lines in scripts.items():
        i=next(i for i,(k,w,t) in enumerate(lines) if k==key)
        assert r['original'][n]==lines[i][2],(key,n)
        r['adjacent_opponent_turns'][n]={'previous':next(({'id':k,'text':t} for k,w,t in reversed(lines[:i]) if w in ('林','Lin')),None),'next':next(({'id':k,'text':t} for k,w,t in lines[i+1:] if w in ('林','Lin')),None)}
    if key=='l30':r['talkstyle']['D6']['reason']='先回忆已演示泡沫杯，再问当前动物为何没同样压小；l31先解形变，再限定高压仍影响细胞，回答顺序清楚。'
    assert all(r.get(f) for f in ('id','heard_or_seen','intent','natural_zh','natural_en','reason','spoken_reason','verdict'))
assert len(report['rows'])==15
assert {r['id'] for r in report['rows']}=={k for k,w,t in scripts['script.md'] if w=='凯'}
assert sha(oldp)==oldsha
assert {n:sha(B/n) for n in fp}==fp
out.write_text(json.dumps(report,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
print(json.dumps({'report':str(out),'sha256':sha(out),'rows':15,'own_line_changes':[],'verdict':report['verdict'],'prior_report_unchanged':sha(oldp)==oldsha,'input_sha256':fp},ensure_ascii=False,indent=2))
