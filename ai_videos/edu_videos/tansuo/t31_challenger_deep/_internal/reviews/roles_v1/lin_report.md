---
worker_id: lin_final_review
stage: dialogue_review
role: validator
status: complete
blockers: [unresolved_dialogue_findings]
confidence: high
---

# 林｜最终双语口语审

结论：审稿完成，脚本未通过本角色口语审。19句全覆盖，10句pass，9句fail。fail：l08、l12、l17、l18、l20、l27、l29、l31、l35；l35的D4为flag，句级按未解决问题记fail。

## 材料与能力边界

仅代入林，19句双语逐句全覆盖；先看lin_blind.json并先开口，后揭开当前双语script对照。不读README、研究、节拍、上下文意图卡、即兴稿或他人审稿；未调用付费服务，未修改script，未委派。

l13/l18/l23/l27等连续林回应在盲材料中没有动作或新画面信息，先开口只延续本人当时可知内容。揭开后对原稿实际新增画面另判动机，不因与盲写内容不同直接判错。

未做；当前工具无 lookup_dictionary / zh-dict MCP。D1仅作人工文本语境判断，未冒称词典验证。

- 文字代入与口语判断不是实际录音朗读、母语实听、外部科学查证、画面验收或成片审查。
- 自然替代不受旧句长和镜长限制。部分建议含解释性新增事实，须由事实审确认；未把建议当作已采用的脚本或已通过复核。
- 未进行经验读回：独立审稿材料边界明确禁止额外历史背景。
- 本报告status complete表示审稿完成，不表示脚本通过；9句fail与D4 flag均未代签放行。

## 编码修复记录

首次先开口写入在读script之前完成，但PowerShell管道把中文及弯引号编码成问号。发现后严格逐字恢复首次工具调用内已生成的原始先开口文本，没有按原稿重写先开口；原调用与修复说明留于审计。

## 输入SHA-256

- script.md: `a254262adc0f189fdeeb61f4768d6640c0233efc20089d38317994dc1bbe23d4`
- script.en.md: `2232132960eaf0df332a3c0b717a9592f668cafabf6f2802029fc7e55e251294`

D1字面直达、D2拒绝装饰、D3避免晦涩、D4避免歧义、D5简明、D6有序。下表每个维度分中文/英文；pass仅为本次文字判断。字典未连接，疑似词义不伪称验证。

## l02 / pass / zh:pass en:pass

**我刚听见/看见**: 我听见凯问这片海下面是不是我们要去的最深处。

**我要对凯做什么**: 我要确认地点，让他知道我们要往哪儿去。

**原句中文**: 是，我们要去马里亚纳海沟的挑战者深渊。那是海洋已知最深的地方。

**原句英文**: Yes. We're heading to Challenger Deep, in the Mariana Trench. It's the deepest known part of the ocean.

**揭开前先开口中文**: 对，就在下面。我们要去的是马里亚纳海沟里的挑战者深渊。

**揭开前先开口英文**: Yes, right below us. We’re heading for Challenger Deep, in the Mariana Trench.

**意图与接话判断**: 我是在回答凯的位置确认。他已经说到“最深处”，所以我给出目的地名字，再说明“已知最深”，是在把他的指向说清，并非突然背一个无关结论。

**具体口语、句长与节奏**: 中文“是，我们要去……”可以直接接他的疑问；后一句短，补的是地点身份。英文 Yes 后接目的地和 in the Mariana Trench，口头停顿清楚。两个专名挨在一起但马上有最深处解释，正常介绍长度可说完。我的先开口少了“已知”限定，原句保留它更稳；不因与我的措辞不同判错。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l04 / pass / zh:pass en:pass

**我刚听见/看见**: 我听见凯问还要下去多深。

**我要对凯做什么**: 我要直接给他深度，让他有个距离概念。

**原句中文**: 大约十点九公里。我们下去的时候，窗外会一点点变暗。

**原句英文**: About ten point nine kilometers. We'll see the light fade as we go down.

**揭开前先开口中文**: 差不多十一公里。到海底还得往下走很久。

**揭开前先开口英文**: Almost eleven kilometres. We’ve still got a long way to go.

**意图与接话判断**: 凯问距离，我先报深度，再让他注意下潜过程中将出现的光线变化。我有理由作为带他下潜的人预告下一步。

**具体口语、句长与节奏**: “大约十点九公里”是读深度的正常说法；中文后句“窗外会一点点变暗”有眼前参照。英文 About ten point nine kilometers 直接答问，We’ll see the light fade 很好说。第二句是观察提示，不是换句话重复数字；长度不需要再压。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l06 / pass / zh:pass en:pass

**我刚听见/看见**: 我听见凯说窗外变暗，问阳光能照多深。

**我要对凯做什么**: 我要解释颜色变暗和阳光逐渐消失的关系。

**原句中文**: 大约两百米以下，阳光就已经很弱了。再往下还会更暗。

**原句英文**: Below about two hundred meters, there's very little sunlight left. It keeps getting darker from here.

**揭开前先开口中文**: 越往下，阳光就越弱。过了一千米左右，就基本看不到太阳光了。

**揭开前先开口英文**: Sunlight gets weaker as we go down. By about a thousand metres, there’s practically none left.

**意图与接话判断**: 我接的是凯刚发现的变暗，先说两百米以下已经很弱，再陪他继续往下看。它没有在此完整回答阳光最终消失的深度，但在连续下潜对话中，这个分步回答成立，后面凯还会追问。

**具体口语、句长与节奏**: 中文两短句是常见讲解节奏，“再往下还会更暗”贴着他的视线。英文 there’s very little sunlight left 和 It keeps getting darker 都是自然口语。原句比我先开口更侧重眼下过程，这不是口语缺陷；若单独截出作完整知识问答则信息不够，此处不以此判措辞失败。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l08 / fail / zh:fail en:pass

**我刚听见/看见**: 我听见凯问鱼肚子上的亮点是不是鱼自己发光。

**我要对凯做什么**: 我要接住他的发现，解释鱼的光从哪儿来。

**原句中文**: 是它自己发的光。灯笼鱼腹部有发光器，能让从下方看的天敌更难发现它。

**原句英文**: Yes, the fish makes that light itself. Lanternfish have light-producing organs on their bellies. The light can make them harder for predators to spot from below.

**揭开前先开口中文**: 对，那是它身上的发光器。这里阳光很弱，有些鱼就会自己发光。

**揭开前先开口英文**: Yes. It has light organs on its body. There isn’t much sunlight here, but some fish make their own light.

**意图与接话判断**: 我先确认亮点是鱼发出的，然后解释这些亮点有什么用，这个意图成立。问题在中文没有顺着“谁从哪里看、谁难发现谁”把动作讲清。

**具体口语、句长与节奏**: 中文“能让从下方看的天敌更难发现它”把“从下方看”塞进“天敌”的修饰语，读到“更难发现”才补回动作关系，像事先压成一条的说明。可以自然分开说，不必维持原句长度。英文先 yes，再 light-producing organs，再 predators to spot from below，三次呼吸可顺着讲，虽稍长仍有新信息，不因长度判失败。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | fail/pass | pass/pass | pass/pass | fail/pass |

**自然替代中文**: 对，是它自己发的光。灯笼鱼肚子上有发光器。从下面往上看，天敌就不容易发现它。

**自然替代英文**: Yes, the fish makes that light itself. Lanternfish have light-producing organs on their bellies. That light can make them harder for predators to spot from below.

## l10 / pass / zh:pass en:pass

**我刚听见/看见**: 我听见凯问是不是已经到阳光照不到的地方。

**我要对凯做什么**: 我要确认并说明接下来能看到什么。

**原句中文**: 这里已经在一千米以下，太阳光照不到了。那些颗粒是被我们的灯照亮的。

**原句英文**: We're below a thousand meters now. Sunlight doesn't reach this far. Those particles are lit by our lights.

**揭开前先开口中文**: 对，这里已经没有太阳光了。再往下，就得靠我们的灯来看了。

**揭开前先开口英文**: Yes, there’s no sunlight here now. We’ll need our lights to see as we go deeper.

**意图与接话判断**: 我先确认已经越过阳光范围，再把凯可能看成亮光的颗粒与艇灯联系起来。对着窗外共同观察时，我可以主动指出这些颗粒，不必每条说明都等他发问。

**具体口语、句长与节奏**: 中文“这里已经在一千米以下”有些说明口吻，但后面立即说“太阳光照不到了”，口头意思落地。英文三短句自然分组；Those particles 有明确可指的窗外对象，lit by our lights 不绕。没有为了顺口而需要删掉的限定，正常停顿就足够。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l12 / fail / zh:fail en:fail

**我刚听见/看见**: 我听见凯问外面水压上升、舱内为什么没感觉。

**我要对凯做什么**: 我要让他知道我们没有直接承受外面的压力。

**原句中文**: 外面的水压由耐压舱壳承受。到了最深处，水压会是海面大气压的一千多倍。

**原句英文**: The pressure hull takes the water pressure outside. At the bottom, that pressure will be over a thousand times atmospheric pressure at the surface.

**揭开前先开口中文**: 因为水压都由外面的耐压壳承受着。舱里的气压跟海面上差不多，所以我们感觉不到。

**揭开前先开口英文**: The pressure hull takes the force of the water. The air in here stays at about the same pressure as at the surface, so we don’t feel it.

**意图与接话判断**: 凯要知道我们为何没感觉。我先说壳承压，只给了保护结构，下一句却转去“一千多倍”，把真正的舱内气压解释留到他再问之后。我作为林此刻更想先让他理解里面为什么跟外面不一样。

**具体口语、句长与节奏**: 中文“外面的水压由耐压舱壳承受”是报告式被动句；英文 The pressure hull takes the water pressure outside 中 takes the water pressure 搭配生硬。两版后半都连续堆 pressure/气压比较，听起来在播知识，而没有答完眼前问题。长度本身不是问题，换成“壳承受外压—里面气压稳定—所以没感觉”即可更长也更自然。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | fail/fail |

**自然替代中文**: 外面的水压由舱壳承受，舱里的气压还跟海面上差不多，所以我们没什么感觉。到最深处，外面的水压会是海面大气压的一千多倍。

**自然替代英文**: The hull withstands the water pressure, but the air in here stays at about the same pressure as at the surface. That’s why we don’t feel the change. At the bottom, the pressure outside will be over a thousand times atmospheric pressure at the surface.

**建议边界**: 把l15已给出的舱内气压解释前移后，l15须重新接话，不能直接双份保留。

## l13 / pass / zh:pass en:pass

**我刚听见/看见**: 我刚给凯解释舱内气压不随外面上升，没有得到新的问题。

**我要对凯做什么**: 我要把解释落到眼前的舱体上，帮他找到承压结构。

**原句中文**: 我调个演示给你看。水从各个方向挤压这个泡沫杯，泡沫里的气泡被压小，杯子也就缩小了。

**原句英文**: Let me show you a simulation. Water presses on this foam cup from every direction. The tiny pockets of gas in the foam get compressed, so the cup shrinks.

**揭开前先开口中文**: 我们坐的这个舱，外面其实是个金属球。球形能把各个方向压过来的力分散开。

**揭开前先开口英文**: The cabin we’re sitting in is inside a metal sphere. That shape helps it withstand pressure from every direction.

**意图与接话判断**: 原稿在这里主动调出泡沫杯演示。我先开口时因遮蔽材料没有这个画面，只延续球壳说明；揭开以后，作为带看的林主动用演示把看不见的水压变成可观察变化，行动有理由。

**具体口语、句长与节奏**: 中文“我调个演示给你看”略省了“出来”，但操作屏幕时可以这样说，不能只因我更常说“调出”就判失败。之后按水挤压、气泡变小、杯缩小排序。英文 Let me show you a simulation 很自然，pockets of gas 随 foam cup 已有明确实物解释。三分句各有作用，正常停顿能说出。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l15 / pass / zh:pass en:pass

**我刚听见/看见**: 我听见凯确认是不是金属球壳承受水压。

**我要对凯做什么**: 我要确认他的理解，具体说清球壳在保护我们。

**原句中文**: 对，舱壳承受着内外的压力差，里面的空气还保持在接近海面的气压。

**原句英文**: Right. The hull withstands the difference in pressure, while the air inside stays close to surface pressure.

**揭开前先开口中文**: 对，就是它。外面再怎么压，里面也要保持我们能正常呼吸的气压。

**揭开前先开口英文**: Exactly. It has to keep the air inside at a pressure we can breathe, even as the water pressure outside rises.

**意图与接话判断**: 凯指着球壳确认，我先说“对”，再解释壳承受内外差异、舱内仍是接近海面的气压。这里我确实是在替他把刚才的结构和感觉连起来。

**具体口语、句长与节奏**: “内外的压力差”是本句在解释的术语，并未堆出另一个未解释概念；中文的“里面的空气还保持……”有日常对比。英文 Right 后的 withstands the difference in pressure 稍正式，但导师指着球壳讲结构时可说，while 子句补的是他关心的内部空气。句子不需卡短；若l12按建议前移解释，这句应重接而非维持当前重复。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l17 / fail / zh:fail en:pass

**我刚听见/看见**: 我听见凯问灯光里的白色小点是什么。

**我要对凯做什么**: 我要给这些颗粒一个可懂的解释。

**原句中文**: 这些叫海雪，是生物残体等碎屑往下沉形成的。深处有些动物会吃它们。

**原句英文**: That's marine snow: bits of dead organisms and other material sinking from above. Some animals down here feed on it.

**揭开前先开口中文**: 那些是从上面慢慢沉下来的碎屑，里面有死掉的生物，也有它们排出来的东西。这叫海洋雪。

**揭开前先开口英文**: They’re bits sinking down from above—dead organisms and waste, among other things. We call it marine snow.

**意图与接话判断**: 凯问眼前白点是什么，我要先让他把名词和碎屑对上，再说深处动物会吃。原稿的介绍顺序成立，中文选词却把眼前东西变成了定义条目。

**具体口语、句长与节奏**: 中文“是生物残体等碎屑往下沉形成的”里“残体等”是压缩的书面分类，“往下沉形成的”又绕一层；真人可以直接说碎屑里面有什么、它们正往下沉。英文 bits of dead organisms and other material 已用 bits 作实物解释，冒号可当口头停顿，后一句自然。长一点列清楚内容比短的“等”更可听。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | fail/pass | pass/pass | pass/pass | pass/pass |

**自然替代中文**: 这些叫海雪，是从上面慢慢沉下来的碎屑，里面有死掉的生物留下的东西。深处有些动物会吃它们。

**自然替代英文**: That’s marine snow: bits of dead organisms and other material sinking from above. Some animals down here feed on it.

## l18 / fail / zh:fail en:pass

**我刚听见/看见**: 我刚解释完海洋雪，凯还在看窗外。

**我要对凯做什么**: 我要说明这些碎屑跟深处生活的关系。

**原句中文**: 给你看一段根据其他潜次记录做的重建。这是马里亚纳海沟的另一处，研究者在八千米附近拍到过狮子鱼。

**原句英文**: Here's a reconstruction based on records from other dives. Researchers filmed snailfish at around eight thousand meters in another part of the Mariana Trench.

**揭开前先开口中文**: 有些会一直沉到海底，下面的动物就靠这些东西找吃的。

**揭开前先开口英文**: Some of it makes it all the way to the bottom. Animals down there can feed on it.

**意图与接话判断**: 我的先开口会继续讲食物；原稿则由我主动切到别处鱼类的重建画面。带看的人可以切新画面，而且必须说明这不是眼前实拍，所以不把这次主动转题或必要来源限定本身判错。

**具体口语、句长与节奏**: 中文“根据其他潜次记录做的重建”中“潜次”是专业计次用语，未给凯解释，整串像内部素材说明。“别的下潜记录”“重建画面”更容易当场说出口。英文 Here’s a reconstruction based on records from other dives 是面向画面的可说句，随后给地点和拍到的鱼，信息虽多但两句各有任务，不以长度判失败。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | fail/pass | pass/pass | pass/pass | pass/pass |

**自然替代中文**: 我给你看一段重建画面，是根据别的下潜记录做的。这里是马里亚纳海沟的另一处，研究者在八千米左右拍到过狮子鱼。

**自然替代英文**: Here’s a reconstruction based on records from other dives. Researchers filmed snailfish at around eight thousand meters in another part of the Mariana Trench.

## l20 / fail / zh:fail en:fail

**我刚听见/看见**: 我听见凯问这种鱼能不能一直到我们要去的海底。

**我要对凯做什么**: 我要阻止他把某个深度见到的鱼推到所有深度。

**原句中文**: 我们要去的最深处，还没有确认的鱼类记录。但那里发现过别的动物，到了再仔细找找。

**原句英文**: There are no confirmed fish records from the deepest part we're heading to. Other animals have been found there, though. We'll take a close look when we arrive.

**揭开前先开口中文**: 不能直接这么说。不同的鱼能生活的深度不一样，最深的海底目前还没发现鱼。

**揭开前先开口英文**: Not necessarily. Different fish live at different depths, and no fish have been found on the very deepest seafloor.

**意图与接话判断**: 我想告诉凯：八千米见过这种鱼，不表示目的地也有；而目的地并非没有动物。这两个意思都该说，且不能把“尚未确认”换成绝对“没有鱼”。我的盲写“目前还没发现鱼”也比原稿限定松，不能照搬为定稿。

**具体口语、句长与节奏**: 中文“还没有确认的鱼类记录”和英文 no confirmed fish records 都先把见到鱼这件事名词化成记录条目；“我们要去的最深处”又压成较长地点定语。对凯当面说更自然的是“还没有人在那里确认见到过鱼”。后面“到了再仔细找找”/We’ll take a close look 很自然，应保留。问题是档案式措辞，非句长。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | fail/fail | pass/pass |

**自然替代中文**: 在我们要去的最深处，还没有人确认见到过鱼。不过，那里发现过别的动物。等到了，我们再仔细找找。

**自然替代英文**: No one has confirmed seeing fish at the deepest part we’re heading to. Other animals have been found there, though. We’ll take a close look when we arrive.

## l22 / pass / zh:pass en:pass

**我刚听见/看见**: 我听见凯说灯照到海底了。

**我要对凯做什么**: 我要一起确认抵达并让他仔细看。

**原句中文**: 灯已经照到海床了。我先停在上面，别把泥沙搅起来。

**原句英文**: Our lights are reaching the seafloor now. I'll hold us above it so we don't stir up the sediment.

**揭开前先开口中文**: 看到了。我们到海底了。先停在这儿，看看灯照着的地方。

**揭开前先开口英文**: I see it. We’ve reached the bottom. Let’s stay here and have a look in the light.

**意图与接话判断**: 凯兴奋地说看到海底，我确认共同所见，同时决定悬停避免搅泥。这是在回应他的发现和操艇需要，重复一次“灯照到”起确认作用，不是空复述。

**具体口语、句长与节奏**: 中文“我先停在上面，别把泥沙搅起来”有操作感；这里“别”可以是两人共享行动的提醒，不必改成道歉或说明书。英文 I’ll hold us above it so we don’t stir up the sediment 清楚连接动作和理由。前后两句长度正常，mud/sediment 已在海底语境可理解。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l23 / pass / zh:pass en:pass

**我刚听见/看见**: 我刚和凯确认到达海底，眼前细节有限。

**我要对凯做什么**: 我要提醒他别只期待大动物，给他观察的方法。

**原句中文**: 我们到挑战者深渊了，现在在海面下大约十点九公里。

**原句英文**: We've reached Challenger Deep. We're about ten point nine kilometers below the surface.

**揭开前先开口中文**: 别急着找大鱼，先看看泥面上有没有小东西在动。

**揭开前先开口英文**: Don’t just look for big fish. Watch the mud and see if anything small is moving.

**意图与接话判断**: 现在既停在海底上方，我报抵达地点和当前深度，是同行者需要的状态更新。我的盲写会转入找动物，但报到达并不需要等凯再问。

**具体口语、句长与节奏**: 中文“我们到……了，现在在……”就是抵达时会说的句式，深度数字有当前读数性质。英文 We’ve reached 后接地点，再用 We’re about 报深度，很自然；重复的是开头曾介绍的目的地，现在承担抵达确认的新作用。专名和数字可以分两口说，不需要缩短。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l26 / pass / zh:pass en:pass

**我刚听见/看见**: 我听见凯发现一个小东西在动，问我看见没有。

**我要对凯做什么**: 我要回应共同发现，并把注意力放在它的动作上。

**原句中文**: 我也看见了。我把画面放大一点，艇就停在这儿。

**原句英文**: I saw it too. I'll zoom in and keep the sub right here.

**揭开前先开口中文**: 看见了，就在那儿。你看它的腿，还在动。

**揭开前先开口英文**: Yes, just there. Look at its legs—they’re moving.

**意图与接话判断**: 凯问我是否看见，我先明确“我也看见了”，再放大并保持艇位，使两人继续看同一个小东西。这是具体回应，不是先讲分类抢过他的发现。

**具体口语、句长与节奏**: 中文三个短动作“看见—放大—停在这儿”顺序自然。英文 I saw it too 后接 I’ll zoom in and keep the sub right here，像一边操作一边回答伙伴。长度短而有信息，没有为了可爱或口语硬塞语气词。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l27 / fail / zh:fail en:fail

**我刚听见/看见**: 我和凯已经一起看到海底小动物在活动。

**我要对凯做什么**: 我要让他继续观察，别把小动物看丢。

**原句中文**: 这是端足类。在接近这个深度的地方，研究者采到过几厘米长的个体。

**原句英文**: That's an amphipod. Researchers have collected specimens just a few centimeters long at nearly this depth.

**揭开前先开口中文**: 先别把灯挪开，我们看看它往哪儿走。

**揭开前先开口英文**: Keep the light there a moment. Let’s see where it goes.

**意图与接话判断**: 放大之后我有理由识别动物并说明尺寸证据；但凯只说“小东西”，我应先让他知道这是什么样的动物，而不是让一个分类词独自承担解释。

**具体口语、句长与节奏**: 中文“这是端足类”没有口头解释，接着“采到过……个体”又是采样报告句。英文 amphipod 也未解释，collected specimens 对一个正跟我看小动物的凯偏实验记录腔。两句并不算太长，缺的是可懂的名称说明和自然动词，允许改写更长。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | fail/fail | pass/pass | pass/pass | pass/pass |

**自然替代中文**: 这是端足类，是一类小甲壳动物。研究者在差不多这么深的地方，采到过几厘米长的。

**自然替代英文**: That’s an amphipod, a kind of small crustacean. Researchers have collected some just a few centimeters long at nearly this depth.

**建议边界**: 分类释义是建议补充的信息，须由事实审确认与画面和科学边界相符；本审不冒充已查证。

## l29 / fail / zh:fail en:fail

**我刚听见/看见**: 我听见凯拿被压小的杯子和还在活动的小动物作比较。

**我要对凯做什么**: 我要解释杯子和动物身体承受压力的差别。

**原句中文**: 刚才杯子缩小，是泡沫里的气泡被压小了。这些动物已经适应了这里的高压，不能用那个杯子来判断它们会怎样。

**原句英文**: The cup shrank because the gas pockets in the foam were compressed. These animals are adapted to the pressure here. The cup doesn't tell us how their bodies will respond.

**揭开前先开口中文**: 杯子里有很多小气泡，水压一大，气泡就被压小了。这种动物身体里大部分是水，没有那样的大气腔，而且它的身体已经适应这里的压力了。

**揭开前先开口英文**: The cup has lots of tiny air pockets, and the pressure squeezes them down. This animal is mostly water, without big air spaces like that. Its body is adapted to the pressure here.

**意图与接话判断**: 凯在问杯子会缩而动物为什么还能活动。我应该解释两者身体结构或承压方式的差别；原句先重复杯子机制，随后只说“适应了”，最后告诉他不能类比，实际没给他能理解的差别。

**具体口语、句长与节奏**: 中文“不能用那个杯子来判断它们会怎样”和英文 The cup doesn’t tell us how their bodies will respond 是抽象的认识方法提醒，像在批改他的推理。凯的问题本来合理，不应以这种总结句收掉。前半气泡解释可以保留，用更长的日常说明也可以；关键是补清差别，而不是把 adapted 说得更口语。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | fail/fail |

**自然替代中文**: 杯子会缩，是因为泡沫里的气泡被压小了。这种动物的身体里大部分是水，没有那样的大气腔。它的身体也已经适应这里的高压，所以还能活动。

**自然替代英文**: The cup shrinks because the pressure squeezes the gas pockets in the foam. This animal is mostly water, without big air spaces like that. Its body is also adapted to the pressure here, so it can still move around.

**建议边界**: 此为自然回应方向，新增身体含水与气腔差异未做外部事实核验；“适应”背后的机制仍可继续追问。须由事实审确认后采用，不把口语建议当科学通过。

## l31 / fail / zh:fail en:fail

**我刚听见/看见**: 我听见凯问它们是否吃刚才往下沉的碎屑。

**我要对凯做什么**: 我要确认海洋雪可以供食，但不把它当唯一来源。

**原句中文**: 刚才那些海雪就能带来食物，不过有些在半路就被吃掉或分解了。坡面也会把有机碎屑带向深处。

**原句英文**: That marine snow we saw can bring food down here, though some gets eaten or broken down on the way. Organic debris can also be carried down the slopes into deeper water.

**揭开前先开口中文**: 会吃，那些碎屑是一种食物来源。它们也可能吃别的小动物，或者落到海底的尸体。

**揭开前先开口英文**: They can. Those sinking bits are one source of food. They may also eat other small animals or remains that reach the bottom.

**意图与接话判断**: 凯拿刚看过的碎屑问这只动物吃不吃，我要先确认海雪能为这里供食，再说明不是全能到达。原句前半在接话，后半忽然加入坡面输送，却没有把坡面和动物食物重新连起来。

**具体口语、句长与节奏**: 中文“坡面也会把有机碎屑带向深处”是地貌说明式短句，“有机碎屑”比凯的“那些碎屑”抽象。英文 Organic debris can also be carried down the slopes into deeper water 是被动报告腔；新主语、新地形、新术语一起到来。两版长度可接受，问题是最后一句失去对凯的指向；换成“食物也会从斜坡……”即可保留限定并直说。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | fail/fail | pass/pass | pass/pass | fail/fail |

**自然替代中文**: 刚才那些海雪能给这里的动物带来食物，不过有些在半路就被吃掉或分解了。海底斜坡上的生物碎屑也会往更深处移动，给这里带来食物。

**自然替代英文**: That marine snow can bring food to animals down here, though some gets eaten or broken down on the way. Bits of once-living material can also move down the seafloor slopes and bring food into deeper water.

**建议边界**: 不把这只动物的具体食谱说成已确认；改写保留原稿的供食与输送层面。

## l33 / pass / zh:pass en:pass

**我刚听见/看见**: 我听见凯问这里为什么比两边低这么多。

**我要对凯做什么**: 我要用直接动作解释海沟怎么形成。

**原句中文**: 太平洋板块在这里往下弯，钻到另一块板块下面。海底跟着凹下去，就形成了这条深沟。

**原句英文**: The Pacific Plate bends downward here and moves beneath another plate. That downward bend creates the deep trench in the seafloor.

**揭开前先开口中文**: 这里有一块海底板块往另一块板块下面钻，把海底带着往下弯，就形成了这么深的海沟。

**揭开前先开口英文**: One plate of the seafloor is moving beneath another here. As it bends down, it forms this deep trench.

**意图与接话判断**: 凯问为什么这里更低，我按板块往下弯、进入另一块下面、海底形成深沟解释因果，回答的是他眼前的地形差异。

**具体口语、句长与节奏**: 中文“往下弯”“下面”“跟着凹下去”是可想象的移动，不只报“俯冲”术语；“钻到”在此说的是实体移动，文本上可懂，但字典MCP未接入，不宣称其词义经字典判定。英文 bends downward / moves beneath / creates the deep trench 连得顺，第二句是结果而非空重复。两版都能按动作停顿，长度合适。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l35 / fail / zh:fail en:fail

**我刚听见/看见**: 我听见凯问回程是否得一直用推进器往上推。

**我要对凯做什么**: 我要告诉他上浮的方法和可以释放的重量。

**原句中文**: 不用一直开。我们放掉底部的配重，艇变轻，水的浮力大过艇的重量，就能往上浮。推进器再帮着调整。

**原句英文**: We don't need to run the thrusters all the way up. We release the ballast weights underneath. Then the sub is light enough for buoyancy to lift it, and the thrusters help us adjust.

**揭开前先开口中文**: 不用一直推。把压载重物放掉，潜水器就会变轻，自己浮上去。

**揭开前先开口英文**: No. We release the ballast weights, and the sub becomes light enough to float back up.

**意图与接话判断**: 凯问是否要一直推，我先否定，再说明放掉配重后能靠浮力上升，完整接住了问题。最后又说推进器“帮着调整”，但没说调整什么；作为操艇者，我应把这个用途讲清。

**具体口语、句长与节奏**: 中文前半“放掉—变轻—浮力大过重量—上浮”虽是教学解释，却是按眼前行动顺序说，可以保留；英文 light enough for buoyancy to lift it 稍课本化但意思可跟。两版尾句“调整”/adjust 缺对象，停在那里像从提纲截了一半。无需为原长度压缩，补“艇的姿态和方向”会更完整。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | flag/flag | pass/pass | pass/pass |

**自然替代中文**: 不用一直开。我们放掉底部的配重，艇变轻，水的浮力大过艇的重量，就能往上浮。上浮时，我们再用推进器调整艇的姿态和方向。

**自然替代英文**: No. We release the ballast weights underneath, and the sub becomes light enough to rise on its own. As we go up, we use the thrusters to adjust the sub’s orientation and direction.

**建议边界**: 推进器具体用途措辞需与本片艇型一致；本次没有艇型资料，不能把建议代签为工程事实核验。

