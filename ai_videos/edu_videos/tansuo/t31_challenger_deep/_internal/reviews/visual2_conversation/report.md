# 视觉版 v2：整段会话独立文字审

- 结论：**需修改**。必改 C01（s4 内转话题）与 C02（两处记录重建说明的说法）；另有两处指代待明确。开场与片尾未发现必须改动的问题。
- worker_id：`/root/v2_conversation`；runtime：`codex`；independent：`true`。本审稿上下文未参与主稿创作，未读研究、创作稿、角色审、其他报告或历史版本；仅以当前 `script.md`、`script.en.md` 与 `talkstyle-skill/SKILL.md` 为内容输入。
- 自行读取文件并以 SHA256 核验：中文 `296ce930a2f91242dfd6cafe47be7a000286d521b2da119c1906463a9c483d29`；英文 `bc87172c1b2fc820a97560f5a57492391a6f8519a0edd502ebd4acd39cdd26f3`。不是引用主代理报出的指纹代替检查。
- 范围：中英各36句；逐句朋友口语复述36/36；中文 D1–D6 各36/36；按实际行序检查35/35相邻话轮，包括林连续说话及跨场衔接。
- **只读文字，未听音频、未看最终画面**。本结论不能替代真实听审、画面指代验证或科学事实核验。未联网、未调用收费或生成服务。已检索本会话工具清单，没有 `lookup_dictionary`；依赖该工具的词义项明确记“未查”，不判为已通过。

## 需要处理的问题

| ID | 位置 | 观察与影响 | 最小处理方向 |
|---|---|---|---|
| C01 必改 | l17→l18，中英 | 林刚解释舱壳、泡沫气泡，下一句直接“再看这条狮子鱼 / Now look at this snailfish”。“再看”只串起展示动作，没有串起两人刚谈的水压与随后看的动物；像连续点播知识卡。此处转话题略突兀，按转场标准须改。 | 先接住高压与深海动物的关系，再引入狮子鱼记录，例如“这么深的地方也有鱼。给你看……” / “Fish can live this deep too. Have a look…”；保留另一地点、约八千米、重建说明，别改成当前艇外实拍。此处例句只示范桥接，不代替事实审。 |
| C02 必改 | l12、l18，中英；l15 中文 | “照着另一次调查的旧记录重建的”“按……调查记录重建的”及两遍 “This reconstruction is based on…” 意思可懂，但朋友间口头展示时较像制作者声明；“旧记录”也不如“以前的调查记录”自然。l15又复述“另一个地方的调查记录”，使插段进出更显程序化。意图合理，口语表达仍应改。 | 让林先说明正在给凯看什么，再用一句自然的话交代来源，如“这段画面是照着以前的调查记录还原的” / “This is a recreation of what an earlier survey recorded.”。l15可只说“那是在另一个地方。我们接着往下吧。”来源与非当前实拍边界必须保留。 |
| C03 待画面确认 | l07 中文 | “它肚子下面……它自己”首次提鱼时只有代词，文本内没有先行对象；l08才给“灯笼鱼”。英文同句已有 “fish itself”，较容易消歧。若画面有多只生物或镜头刚切入，会先有一拍不知道“它”是谁。 | 中文改“那条鱼肚子下面……”即可消除文字依赖。若保留，须用当前画面验证唯一指向；文字审不代替画面放行。 |
| C04 待明确 | l24 中文 | “实际得一条一条地测过去”省略“一条”的对象，可指测线、声呐扫描条带，亦可能让人误听为逐条测量数据。英文 “one strip at a time” 更具体。 | 用“实际得沿着一条条路线慢慢测”之类明确动作的说法；路线表述需与实际画面一致。 |
| C05 口语建议 | l20 英文；l33 中文 | l20 “the deepest point we're heading to”重复前问的整个目的地称呼，口头偏重；l33“剖面”“板块”需要观众已懂或画面即时解释。后者不能仅因术语准确就认定好听懂。 | l20可说 “No fish have been confirmed down there yet.”；l33可把“剖面”说成“从侧面切开的图”，板块再用很短的画面解释。非科学结论修改。 |

## 按场复述、疑问与全部相邻话轮

每组同时检查中英；“成立”仅指这一对话的回应关系，不代表口语或 D1–D6 自动通过。连着两句都是林时，也检查是否仍在回应凯，而非假装存在另一位说话人。

| 场 | 我听完后理解的这场会话 | 仍需解决的疑问 |
|---|---|---|
| s1 | 凯看不到海底，问怎样定位；林展示既有测量图、解释怎么测，再指出这次目的地；凯决定出发。 | 无额外会话疑问。开场问题由眼前处境引出，l04行动收束成立。 |
| s2 | 光变暗引出阳光深度；看到鱼发光，就问发光原因；林解释隐蔽作用；又看到下沉白点，林说明是食物来源。 | l07画面是否只有一个明确对象？各观察间允许有镜头与时间间隔，文字中不需凯每次都作“原来如此”回应。 |
| s3 | 林主动调出另一地点的水母资料；凯据触手姿态猜捕食；林保留不确定性；两人退出资料继续下潜。 | 资料插段为何在此出现，文本没有角色目的；可由展示动作成立，但两次来源声明使交谈稍僵，须按C02修。 |
| s4 | 凯问舱内为何不觉得压力变化；林说明耐压壳，并用泡沫杯展示气泡受压；接着展示八千米鱼的资料；凯问它能否更深，林说明最深处尚无确认鱼记录、但有小动物。 | 泡沫杯怎么转到鱼？C01必改。鱼的资料被明确标为另一地点，后两句未把它误说成当前艇外鱼群。 |
| s5 | 到底停稳；凯问灯光外能否测地形；林说声呐；看到小动物后放大镜头、辨认、讨论吃什么，再用泡沫杯作对照追问为何不被压小。 | l24“一条”的对象待明确。l31只给水体难压缩与还需适应的概括，未解释具体生理机制；这是解释深度的界限，不把“术语提到了”当已解释。 |
| s6 | 凯看到巨大海沟，追问形成原因；林用剖面图讲板块下移；问题说完就启动返航；凯想保存小动物录像，林答应并完成。 | 仅文字不能证明上浮已完成，但对白没有宣称已到海面。片尾存录像是凯对自己感兴趣对象的具体后续行动，成立。 |

| 相邻话轮 | 回应、动机与推理检查 |
|---|---|
| 01→02 | 成立：问定位依据，林拿已有声呐图说明测量来源。 |
| 02→03 | 成立：先说明图如何来，再在图上指目的地；不是新问题的新答案。 |
| 03→04 | 成立：凯接受明确目的地，提出出发。 |
| 04→05（s1→s2） | 成立：出发后环境逐渐变暗，凯依据变化发问；无需额外口头报幕。 |
| 05→06 | 成立：先回答深度范围，再说明逐渐变暗；未答成发光生物。 |
| 06→07 | 成立但C03：暗环境里另有亮点引起凯注意；中文“它”缺文本锚点。 |
| 07→08 | 成立：直接确认鱼自行发光，并命名发光器；中英都有先“对/Yes”再解释。 |
| 08→09 | 成立：林继续解释这些发光器的作用；“下面的天敌”与观察角度对应。 |
| 09→10 | 成立：凯将目光移到下沉白点，是新的眼前观察；不是假装已复述掌握隐蔽机制。 |
| 10→11 | 成立：对白点作名称、组成与食物解释，最后说明为何灯下看得清。 |
| 11→12（s2→s3） | 来源边界清楚，但C02：林主动插入水母资料的措辞像讲解卡；并未接凯的新问题。需要自然展示动作与说法。 |
| 12→13 | 成立：凯看到资料后依据触手姿态提出捕食假说。 |
| 13→14 | 成立：用“可能 / could”回应假说，没有把可见姿态冒充已证实行为。 |
| 14→15 | 返回主行程的意图成立；中文重复“另一个地方的调查记录”显生硬，归C02。 |
| 15→16（s3→s4） | 成立：明确继续下潜后，凯比较外部水压与舱内体验；没有把水母位置当当前艇位。 |
| 16→17 | 成立：先解释舱内外压力，再用杯子示范受压；口头较长但信息顺序可跟。 |
| 17→18 | **需改C01**：展示动作相连，问题线索未相连。水压→鱼需要一句关系桥。 |
| 18→19 | 成立：既然八千米有鱼，凯追问是否能去目的地；不是无故泛问全部鱼类。 |
| 19→20 | 成立：以“未确认”回答证据边界，再留下到达找动物的行动；英文句子较绕见C05。 |
| 20→21（s4→s5） | 成立：约定到后找动物，先抵达海底；凯立即招呼林。 |
| 21→22 | 成立：林确认抵达，并先停稳防搅泥，角色行动有当下理由。 |
| 22→23 | 成立：艇停稳、灯光只照近处，凯因此问远处地形能否测。 |
| 23→24 | 成立：直接回答声呐并与开场图联系；中文测量对象省略见C04。 |
| 24→25 | 成立：测地形后凯发现小东西，注意力自然转移；不要求先作课堂式总结。 |
| 25→26 | 成立：先确认看到，再说明放大而不靠近，回应“你看见了吗”。 |
| 26→27 | 成立：放大后林辨认与补充大小证据；不把研究者历史发现说成本次测量。 |
| 27→28 | 成立：凯想起先前食物来源并检验能否用于眼前动物。 |
| 28→29 | 成立：先确认碎屑也是食物，再补充到达量有限与坡面来源；不是回避“吃不吃”。 |
| 29→30 | 成立：同一只动物仍在画面，凯换用先前杯子现象作比较；新问题有记忆来源。 |
| 30→31 | 成立：先对照气泡与水，再限定高压仍影响细胞；未说水多就完全不怕高压。 |
| 31→32（s5→s6） | 成立：身体问题告一段落，仍处海底的凯把注意力移向整个海沟。没有强行用“所以”作无效推导。 |
| 32→33 | 成立：用地质过程回答海沟形成；术语是否易懂见C05。英文问题更偏“为何这么深”，回答仍相关。 |
| 33→34 | 成立：解释结束后林启动返航并解释释放重物的动作；“好了 / All right”足以表示这次停留结束。 |
| 34→35 | 成立：返航触发凯保存最感兴趣对象的录像；请求具体，没忽然转成总结知识。 |
| 35→36 | 成立：林完成保存并约定返回后再看；结尾有清楚的请求与回应。 |

## 36句双语朋友口语复述与原文比较

以下是审稿人独立重说，用于比较“我会怎样当面说”，**不是已修改主稿**。为保留知识边界而重说技术内容，不意味着原句口语通过；最后一列单独给口语判断。P=文字层口语可成立；R=需要改；F=需核对所指/可懂性。每行意图列标出谁、为什么说。

| 句 | 当下意图 | 我会这样用中文说 | I'd say to a friend | 与当前原文的口语比较 |
|---|---|---|---|---|
| l01 | 凯：看不到底，求定位办法 | 这里看不见海底，怎么知道哪儿最深？ | We can't see the bottom. How do we know where it's deepest? | 中英P。原文多“根本/from here”，仍符合眼前处境。 |
| l02 | 林：拿测量图回答 | 看这张图，是以前用声呐测的。声波传到海底再回来，我们量这个时间，就能算水深。多测几次，再合起来，就有了这张立体图。 | This map came from sonar surveys. We send sound down and measure how long it takes to come back from the bottom. Lots of those readings let us build a 3D map. | 中英P但长。原文顺序能跟，中文“从发出、碰到……到传回来”念起来比复述费气；需音频验证停顿。 |
| l03 | 林：指此次目标 | 我们去这儿，马里亚纳海沟的挑战者深渊。大约十点九公里深，是目前发现的海洋最深处。 | We're going here, to Challenger Deep in the Mariana Trench. It's about ten point nine kilometers deep—the deepest place we've found in the ocean. | 中英P。地名与限定有实际用途，不因长就删。 |
| l04 | 凯：接受目标并出发 | 那下去看看吧。 | Let's go take a look. | 中英P。原文是直接的行动回应。 |
| l05 | 凯：根据变暗追问 | 外面越来越暗了。阳光能照到多深啊？ | It's getting dark out there. How far down does sunlight reach? | 中英P。 |
| l06 | 林：给深度与渐变关系 | 两百米以下就很暗了。再往下，阳光越来越弱，到一千米左右就没有了。 | Below about two hundred meters, there's very little sunlight. It keeps getting fainter, and by about a thousand meters it's gone. | 中英P。原文两级变化可懂；不把“到一千米左右，再往下”判为推理错误。 |
| l07 | 凯：确认亮点的来源 | 那条鱼肚子下面的亮点，是它自己发的光吗？ | Are those lights under that fish coming from the fish itself? | 中文F：先说“它”依赖画面；英文P，同句有fish。 |
| l08 | 林：确认并指出器官 | 对，灯笼鱼会自己发光，肚子上那些小点就是发光器。 | Yes, lanternfish make their own light. Those little organs along their bellies produce it. | 中英P。原文“发光器 / light-producing organs”可借本句功能理解。 |
| l09 | 林：解释亮光的作用 | 从下面看，肚子的光要是跟上面的微光一样亮，鱼的黑影就不明显了，下面的天敌也更难看见它。 | From below, if that glow matches the faint light above, the fish's outline is harder to see. So predators underneath have a harder time spotting it. | 中英P。原文条件→视觉结果→天敌结果顺序合理，较长不等于装饰。 |
| l10 | 凯：对白点发问 | 那些往下飘的小白点是什么？ | What are those little white bits drifting down? | 中英P。 |
| l11 | 林：辨认、联系食物 | 这叫海雪，有上面落下来的生物残骸、排泄物这些碎屑。有些深海动物就吃这些。开了灯才这么容易看见。 | That's marine snow—bits of dead organisms, waste, and other debris from above. Some deep-sea animals eat it. Our lights make it easier to see. | 中英P。原文组成列举具体，不以术语名字代替解释。 |
| l12 | 林：主动展示另一地点的资料 | 给你看只水母。这段画面是照着以前的调查记录还原的，在马里亚纳的Enigma海山，大约三千七百米深。 | Have a look at this jellyfish. This is a recreation of what an earlier survey recorded near Enigma Seamount, about thirty-seven hundred meters down. | 中英R/C02：原文“旧记录重建 / This reconstruction is based on”更像展项文字；意图成立不等于好说出口。专名读法未听。 |
| l13 | 凯：依据姿态猜行为 | 它一直伸着触手不动，是在等吃的吗？ | Is it holding its tentacles out like that to wait for food? | 中英P。原文“猎物/prey”在眼前捕食问题中可懂。 |
| l14 | 林：保留证据边界 | 有可能。触手这样伸开，小动物经过时就可能碰上。 | Maybe. With its tentacles spread out, a passing animal might bump into them. | 中英P。重复“可能”承载谨慎程度，不直接当冗余。 |
| l15 | 林：退出资料回主行程 | 那是在另一个地方。我们接着往下吧。 | That was at another location. Let's keep going down. | 中文R/C02，原文重报“调查记录”显僵；英文P，简短回到行程。 |
| l16 | 凯：比较外部压力与自身感觉 | 外面水压越来越大，怎么舱里感觉没变？ | The pressure outside keeps rising. Why does it feel the same in here? | 中英P。凯无需能直接感觉水压，台词表达的是已知外部条件与舱内体验的比较。 |
| l17 | 林：解释保护与气泡受压 | 舱里的气压跟海面差不多，是外面这层壳承受水压。再看演示里的泡沫杯：水从四面压过来，把泡沫里的气泡压小，杯子也就小了。 | The air pressure in here is about the same as at the surface. The shell takes the pressure outside. In the demo, water presses on the foam cup from every direction. Its tiny air bubbles shrink, so the cup shrinks too. | 中英P但长，原文按舱→杯→气泡说明，没有长定语嵌套；真实听审须检查分句能否跟上。 |
| l18 | 林：展示八千米鱼的记录 | 这么深也有鱼。看这条狮子鱼，画面也是照着以前的调查记录还原的。研究者在马里亚纳另一处，大约八千米深，用带诱饵的装置拍到过。 | Fish can live this deep too. This snailfish scene recreates an earlier survey, at another spot in the Marianas about eight thousand meters down. Researchers filmed these fish with baited equipment. | 中英R/C01+C02：原文的接话桥不足，来源声明仍书面。此复述示意桥接，须避免把当下深度与资料深度混成同一位置。 |
| l19 | 凯：检验鱼的深度范围 | 那这些鱼能到我们要去的最深处吗？ | Can these fish go all the way down to where we're headed? | 中英P。英文原文再说“deepest part”略长但可说。 |
| l20 | 林：说明未知并留下找动物行动 | 最深那儿还没确认见过鱼。不过有别的小动物，到了咱们找找看。 | No fish have been confirmed down there yet. There are other little animals, though. Let's see what we can find when we get there. | 中文P；英文偏重/C05。原文谨慎限定必须保留。 |
| l21 | 凯：看到海底立刻招呼 | 林，快看，海底！ | Lin, look! The bottom! | 中英P。即时反应自然。 |
| l22 | 林：确认抵达并先稳艇 | 到挑战者深渊了。我先停稳，别把底下的泥搅起来。 | We've reached Challenger Deep. Let me hold us steady so we don't stir up the mud. | 中英P。行动理由清楚。 |
| l23 | 凯：问灯外地形怎么测 | 灯只照亮这一小块，远处的海底也能测吗？ | We can only light up this patch. Can we map the seabed farther out too? | 中英P。原文“形状”有信息价值。 |
| l24 | 林：接回声呐并解释加速演示 | 还是用声呐测附近海底的高低，再补到原来的地图上。屏幕里放快了，实际要沿着一条条路线慢慢测。 | We use sonar again, then add the nearby seabed to the map. This version is sped up; in real life, we measure one strip at a time. | 中文F/C04；英文P但讲解量较多。“一条”的对象不能靠口语省略测试直接放过。 |
| l25 | 凯：发现运动物体并核对 | 那边有个小东西在动，你看到了吗？ | Something tiny's moving over there. Can you see it? | 中英P。“那里/over there”是可见对象的指向，实际画面仍须对应。 |
| l26 | 林：确认并选取观察方式 | 看到了，我放大点看，艇就停这儿。 | Yes. I'll zoom in and keep the sub here. | 中英P；中文“镜头拉近”常见，但其D1词典项未查，不能以自然感替代词典证据。 |
| l27 | 林：辨认与给熟悉类别 | 这是端足类，和虾蟹一样，都是甲壳动物。研究者在差不多这么深的地方找到过，几厘米长。 | That's an amphipod. It's a crustacean, like shrimp and crabs. Researchers have found ones a few centimeters long at about this depth. | 中英P。原文用虾蟹帮理解两级新类别，术语有局部说明；不声称新手一定认识分类。 |
| l28 | 凯：把先前海雪联系到眼前动物 | 它们是不是也吃刚才那些往下沉的碎屑？ | Do they eat those bits we saw sinking down earlier? | 中英P。原文“它们吃的，是不是……”稍慢，但承接清楚。 |
| l29 | 林：确认并补充供给局限 | 对，也吃那些。不过碎屑往下沉时，很多已经被吃掉或分解了，只有一部分沉到底。还有食物会顺着斜坡下来。 | Yes, that's part of what they eat. A lot gets eaten or breaks down as it sinks, so only some reaches the bottom. Food can come down the slopes too. | 中英P。原文“在路上”的D1词典项未查；不把这项写成通过。 |
| l30 | 凯：用杯子比较眼前动物 | 泡沫杯都被压小了，它怎么没变小？ | The pressure shrank that foam cup. Why doesn't it shrink this animal too? | 中英P。“小家伙”不影响朋友口语，但其称呼义词典项未查。 |
| l31 | 林：解释材料差异并限制结论 | 泡沫里都是气泡，很容易压小。它身体里主要是水，没那么容易压缩。但高压还是会影响细胞，它得适应这里的压力才能生活。 | Foam has lots of air bubbles that squeeze down easily. This animal is mostly water, which is harder to compress. Pressure still affects its cells, though, so it needs adaptations to live here. | 中英P但长。英文原文说细胞已适应，中文说能生活须适应，推理方向兼容；不能因此当作具体机制已解释。 |
| l32 | 凯：从眼前海沟追问形成 | 这么深的海沟是怎么来的？ | How did this trench get so deep? | 中英P。中文原文“这么深的一条海沟”略正式但能说。 |
| l33 | 林：借图解释地质过程 | 看这张从侧面切开的图。太平洋板块在这里往下弯，慢慢移到另一块板块底下，弯下去的地方就形成了海沟。 | Look at this cutaway view. The Pacific Plate bends down here and slowly moves under another plate. The trench forms where it bends. | 中文F/C05：剖面、板块可懂性依赖画面；英文P但同样需要图帮助，不能凭技术词准确就判听懂。 |
| l34 | 林：返航并交代正在做的动作 | 我们回去吧。艇下面这些重物叫配重，把它们放掉，艇轻了就能浮上去。 | Let's head back up. I'll drop the weights underneath us. The sub gets lighter, so it rises. | 中英P。中文“配重”当场用重物解释；英文省掉该术语仍保留操作因果。 |
| l35 | 凯：保存自己关心的发现 | 那只小动物的录像帮我存一下，我还想再看。 | Can you save that video of the little creature? I want to watch it again. | 中英P。原文有具体观看欲望，无需抒情或再讲一遍结论。 |
| l36 | 林：完成请求并回应再看 | 存好了，回去再看。 | Saved. We'll watch it again when we're back. | 中英P。短而完整地收住请求。 |

## 中文逐句 D1–D6

P=pass；F=fail；G=仅D4的flag；U=应查字典但工具不可用，**未查，不计通过**。U是检查完成状态，不冒充skill的正式第三种判定。D1词典未决项即使口语自然，也保留未核验状态。D3的F与D4的G不能因画面可能解释而自动消除，须有当前画面或改词的证据。

| 句 | D1 | D2 | D3 | D4 | D5 | D6 | 命中点/边界（无问题不展开） |
|---|---|---|---|---|---|---|---|
| l01 | P | P | P | P | P | P | — |
| l02 | P | P | P | P | P | P | 声呐随后以声波往返测时解释；长句不是长嵌套定语。 |
| l03 | P | P | P | P | P | P | 地名是目的地的明确名称，不是未解释的缩写。 |
| l04 | P | P | P | P | P | P | “看看”是轻量行动表达，不作冗余反复处理。 |
| l05 | P | P | P | P | P | P | — |
| l06 | P | P | P | P | P | P | 深度与光照变化有顺序。 |
| l07 | P | P | P | G | P | P | C03：“它”无文本先行词，须画面消歧或改“那条鱼”。 |
| l08 | P | P | P | P | P | P | 发光器名称可由“自己发光、肚子上一排排”局部理解。 |
| l09 | P | P | P | P | P | P | 对光照条件、轮廓与天敌的说明是承重因果，非排比装饰。 |
| l10 | P | P | P | P | P | P | — |
| l11 | P | P | P | P | P | P | “这叫海雪”明确命名且解释组成，不是拿未解释的比喻代替所指。 |
| l12 | P | P | P | P | P | P | C02是口语及展示动机问题；不能硬塞成D维度失败。Enigma是专名，音读未查。 |
| l13 | P | P | P | P | P | P | — |
| l14 | P | P | P | P | P | P | 两个“可能”分别限制行为推测与碰触结果。 |
| l15 | P | P | P | P | F | P | C02：在l12已明确别次调查，返回时删“的调查记录”不损失当前位置区分。 |
| l16 | P | P | P | P | P | P | — |
| l17 | P | P | P | P | P | P | 内外压力→壳→杯→气泡，句内顺序可跟。 |
| l18 | P | P | P | P | P | P | 句内各信息有用途；C01是跨句转话题，C02是说法，分别报告。 |
| l19 | P | P | P | P | P | P | “这些鱼”接刚展示的狮子鱼，所指明确。 |
| l20 | P | P | P | P | P | P | “目前还没有确认”不是无信息的双重否定，而是证据限定。 |
| l21 | P | P | P | P | P | P | — |
| l22 | P | P | P | P | P | P | — |
| l23 | P | P | P | P | P | P | — |
| l24 | P | P | P | G | P | P | C04：“一条一条”的对象缺省；不是语序颠倒。 |
| l25 | P | P | P | P | P | P | 对象为正在动的可见小东西；实际指向留待画面检查。 |
| l26 | U | P | P | P | P | P | “镜头拉近”的引申义需词典，工具不存在，未查。 |
| l27 | P | P | P | P | P | P | 端足类/甲壳动物用虾蟹作类别锚点；不因可懂就当已掌握分类。 |
| l28 | P | P | P | P | P | P | “刚才看见的……碎屑”显式接回l10–l11。 |
| l29 | U | P | P | P | P | P | “在路上”指下沉过程，常用引申义需词典，未查；实际可改成“往下沉时”。 |
| l30 | U | P | P | P | P | P | “小家伙”指眼前动物的称呼义需词典，未查。 |
| l31 | P | P | P | P | P | P | 细胞是常用生物词；适应细节缺失属于解释深度，非语句晦涩。 |
| l32 | P | P | P | P | P | P | — |
| l33 | P | P | F | P | P | P | “剖面”“板块”没有口头释义；脚本也没有可读到的图内释义。改通俗词或以当前画面补证后复核。 |
| l34 | P | P | P | P | P | P | 配重当句解释为艇下重物，因果也完整。 |
| l35 | P | P | P | P | P | P | — |
| l36 | P | P | P | P | P | P | — |

## 覆盖与放行界限

中英逐句复述均为36/36（100%）；相邻话轮35/35（100%）；开场、6场的5处跨场衔接、场内转话题、片尾均已单独检查。中文D1–D6矩阵完整36行，D1有3项未查，D4有2项flag，D3有1项fail，D5有1项fail；其余形式通过不代表C01/C02已消除。中文相邻回应与英文相邻回应均覆盖35/35。

修复后应重新检查C01/C02所在连续话段，确认保留“另一地点资料/重建”与“当前下潜”的区别。未做真实听审、画面与指代审、字典核验；不签署这些范围的通过结论。
