from pathlib import Path
import hashlib
import json
import re

BASE = Path('edu_videos/tansuo/t31_challenger_deep')
WORK = BASE / '_internal/reviews/visual2_roles/kai_clean'
TARGET = WORK.parent / 'kai_clean_report.json'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
expected = {'script.md': '296ce930a2f91242dfd6cafe47be7a000286d521b2da119c1906463a9c483d29', 'script.en.md': 'bc87172c1b2fc820a97560f5a57492391a6f8519a0edd502ebd4acd39cdd26f3'}
assert {n: sha(BASE / n) for n in expected} == expected
frozen = WORK / 'blind_all15.frozen.jsonl'
assert sha(frozen) == '25decfc95c6c068197b9be2ced4c6168ea80a7cde8ddc8d5931691c3b47f9387'
rows = [json.loads(s) for s in frozen.read_text(encoding='utf-8').splitlines()]
rx = re.compile(r'^- (l\d+):\s*\[([^]]+)\]\s*(.+)$', re.M)
scripts = {n: rx.findall((BASE / n).read_text(encoding='utf-8-sig')) for n in expected}

# 对照意见在完整盲写文件冻结之后写入；不覆盖任何盲写行。
notes = {
 'l01': {
  'reason': '原句从看不见海底提出定位问题；l02随即介绍声呐，答到了“怎么知道”。我的盲写只问目的地，因为首包没有实际海面画面；揭稿后原句提供了更明确的眼前困惑，不是未来知识。',
  'spoken_reason': '中“从这里根本看不见”给出提问缘由，后半直接问方法；英先说看不见，再问How do we know，两个短意群像人在船上开口，不背声呐知识。',
  'd': ['“怎么知道/How do we know”字面就是索取定位方法，无暗示。','“看不见”与“怎么知道”是因果提问，无对仗装饰。','未用声呐等尚未介绍的术语。','“最深的地方/the deepest part”以海底为显式范围，不是陆地最低点。','两分句各有观察与问题信息，未同义重复。','先看不见，再问如何知道，l02随后回答。']},
 'l04': {
  'reason': 'l03已交代目的地和深度，原句直接接受去看；不必像我的盲写再问尺度。下一个对手话轮l06已属下潜后的光线问答，接受出发能接上场景推进。',
  'spoken_reason': '“那就下去看看/Let’s go down and have a look”是听完目的地后对同行人的提议，不替观众总结勇气，也没空喊口号；短是因为此处事情已经说清。',
  'd': ['“下去看看/go down and have a look”直接提出行动。','没有为抖梗追加整齐表态。','日常行动词，不引入新术语。','“下去/down”承接l03十点九公里海底目的地。','一句接受即可，无重复深度数字。','先听目的地，后建议出发，顺序清楚。']},
 'l05': {
  'reason': '进入黑暗后问阳光深度，l06正面回答两百米与一千米；和我盲写同属观察变暗后寻因。问句不提前使用l06的分层数字。',
  'spoken_reason': '中“外面越来越暗了”后接具体疑问，英It’s getting darker后问How far down，像正在下潜的人把眼前变化问出来；没有先说学术分区名。',
  'd': ['阳光“照到多深/reach”按实际光线范围发问，无拟人。','一项观察接一项问题，无排比。','不用透光带等未讲术语。','“外面/out there”与舱内所在位置形成明确边界。','变暗观察解释了为什么现在问，不是冗余铺垫。','先变暗，后问深度，l06回答。']},
 'l07': {
  'reason': '前句l06讲太阳光减弱，原句转向看见的鱼腹亮点，l08回答是鱼自己发光。我的盲包没有鱼的动作描述，所以盲写问灯；这份差异不能当作原句不自然，也不能冒称我实际看到了鱼。仅就双稿，观察性问题和对手回答吻合。',
  'spoken_reason': '“那些亮点，是它自己在发光吗”把陌生现象问给林；英破折号只是指出亮点后接问句，实际说话可顺势停一拍，不是念术语或预知发光器。',
  'd': ['“自己在发光/coming from the fish itself”直问光的来源。','指出部位再提问，不做文人对仗。','“亮点/little lights”用可见特征，未抢说发光器。','中文“它”需画面里有当前鱼这一锚点；英明说fish。双稿l08紧接灯笼鱼，文字指向明确；实画锚点尚未核验。','“自己”区分自身光和照射反光，保留有信息。','先指腹部亮点，再问来源，l08答“对”。']},
 'l10': {
  'reason': 'l09解释鱼腹光，凯注意另一个运动现象，l11再为白点命名海雪。我的盲写原本继续确认鱼的用途；揭稿后转向眼前新现象也合理，原句不提前知道碎屑或食物来源。',
  'spoken_reason': '中“那些一直往下飘的小白点”是能当场指出的形状与运动；英white bits drifting down through the light同样把观察讲清，简单问What而非背答案。',
  'd': ['“小白点/white bits”字面描述物体外观，不把真实雪借来作修辞。','颜色与下飘共同定位，不为整齐堆词。','不知道名称就用白点，未说marine snow。','“那些/those”由往下飘、灯光中的白点限定；需后续镜头提供对应锚点。','“一直”承载持续运动信息，不是多余副词堆叠。','先指出新见现象，l11随后解释组成。']},
 'l13': {
  'reason': 'l12先给水母调查记录，凯据静止与伸触手提出等猎物的猜测，l14用“可能”回答，不把行为定论说在凯嘴里。最终l14删去没拍到捕食的尾句，不改变凯的疑问性质。',
  'spoken_reason': '原句比我的“在等什么”多一个可理解的猜测，但仍以“吗/waiting for prey?”向林求证；触手和猎物是日常可理解词，不是突然背捕食机制。',
  'd': ['“等猎物/waiting for prey”对动物行为提出真实猜测，没有拟人感情。','“伸着触手停在那里”是姿态与位置，不是装饰排比。','触手/tentacles与猎物/prey在水母语境可理解，无长嵌套。','“它/it”直接承接l12这只水母。','停留姿态是猜测的依据，并非把“等待”重复两遍。','先看姿态，再猜用途，林再限定“可能”。']},
 'l16': {
  'reason': '原句比较外部水压与自己舱内感觉，l17解释舱压和壳。我的盲写问更深动物，因包中没有当前体感任务；揭稿后原句的困惑具体且可对答。水越深水压越大的普通认识不等于提前掌握l17的舱壳机制；凯并没有说出泡沫杯实验。l15最终只说继续下潜，不再依赖已经展示路线地图，也能接此问。',
  'spoken_reason': '中“可舱里感觉没什么变化”把自己不明白的反差说给林；英How come单独收尾很口语。问的是为什么自己没感觉，不是替林念压力适应结论。',
  'd': ['外压增大、舱内感觉不变都是直接陈述和疑问，无隐喻。','内外比较承载实际困惑，不是只为句式对称。','“水压/pressure”是本次下潜的普通物理词，没有引入细胞机制。','“舱里/in here”与“外面/outside”分别给明示锚点。','保留内外反差才能成立“为什么”，无同义并列。','先提出反差，后问原因，l17回答。']},
 'l19': {
  'reason': 'l18已明说另一处约八千米发现鱼；凯联想到自己十点九公里的目的地，问能否更深，l20用“尚未确认”回应。我的盲写问身体抗压也是可能方向，但原句问活动深度更直接服务当前目的地，不是已经知道最深处无鱼。',
  'spoken_reason': '“那这些鱼能游到……吗/Can these fish go all the way down”是看完鱼后顺口追问范围，英文where we’re headed帮助对方锁定地点，不强行背发现纪录。',
  'd': ['“能游到/can go”直问到达能力，无暗示。','未把鱼与人的勇气作对仗。','不说尚未学的生理深度极限术语。','“我们要去的最深处/where we’re headed”用既定挑战者深渊消歧。','地点重复以关系从句澄清去处，有实际信息。','先给八千米鱼记录，后问更深目的地，l20再限定证据。']},
 'l21': {
  'reason': 'l20答应到了找动物，凯先看见海底呼叫林，l22确认到达。我的盲写问到没到，原句则以可见海底发出呼叫；这是实际视觉需实现的观察性句，不是替林提前报测量值。',
  'spoken_reason': '中“林，看，海底！”和英Lin, look! There’s the bottom!都像人在期待已久后让同伴一起看，不添加“世界最深”知识总结或刻意抖梗。',
  'd': ['“看/look”字面要求同伴看海底。','感叹与呼名用于争取注意，不做装饰。','只说海底/bottom，无新术语。','具体目标“海底/the bottom”明说，镜头需配合可见底。','短呼叫即可传递发现，无重复确认。','先发现、呼叫，林随后确认到达和停艇。']},
 'l23': {
  'reason': 'l22为避免搅泥而停艇后，凯由灯光有限提出远处地形测量问题，l24答用声呐。声呐在l02早已介绍过；这里凯只问能不能测，不会未学先知。我的盲写找动物是另一合理方向，不构成拒绝原句的理由。',
  'spoken_reason': '中先说“一小块”再问远处，英beyond them too承接lights范围；是人在视野受限时要求办法，不是在镜头外念地图功能。',
  'd': ['“测出来/map the shape”直接问测量范围，不是把海底拟人。','近与远用于真实视野差异，没有为整齐造句。','“海底形状/shape of the seabed”用已知地形概念，无新缩写。','“远处/beyond them”明确指灯光照明范围之外。','“灯只能照到”说明问题的缘由，删掉会弱化当下动机。','由当前光照限制提出问题，l24解释测量过程。']},
 'l25': {
  'reason': 'l24说明地图后，凯注意到一个尚未识别的活动小点，l26说看见并拉近，l27才命名。原句没有提前知道端足类；我的盲写继续问地图用途也可能，但发现新运动是自然的注意切换。',
  'spoken_reason': '“有个小东西在动，你看见了吗/There’s something tiny moving… Do you see it?”对同行人发出共同观察邀请，没把未知小东西说成专业类别。',
  'd': ['“小东西/something tiny”直接称尚未辨认的生物，不作比喻。','观察加确认是实际交互，不是同义反复。','未用端足类/amphipod。','“那里/over there”需要同一活动目标；l26回应与拉近在双稿中明确承接，实际镜头尚未审。','“你看见了吗”请求对手确认，不能按冗余删除。','先看见，后共同确认和放大，最后命名。']},
 'l28': {
  'reason': 'l11已经把下沉碎屑解释为部分深海动物食物；l27刚认出端足类，凯问它们是否也吃先前看过的碎屑，l29答“也是”并补充并非全部沉底。原句以疑问表达联想，没有先知道端足类食谱。',
  'spoken_reason': '中“是不是我们刚才看见的”把提问连到自己的经历；英Do they eat those bits…是简单食物问题，与我盲写的海雪联想相同，避免了突然说专业营养来源。',
  'd': ['“吃/eat”与“碎屑/bits”按实际食物问，无修辞。','没有借食物问题排比总结生命。','使用已看过碎屑，不强迫说新学分类名。','“它们/they”指l27端足类，“那些”由下沉与刚才所见限定。','保留过去看到的运动特征有助共同回忆，不重复l29答案。','先认动物，再用已有食物知识提问，林补限定。']},
 'l30': {
  'reason': '泡沫杯在l17已经明确演示被压小，端足类在l27已经认出，所以凯有两个实际已知对象可比较。先问食物、再问为什么动物没像杯子一样压小，并非答非所问；l31直接说明气泡与水、细胞适应。不能把l31后来的答案当成凯此刻已知。',
  'spoken_reason': '“刚才那个泡沫杯……这个小家伙怎么……”是由旧演示提出眼前疑问；英The pressure shrank that foam cup后接Why doesn’t it shrink…把疑问说得很直，未替林念细胞。',
  'd': ['杯被压小、动物没有同样变小是实际比较；“小家伙/little creature”作当前动物称呼，不承载活比喻。','两对象比较是提问所需，不为美感对仗。','泡沫杯是l17已介绍对象，不用可压缩性等术语。','“刚才那个/that”锚定杯演示，“这个/this”锚定当前端足类；英it指上一句pressure，宾语this creature明示。','两对象都需说出才说明矛盾，非同义重复。','先回忆已演示杯，再问当前动物，l31解释差异。']},
 'l32': {
  'reason': '凯已到十点九公里海底并问过小动物，现回到海沟本身追问形成原因，l33用板块剖面回答。我的盲写误把场标题“回到阳光里”当作眼前已上浮；正式原句并不作这个假设，且l34才开始返航，原句更符合真正对话顺序。',
  'spoken_reason': '“这么深的一条海沟，是怎么形成的/How did this trench get so deep?”像人在到过深处后想问成因，英一句短问也自然；没有提前说板块俯冲或替观众念结论。',
  'd': ['“怎么形成/How did…get so deep”字面索取成因。','没有抒情升华或形容词排比。','只用已知海沟/trench，不抢说板块。','“这么深/so deep”锚定l03数字及已到海底经历，不指另一海沟。','一句成因问题，无客套或专业限定堆叠。','先完成下潜体验，再问成因，l33回答后l34返航。']},
 'l35': {
  'reason': 'l34宣布返航，凯想继续看刚才端足类录像，向林提出保存请求；l36明确已存并约回去看。我的盲写只想再看一眼，原句更具体地给林可执行的事，不凭空赋予凯保存装置知识。',
  'spoken_reason': '中“帮我存一下吧，我还想再看看”是带理由的实际请求；英Could you save…? I’d like to watch it again语气自然，不写宏大的感悟，也没有为结尾硬造金句。',
  'd': ['“帮我存/save”字面请求保存视频，没有委婉暗示别的意图；礼貌问式仍明确请求。','未用对仗或口号收尾。','“录像/video”日常词，不引入硬件操作细节。','“刚才那只/the little creature”指刚看过的端足类，l36的Saved it承接录像。','“还想再看看”说明保存目的，非重复“存一下”。','返航引出保存请求，林随后确认完成。']},
}

for row in rows:
    key = row['id']
    note = notes[key]
    row.update({k: note[k] for k in ('reason', 'spoken_reason')})
    row['verdict'] = 'pass'
    row['language_verdicts'] = {'zh': 'pass', 'en': 'pass'}
    row['talkstyle'] = {f'D{i}': {'verdict': 'pass', 'reason': t} for i, t in enumerate(note['d'], 1)}
    row['original'] = {}
    row['adjacent_opponent_turns'] = {}
    for name, script in scripts.items():
        pos = next(i for i, line in enumerate(script) if line[0] == key)
        row['original'][name] = script[pos][2]
        prev = next(({'id': k, 'text': t} for k, who, t in reversed(script[:pos]) if who in ('林', 'Lin')), None)
        after = next(({'id': k, 'text': t} for k, who, t in script[pos + 1:] if who in ('林', 'Lin')), None)
        row['adjacent_opponent_turns'][name] = {'previous': prev, 'next': after}

report = {
 'review_version': 2,
 'worker_id': '/root/v2_role_kai_clean',
 'improv_worker_id': 'v2_kai_writer',
 'runtime': 'codex',
 'character': '凯',
 'independent': True,
 'review_materials': ['script.md', 'script.en.md'],
 'rewrite_first': True,
 'status': 'complete',
 'verdict': 'pass',
 'input_sha256': expected,
 'method': '独立上下文只代入凯；按播放顺序逐次取屏蔽本角色全部措辞的过去对话包，每句先落盘第一人称heard_or_seen/intent/natural_zh/en，15句冻结SHA后才首次揭双稿和校验器。未读旧审稿报告，未读研究稿，未联网、未调用收费服务、未再委派，未修改主稿。',
 'blind_evidence': {'file': 'kai_clean/blind_all15.frozen.jsonl', 'sha256': sha(frozen), 'first_seven_file': 'kai_clean/blind_first7.frozen.jsonl', 'first_seven_sha256': sha(WORK / 'blind_first7.frozen.jsonl'), 'natural_fields_are_frozen_blind_improvisation': True},
 'source_version_boundaries': [
  {'ids': ['l01','l04','l05','l07','l10','l13','l16'], 'state': '原稿未冻结阶段逐次包；当时未读取文件指纹，不补造当时SHA。揭稿后核对before_oral_fixes保留稿与包中已见过去林话轮。', 'retained_original_sha256': {'script.md': '26b0c3a153a53bc1b3978b8518e67fa51ab9e90ea094668462eac6ff650a2e5d', 'script.en.md': '480c19425734a169384e2b05f8424f7302311ef0198176aa9270ecb75aabe5e9'}},
  {'ids': ['l19','l21','l23','l25','l28','l30'], 'state': '主代理第一次通知冻结后逐次包。', 'notified_sha256': {'script.md':'b89c67c4ce140b8cd2664aea821f50eb9f9e7aac0fd9ea518fe46544024297ff', 'script.en.md':'5bca752c095e793a2341f13d103870ae6c8b6fbfdb0c970e1d2dd1dbb02774ca'}},
  {'ids':['l32','l35'], 'state':'l32包发现l14尾句删除、英文l02指代微调，立即通知主代理；收到最终冻结通知后完成余句。最终揭稿SHA与通知一致。', 'input_sha256':expected}
 ],
 'post_reveal_local_recheck': [
  {'opponent_id':'l02','affected_role_ids':['l04','l05','l07','l10','l13','l16','l23'], 'result':'最终中文明确声波完整往返计时、英文明确map来自旧调查；不改变凯已知有声呐地图、不知道水下画面外信息的边界。l23仍只是问能否测远处。'},
  {'opponent_id':'l12','affected_role_ids':['l13','l16'], 'result':'改成明确旧调查记录并拆句；仍先介绍水母、地点与深度，l13观察姿态并提问成立。'},
  {'opponent_id':'l14','affected_role_ids':['l16','l19','l21','l23','l25','l28','l30','l32','l35'], 'result':'删除未核验的没拍到捕食尾句；凯后面没有任何一句依赖这项否定观察，最终逐句自然度判断不受影响。盲写l16的heard保留当时实际听到的旧句，不回写成最终稿。'},
  {'opponent_id':'l15','affected_role_ids':['l16'], 'result':'不再说已回到航线上，改为另处旧记录后接着往下；凯的压力体感问题不需地图位置，顺接成立。'},
  {'opponent_id':'l18','affected_role_ids':['l19'], 'result':'最终明确研究者当时用诱饵装置拍鱼，不要求当前画面显示装置；l19只由已给八千米鱼记录问更深目的地，不依赖装置可见性。'}
 ],
 'limitations': [
  '这是中英文字代入与逐句说出口推演，非真实朗读、非音频听审；不替代母语、事实、配音、画面与成片审查。',
  '盲包无具体镜头动作，因此l07/l10/l21/l25等观察性台词的自然度按双稿给出的指向和对手承接判断；未宣称已核验实际画面。',
  '盲写中的natural字段是未见原句时的真实第一反应，不是逐句修稿建议；与正式稿差异不自动构成fail。场标题不等于当前画面，尤其l32盲写误推已见阳光，揭稿后已明确修正判断依据。',
  '当前工具目录无lookup_dictionary；字典MCP未验证。D1判断只属当前语言判断，没有冒称字典查询通过。'
 ],
 'dictionary_mcp': {'available':False, 'status':'未验证', 'tool_search':'ALL_TOOLS中查lookup_dictionary无匹配；未联网补查'},
 'actual_audio_listening':False,
 'blocking_issues':[],
 'rows':rows
}
TARGET.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
assert len(rows) == 15
assert {r['id'] for r in rows} == {k for k,w,t in scripts['script.md'] if w == '凯'}
assert report['improv_worker_id'] != report['worker_id']
assert {n:sha(BASE/n) for n in expected} == expected
for row in rows:
    assert all(row.get(k) for k in ('id','heard_or_seen','intent','natural_zh','natural_en','reason','spoken_reason','verdict'))
    assert len(row['talkstyle']) == 6
print(json.dumps({'report':str(TARGET),'sha256':sha(TARGET),'rows':len(rows),'verdict':report['verdict'],'input_sha256':expected,'dictionary':'未验证','actual_audio_listening':False}, ensure_ascii=False, indent=2))
