---
worker_id: lin_final_review
stage: dialogue_review
role: validator
status: complete
blockers: [l27_zh_ambiguous_group_reference, l31_zh_wording]
confidence: high
---

# 林｜v2双语口语复核

当前38句、林20句已全覆盖。18句pass，2句fail（中文l27、l31）；英文20句文字口语判断均pass。旧问题多数修复成立，当前仍不能代签本角色整体通过。

## 材料与能力边界

仅用本轮当前script.md、script.en.md及其相邻话轮，林全20句双语；未读作者意图、研究、即兴或其他审稿。完整重读当前38句，逐项核对对手变化。v1冻结报告未修改。

当前无lookup_dictionary / zh-dict MCP，未做字典验证。D1均仅为人工文字语境判断，不冒称字典背书。

- 口语复核只审当前文字，不审V15b画面或声音，不冒称真实朗读、实听、成片检查或科学查证。
- 本轮续审保留v1稿记忆。重新开口先于本轮林原句揭开，但不是全新从未见过旧作的盲审；独立性指独立于作者的本角色代理。
- 自然开口是候选，不要求作者照抄，也不是新的事实证据。未变行在新相邻话轮中重新核对。
- status complete仅指本轮审稿完成；l27中文D4 flag尚待消歧，句级按未解决问题记fail；l31中文D5 fail。
- 未改主稿，未调付费服务，未委派。本轮全仓收尾检查由主代理统一执行。

## 先开口与对照方法

本轮先从当前双语script提取凯的话与林的空位，只显示遮蔽播放序列，再按顺序重新开口；本代理保留上一轮已审稿记忆，因此不把本轮称作从未见过原作的全新盲审。先开口是文字候选，不是事实核验。

## 输入SHA-256

- script.md: `7819af717213236ae2428fcf700f8077942da3d78aac36d9f0db2014d0db8b89`
- script.en.md: `af359065a0cff3c61c3a1b0c7f56a5f07f7f5437cb494b6efe0708e777cf345b`

D1字面直达、D2拒绝装饰、D3避免晦涩、D4避免歧义、D5简明、D6有序。每格为中文/英文；字典验证未做。

## l02 / pass / zh:pass en:pass

**我刚听见/看见**: 我听见凯问目的地是不是就在这片海下面。

**我要对凯做什么**: 我要确认并说出目的地。

**当前原句中文**: 是，我们要去马里亚纳海沟的挑战者深渊。那是海洋已知最深的地方。

**当前原句英文**: Yes. We're heading to Challenger Deep, in the Mariana Trench. It's the deepest known part of the ocean.

**本轮揭开前先开口中文**: 对，就在下面。我们要去马里亚纳海沟里的挑战者深渊，那是已知海洋最深的地方。

**本轮揭开前先开口英文**: Yes, right below us. We’re heading to Challenger Deep in the Mariana Trench, the deepest known part of the ocean.

**意图与接话判断**: 我是在确认凯说的“这片海下面”对应哪个目的地；给出地名和最深处身份，正好让两人知道要去哪儿。

**具体口语、句长与节奏**: 中文“是”直接接位置确认，再分句介绍地点。英文 Yes、目的地、deepest known 依次展开，专名有即时解释。句长正常，未变话轮中没有新增冲突。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l04 / pass / zh:pass en:pass

**我刚听见/看见**: 凯问从这里还得下去多深。

**我要对凯做什么**: 我要给他一个距离，然后让他知道接下来会看到什么。

**当前原句中文**: 大约十点九公里。我想亲眼看看，那么深的海底到底有什么动物。

**当前原句英文**: About ten point nine kilometers. I want to see for myself what animals live that far down.

**本轮揭开前先开口中文**: 差不多十点九公里。往下走的时候，你会看见窗外慢慢暗下来。

**本轮揭开前先开口英文**: About ten point nine kilometres. You’ll see it getting darker outside as we go down.

**意图与接话判断**: 凯问还要下去多深，我先报距离，然后说我也想亲眼看见深处的动物。同行者在回答后分享此行兴趣成立，没必要因为我盲写的是光线预告就要求原稿照抄。

**具体口语、句长与节奏**: 中文“我想亲眼看看……到底有什么动物”像当面分享好奇，不是替观众总结。英文 see for myself 和 what animals live that far down 都很自然。数字后能停一口，后句有独立内容；下一句凯注意到变暗也接得上。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l06 / pass / zh:pass en:pass

**我刚听见/看见**: 凯已经看见窗外变暗，问太阳能照到多深。

**我要对凯做什么**: 我要把眼前变化和下潜深度连起来。

**当前原句中文**: 大约两百米以下，阳光就已经很弱了。再往下还会更暗。

**当前原句英文**: Below about two hundred meters, there's very little sunlight left. It keeps getting darker from here.

**本轮揭开前先开口中文**: 两百米以下，阳光就已经很弱了。再往下会越来越暗，到一千米左右就没太阳光了。

**本轮揭开前先开口英文**: Below about two hundred metres, there’s very little sunlight. It gets darker as we go down, and by about a thousand metres there’s none left.

**意图与接话判断**: 我接着凯眼前的变暗，说明两百米以下光已经很弱，再继续陪他往下看。后面凯会再次确认没有阳光，因此此处的分步回答仍成立。

**具体口语、句长与节奏**: 中文“两百米以下”“再往下”顺着下潜顺序讲。英文 very little sunlight left、keeps getting darker 是可直接说的口语。两句不长，第二句是继续观察提示，不是重复深度数据。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l08 / pass / zh:pass en:pass

**我刚听见/看见**: 凯问鱼肚子上的亮点是不是鱼自己发的。

**我要对凯做什么**: 我要确认亮点来源，并解释为什么长在肚子上。

**当前原句中文**: 是，灯笼鱼肚子上有发光器。这些光和上方的微光接近时，身体的黑轮廓就没那么明显。天敌从下面看，就不容易发现它。

**当前原句英文**: Yes. Lanternfish have light-producing organs on their bellies. When that light matches the faint light from above, their dark outline is harder to see. That helps hide them from predators below.

**本轮揭开前先开口中文**: 对，这是灯笼鱼。它肚子上有发光器，发出的光能让下面的天敌不容易发现它。

**本轮揭开前先开口英文**: Yes, it’s a lanternfish. It has light organs on its belly, and that light can make it harder for predators below to spot it.

**意图与接话判断**: 我先确认鱼自己发光，再说明发光怎样让轮廓不明显、天敌较难看到。当前回答把原来“从下方看的天敌”那层嵌套拆开了，意图能顺着凯的发现展开。

**具体口语、句长与节奏**: 中文先说发光器，再说轮廓，最后说从下面看的天敌，主语关系更清楚。“和上方的微光接近”在这个光线语境中可听成光相近，不需要把它判成实体靠近。英文 matches the faint light、dark outline、predators below 三步也顺。内容较长，但每句都有新解释，可正常停顿，不以旧镜长压短。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l10 / pass / zh:pass en:pass

**我刚听见/看见**: 凯问这里是不是已经没有太阳光。

**我要对凯做什么**: 我要确认现在的照明来源。

**当前原句中文**: 这里已经在一千米以下，太阳光照不到了。那些颗粒是被我们的灯照亮的。

**当前原句英文**: We're below a thousand meters now. Sunlight doesn't reach this far. Those particles are lit by our lights.

**本轮揭开前先开口中文**: 对，已经到一千米以下了。现在窗外那些亮点，是我们的灯照出来的。

**本轮揭开前先开口英文**: Yes, we’re below a thousand metres now. Those bits outside are lit by our lights.

**意图与接话判断**: 凯改为再次确认太阳光到不到这里，我先报当前深度、明确没有阳光，再指出颗粒是艇灯照亮的。跟新的英文反问同样能接。

**具体口语、句长与节奏**: 中文“照不到了”直接落到凯的问题；英文 Sunlight doesn’t reach this far 对 doesn’t reach down here 的确认自然。颗粒在双方窗外共同视线里，Those particles 有可指对象；三短句节奏可读，不必另加套话。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l12 / pass / zh:pass en:pass

**我刚听见/看见**: 凯问外面压力升高，舱内为什么没感觉。

**我要对凯做什么**: 我要先回答舱内气压没有跟着上升。

**当前原句中文**: 舱里的气压还跟海面上差不多，所以我们没感觉到变化。舱壳承受着外面的高水压。到了最深处，外面的水压会是海面大气压的一千多倍。

**当前原句英文**: The air in here stays at about surface pressure, so we don't feel that change. The hull withstands the high pressure outside. At the bottom, it'll be over a thousand times atmospheric pressure at the surface.

**本轮揭开前先开口中文**: 外面的水压由舱壳承受，里面的气压还跟海面差不多，所以我们没感觉。到了最深处，外面的压力会有海面大气压的一千多倍。

**本轮揭开前先开口英文**: The hull takes the water pressure, while the air in here stays at about surface pressure. That’s why we don’t feel it. At the bottom, the pressure outside will be over a thousand times atmospheric pressure at the surface.

**意图与接话判断**: 凯问舱里为何没感觉，当前原句先回答里面气压仍接近海面，再说明舱壳承压，最后才报最深处的压力。这次回答顺序已把他的疑问接住。

**具体口语、句长与节奏**: 中文“所以我们没感觉到变化”把因果讲完，后面“一千多倍”成为补充。英文 air in here、so we don’t feel、hull withstands 都有自然对象，旧版 takes the water pressure outside 的生硬搭配消失。整体较长但三句层次分明，可以说完。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l13 / pass / zh:pass en:pass

**我刚听见/看见**: 我刚解释完舱内为什么没感觉。

**我要对凯做什么**: 我要让凯实际看见水压压缩气泡的结果。

**当前原句中文**: 我调个演示给你看。水从各个方向挤压这个泡沫杯，泡沫里的气泡被压小，杯子也就缩小了。

**当前原句英文**: Let me show you a simulation. Water presses on this foam cup from every direction. The tiny pockets of gas in the foam get compressed, so the cup shrinks.

**本轮揭开前先开口中文**: 给你看个演示。这是泡沫杯，水从四周挤压它，泡沫里的小气泡就会被压小，杯子也跟着变小。

**本轮揭开前先开口英文**: Let me show you. This is a foam cup. Water presses on it from all sides, squeezing the gas pockets in the foam, so the cup shrinks.

**意图与接话判断**: 我主动调出泡沫杯演示，是要让刚解释的水压有可见结果。新的l12已经答完舱内问题，所以这里转演示不会再把凯的问题搁着。

**具体口语、句长与节奏**: 中文“调个演示给你看”在操作屏幕时能成立，随后按挤压、气泡变小、杯缩小讲。英文 Let me show you a simulation 起手自然，gas pockets 紧跟 foam 的解释。长句中的因果需要正常停顿，无须为短而删掉步骤。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l15 / pass / zh:pass en:pass

**我刚听见/看见**: 凯指着小窗，问它是否也承受外面水压。

**我要对凯做什么**: 我要确认小窗也是保护我们的耐压结构。

**当前原句中文**: 是，小窗也得承受水压。它做得又小又厚，也是耐压结构的一部分。

**当前原句英文**: Yes, the window has to withstand it too. It's small and thick, and it's part of the pressure-resistant structure around us.

**本轮揭开前先开口中文**: 对，窗也得承受。它虽然小，也得做得足够厚、足够结实，才能挡住外面的压力。

**本轮揭开前先开口英文**: Yes, the window has to withstand it too. Even though it’s small, it has to be thick and strong enough for the pressure outside.

**意图与接话判断**: 凯现在问的是小窗而非球壳，我明确说窗也承压，再说明小而厚以及属于保护结构。这与新的对手话轮对应，不再把旧的内外压差解释硬留在这里。

**具体口语、句长与节奏**: 中文“是，小窗也得承受水压”是直接确认，后句说眼前形状。“耐压结构”虽稍技术，但承压含义就在前文，不是突然出现的新缩写。英文 small and thick 与 pressure-resistant structure around us 能顺着指窗说明，稍正式仍可说，长度可接受。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l17 / pass / zh:pass en:pass

**我刚听见/看见**: 凯问灯光里的白色小点是什么。

**我要对凯做什么**: 我要给白点一个可懂的名字和解释。

**当前原句中文**: 是从上面沉下来的碎屑，里面有死掉的生物留下的东西，也有生物排出来的东西。这些叫海雪，深处有些动物会吃它们。

**当前原句英文**: They're bits sinking down from above, including remains of dead plants and animals, and waste from living ones. We call it marine snow. Some animals down here feed on it.

**本轮揭开前先开口中文**: 那些叫海雪，是从上面慢慢沉下来的碎屑，里面有死掉的生物留下的东西。下面有些动物会吃它们。

**本轮揭开前先开口英文**: That’s marine snow, bits of material slowly sinking from above, including the remains of dead organisms. Some animals down here eat it.

**意图与接话判断**: 凯问白点是什么，我先说它们从哪里来、里面有什么，再给“海雪”名称和供食作用。定义的内容现在落在眼前实物上。

**具体口语、句长与节奏**: 中文“死掉的生物留下的东西”“生物排出来的东西”比“残体等”可听，两个来源各带不同信息，不能为了少一个“东西”就把有用内容删掉。英文 bits、remains、waste 有具体解释，We call it marine snow 接集体物质也自然。句子比旧版长，但没有口语负担。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l18 / pass / zh:pass en:pass

**我刚听见/看见**: 我刚跟凯说海雪能给深处动物供食。

**我要对凯做什么**: 我要继续让他观察深处的动物，不把别处资料当成眼前所见。

**当前原句中文**: 我调一段重建画面给你看，用的是别的下潜记录。画面里是马里亚纳海沟的另一处，研究者在八千米附近拍到过狮子鱼。

**当前原句英文**: Let me bring up a reconstruction from records of other dives. This is another part of the Mariana Trench, where researchers filmed snailfish at around eight thousand meters.

**本轮揭开前先开口中文**: 我再给你看一段别处下潜的重建画面。研究者在海沟另一处、八千米左右的地方，拍到过这种狮子鱼。

**本轮揭开前先开口英文**: Let me show you a reconstruction from another dive. Researchers filmed these snailfish at about eight thousand metres in another part of the trench.

**意图与接话判断**: 我作为带看者主动切到别处下潜的重建画面，有理由先说清来源，再介绍画面中的狮子鱼。不能因为我先开口会继续讲食物，就禁止原稿主动转画面。

**具体口语、句长与节奏**: 中文“用的是别的下潜记录”替掉未解释的“潜次”，先说明重建再说画面地点，能当场说。英文 Let me bring up 是操作屏幕的自然口吻，reconstruction from records of other dives 把必要来源说清。两句信息多但各有任务，不用卡短。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l20 / pass / zh:pass en:pass

**我刚听见/看见**: 凯问狮子鱼能不能一直到我们去的最深海底。

**我要对凯做什么**: 我要区分见过鱼的深度和最深处尚未确认的情况。

**当前原句中文**: 我们要去的地方，还没人确认见到过鱼。那里倒是发现过别的动物，到了再仔细找找。

**当前原句英文**: No one has confirmed seeing fish down where we're going. People have found other animals there, though. We'll take a close look when we get there.

**本轮揭开前先开口中文**: 在我们要去的最深处，还没有人确认见到过鱼。但那里发现过别的动物，等到了我们再找找。

**本轮揭开前先开口英文**: No one has confirmed seeing fish at the deepest part we’re heading to. Other animals have been found there, though. We’ll look for them when we get there.

**意图与接话判断**: 凯把八千米的鱼推想到最深海底，我说明目的地还没有经确认的见鱼情况，再让他知道别的动物值得找。保留尚未确认的边界，也有继续探索的行动。

**具体口语、句长与节奏**: 中文“还没人确认见到过鱼”现在说的是人看到鱼这件事，不再是档案条目；“倒是”“到了再找”是自然转折。英文 No one has confirmed seeing fish、People have found other animals 都是可口述的动作句。三句无冗余，旧报告式措辞已修好。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l22 / pass / zh:pass en:pass

**我刚听见/看见**: 凯告诉我灯照到海底了。

**我要对凯做什么**: 我要回应他的发现，并把艇停稳以便观察。

**当前原句中文**: 我把艇稳在这儿，免得把泥沙搅起来。

**当前原句英文**: I'll hold us here so we don't stir up the mud.

**本轮揭开前先开口中文**: 看到了。我先停在海底上面，别把泥沙搅起来。

**本轮揭开前先开口英文**: I see it. I’ll hold us above the bottom so we don’t stir up the mud.

**意图与接话判断**: 凯说灯照到海底，我马上稳艇，解释是为免搅起泥沙。这是对发现后的实际行动回应，不要求每次都再说一遍“我也看见了”。

**具体口语、句长与节奏**: 中文“稳在这儿”“免得”有现场操作感。英文 I’ll hold us here so we don’t stir up the mud 很自然，一句话把动作和理由讲完。下一句再报抵达地点，当前两句分工清楚；没有为短而省掉关键意思。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l23 / pass / zh:pass en:pass

**我刚听见/看见**: 我刚把艇停在海底上方。

**我要对凯做什么**: 我要告诉凯我们已到目的地并报深度。

**当前原句中文**: 我们到挑战者深渊了，现在在海面下大约十点九公里。

**当前原句英文**: We've reached Challenger Deep. We're about ten point nine kilometers below the surface.

**本轮揭开前先开口中文**: 我们到挑战者深渊了，现在大约在海面下十点九公里。

**本轮揭开前先开口英文**: We’ve reached Challenger Deep. We’re about ten point nine kilometres below the surface.

**意图与接话判断**: 我已经稳住艇，现在告诉凯到达挑战者深渊和当前深度，是有用的抵达更新。它不需要等凯重复问地点。

**具体口语、句长与节奏**: 中文“到……了，现在在……”是当场报位置的说法。英文 We’ve reached、We’re about 分成两句，专名和数字能自然停顿。开头报过目的地，当前报的是已抵达的新状态，未变原句在新l22之后仍成立。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l26 / pass / zh:pass en:pass

**我刚听见/看见**: 凯发现小东西动了，问我有没有看见。

**我要对凯做什么**: 我要确认并让我们看得更清楚。

**当前原句中文**: 我也看见了。我把画面放大一点，艇就停在这儿。

**当前原句英文**: I saw it too. I'll zoom in and keep the sub right here.

**本轮揭开前先开口中文**: 看见了，就在那儿。我把画面放大，艇先停在这里。

**本轮揭开前先开口英文**: Yes, just there. I’ll zoom in and keep the sub here.

**意图与接话判断**: 凯问我有没有看到小动物，我先确认，再放大画面并保持艇位，帮助我们继续看同一个对象。

**具体口语、句长与节奏**: 中文“我也看见了”直接答问，后面两个具体操作没有抢着讲知识。英文 I saw it too 与 I’ll zoom in、keep the sub right here 很好接。长度和节奏正常，前后凯的话未把指代改掉。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l27 / fail / zh:fail en:pass

**我刚听见/看见**: 我刚和凯一起找到小动物，放大观察。

**我要对凯做什么**: 我要告诉他是什么动物，让分类名称有可懂的解释。

**当前原句中文**: 这是端足类，一类小甲壳动物，虾和蟹也属于这个大类。研究者在差不多这么深的地方，找到过几厘米长的。

**当前原句英文**: That's an amphipod, a small crustacean. Shrimp and crabs belong to that broader group too. Researchers have found some just a few centimeters long at nearly this depth.

**本轮揭开前先开口中文**: 这是端足类，一种小甲壳动物。研究者在差不多这么深的地方，采到过几厘米长的。

**本轮揭开前先开口英文**: That’s an amphipod, a small crustacean. Researchers have collected ones a few centimetres long at nearly this depth.

**意图与接话判断**: 我有理由在放大后识别动物，并用熟悉的虾蟹解释陌生分类。不过中文“这个大类”必须明确指甲壳动物，才能让凯准确知道我们刚介绍的分类关系。

**具体口语、句长与节奏**: 英文先 amphipod，再 small crustacean，再 broader group，层级能听清，found some 也比采样报告腔自然。中文“这是一类小甲壳动物”之后说“这个大类”，既可被听成刚命名的端足类，也可听成甲壳动物；听者得替我选指代。这里可直接再说一次“甲壳动物”，长度不构成阻碍。末句“找到过几厘米长的”可以口头省略动物名，不是问题。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | flag/pass | pass/pass | pass/pass |

**自然替代中文**: 这是端足类，一类小甲壳动物。虾和蟹也都是甲壳动物。研究者在差不多这么深的地方，找到过几厘米长的。

**英文处理**: That’s an amphipod, a small crustacean. Shrimp and crabs belong to that broader group too. Researchers have found some just a few centimeters long at nearly this depth.

**建议边界**: 英文原句无需改。这里只消除中文分类指代歧义，不作外部分类事实核验。

## l29 / pass / zh:pass en:pass

**我刚听见/看见**: 凯拿缩小的杯子和能动的小动物作比较。

**我要对凯做什么**: 我要说明它们身体结构不一样，再说明动物适应高压。

**当前原句中文**: 泡沫里有很多小气泡，水压一大，气泡就缩小了。动物身体里大部分是水，水没那么容易压缩。不过，高压还是会影响细胞怎么工作，这些动物的细胞也得适应这里的压力。

**当前原句英文**: Foam has lots of tiny gas pockets, and pressure squeezes them down. An animal's body is mostly water, which doesn't compress nearly as much. The pressure still affects how cells work, though. These animals' cells are adapted to keep working here.

**本轮揭开前先开口中文**: 杯子缩小是因为泡沫里的气泡被压小了。它们的身体跟杯子不一样，没有那样大的气腔，而且已经适应这里的高压。

**本轮揭开前先开口英文**: The cup shrank because the gas pockets in the foam were compressed. These animals don’t have big air spaces like that, and their bodies are adapted to the pressure here.

**意图与接话判断**: 凯比较被压缩的泡沫杯与能动的动物，我现在先说气泡易压小，再说身体大部分是水、不那么易压缩，最后补上细胞仍须适应压力。它给了可理解的差别，不再只是告诉凯不能类比。

**具体口语、句长与节奏**: 中文“水没那么容易压缩”与“不过，高压还是会影响细胞怎么工作”把转折说得很明白。“也得适应”在前述动物确实活着的处境中可理解为其能生活的必要条件，不必凭口语审要求再背分子机制。英文 compress nearly as much、how cells work、keep working 都能说出口。四句较长但逐步解释，重提气泡是为回答比较而非空重复。此结论只判断文字，未借V15b或声音判断通过。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l31 / fail / zh:fail en:pass

**我刚听见/看见**: 凯问动物吃的是否就是往下落的碎屑。

**我要对凯做什么**: 我要接着刚才的发现说明深处食物怎么来。

**当前原句中文**: 会，这类端足类会吃落到海底的生物碎屑，海雪就能把这些食物带下来。不过，有些碎屑在半路就被吃掉或分解了。还有碎屑会沿着海底斜坡下来，也能给它们当食物。

**当前原句英文**: Yes. These amphipods can feed on remains that reach the seafloor. Marine snow can bring them food, though some gets eaten or breaks down on the way. Food can come down the seafloor slopes to them too.

**本轮揭开前先开口中文**: 刚才的海雪能给这里的动物带来食物，不过有些半路就被吃掉或分解了。斜坡上的生物碎屑也会往更深处移动。

**本轮揭开前先开口英文**: That marine snow can bring food to animals down here, though some gets eaten or broken down on the way. Material from once-living things can also move down the seafloor slopes.

**意图与接话判断**: 凯问它们是否吃海雪，当前先肯定并说明落到底部的碎屑能供食，再补途中损失和斜坡输入；最后一项也顺势引出凯下一句指图上的斜坡。意图和接话都已成立。

**具体口语、句长与节奏**: 英文 Yes、These amphipods、food down the slopes 直接回应并连接来源，最后一句不再像孤立地貌报告。中文“这类端足类”把指示用的“这类”和分类名末尾的“类”叠在一起，口头明显拗，且镜头里的动物已有明确指代；换“它们”不丢这里所需范围。其余三段信息有不同作用，不能把正常解释长度当成失败原因。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | fail/pass | pass/pass |

**自然替代中文**: 会，它们会吃落到海底的生物碎屑，海雪就能把这些食物带下来。不过，有些碎屑在半路就被吃掉或分解了。还有碎屑会沿着海底斜坡下来，也能给它们当食物。

**英文处理**: Yes. These amphipods can feed on remains that reach the seafloor. Marine snow can bring them food, though some gets eaten or breaks down on the way. Food can come down the seafloor slopes to them too.

**建议边界**: 英文原句无需改。中文仅将“这类端足类”换成有眼前所指的“它们”；本报告不核实物种食谱。

## l33 / pass / zh:pass en:pass

**我刚听见/看见**: 凯指着图上两边斜坡，问中间为什么凹得这么深。

**我要对凯做什么**: 我要先确认他指对了，再解释板块运动形成深沟。

**当前原句中文**: 太平洋板块在这里往下弯，移到另一块板块下面。海底跟着凹下去，就形成了这条深沟。我们该回去了。

**当前原句英文**: The Pacific Plate bends downward here and moves beneath another plate. That downward bend creates the deep trench in the seafloor. It's time for us to head back.

**本轮揭开前先开口中文**: 对，就是图上这两边。这里太平洋板块往下弯，进入另一块板块下面，海底就跟着凹下去，形成了这条深沟。

**本轮揭开前先开口英文**: Yes, those are the slopes. The Pacific Plate bends down here and moves beneath another plate, forming this deep trench in the seafloor.

**意图与接话判断**: 凯先确认图上的斜坡，再问中间为什么深。我接着说明板块往下弯、移到另一块下面造成深沟，已能回答主体问题；同看图时不逐一重说“对”也自然。末尾宣布返程，被凯的“好”接住。

**具体口语、句长与节奏**: 中文“移到”是直接的实体运动措辞，因果按顺序讲，最后“我们该回去了”像行程中的操艇提醒。英文 bends downward、moves beneath 与结果句顺畅，It’s time for us to head back 后有对手认可。句长与转题均可正常停顿，不需为了沿用旧稿再删返程提示。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l35 / pass / zh:pass en:pass

**我刚听见/看见**: 凯问回海面是否要一直用推进器往上推。

**我要对凯做什么**: 我要说明放掉配重后能上浮，以及推进器剩下的用途。

**当前原句中文**: 不用一直开。我们放掉底部的配重，艇变轻，水的浮力大过艇的重量，就能往上浮。推进器用来让艇保持平稳、调整方向。

**当前原句英文**: We don't need to run the thrusters all the way up. We release the ballast weights underneath, so the sub becomes light enough to float upward. We use the thrusters to keep us steady and steer.

**本轮揭开前先开口中文**: 不用一直推。把底下的配重放掉，艇变轻，就会往上浮。上浮时再用推进器调整艇的姿态和方向。

**本轮揭开前先开口英文**: No. We drop the ballast weights underneath, and the sub becomes light enough to rise on its own. We use the thrusters to adjust its orientation and direction as we go up.

**意图与接话判断**: 凯现在同意返程并问要不要一直推，我先否定，再说明放掉配重后能上浮，最后具体说明推进器稳艇和调方向。旧版“调整”缺对象已补清。

**具体口语、句长与节奏**: 中文“放掉—艇变轻—浮力大过重量—上浮”是按眼前操作解释，教学语气有理由。尾句“保持平稳、调整方向”有明确用途。英文 release the ballast、light enough to float upward、keep us steady and steer 是完整口语动作，长短都不必再卡。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

## l38 / pass / zh:pass en:pass

**我刚听见/看见**: 凯让我留下小动物画面，说以后还想看。

**我要对凯做什么**: 我要答应保存，让他知道以后能再打开看。

**当前原句中文**: 已经存好了。

**当前原句英文**: I've saved it.

**本轮揭开前先开口中文**: 好，我把这段留好，回去你还可以再看。

**本轮揭开前先开口英文**: Sure. I’ll save that clip so you can watch it again when we’re back.

**意图与接话判断**: 凯要求保留刚才小动物的画面，我告诉他已经保存，正好给这个具体请求一个完成回执。它也能自然接住凯想以后再看的愿望。

**具体口语、句长与节奏**: 中文“已经存好了”短而完整，像我刚操作完保存后告诉他。英文 I’ve saved it 用完成时对应眼前请求，it 明确指 footage。没有理由为增加情绪总结而把这个干脆回应拉长；当前结尾可说出口。

**D1–D6（中文/英文）**

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| pass/pass | pass/pass | pass/pass | pass/pass | pass/pass | pass/pass |

