# 讲稿（中英对照）

### s1 你会选谁？（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 你要给团队选个编程助手。两份成绩单摆在面前，各跑了十二次，各过了六次。平手。 | You’re choosing a coding assistant for your team. Two contenders, twelve attempts each. Both passed six times. Looks like a tie. |
| l02 | 可要是每道题都给你三份补丁，你有办法挑出能用的，我选甲。换个要求，同一道题连跑三次都得过，我选乙。 | Give me three patches per task and a reliable way to pick a good one, and I’ll take A. Ask which one solved more tasks three times in a row, and I’ll take B. |
| l03 | 怎么会正好反过来？先看一份补丁。这个助手能自己读代码、改文件、跑测试。这样的 AI 助手叫智能体。 | How can that flip the ranking? Let’s look at one patch. Our assistant can read code, edit files and run tests on its own. That makes it an AI agent. |
| l04 | 给它一个能重跑的任务，记下它做了什么，再按用户的要求验收。这就是智能体评测，英文叫 Agent Eval。咱们从一个会骗人的绿勾说起。 | Give it a repeatable task, record what it does, and check the result against the user’s requirements. That’s an agent eval. Let’s start with a misleading green check mark. |

### s2 一个会骗人的绿勾（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l05 | 任务很简单。给标签去重，保留第一次出现的顺序。输入是 A、B、A，应该留下 A、B。 | Here’s the task. Remove duplicate tags. Keep them in the order they first appeared. For A, B, A, we want A, B. |
| l06 | 助手先去重，又按字母排序。它跑了这条测试，绿勾。你会合并这份补丁吗？ | The agent removes duplicates, then sorts the tags alphabetically. It runs that test. Green. Would you merge the patch? |
| l07 | 把输入换成 B、A、B。你要的是 B 在前，它却把 A 排到了前面。第一条测试里，两个顺序碰巧一样。 | Try B, A, B. We want B first, but the patch puts A first. In our original example, the two orders just happened to match. |
| l08 | 这次是错的也能过。那反过来，补丁明明写对了，测试却不让过，可能吗？ | So a bad patch can pass. Can a good patch fail just because of the way the test was written? |

### s3 测试也会判错（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l09 | 还真有。OpenAI 复查一套编程评测时，发现一道题，要求用 Python 的类型提示来画图。 | It can. When OpenAI reviewed a coding benchmark, they found a task about using Python type hints to generate diagrams. |
| l10 | 题目没规定内部函数叫什么。可测试一上来就按名字导入这个函数。换个名字，功能做对了也可能连测试都跑不起来。 | The task never specified a name for an internal function. But the test imported it by name. Pick a different name and a working solution could fail before the test even runs. |
| l11 | 所以我写完打分程序，会先拿两份补丁试它。一份用另一种写法，顺序保留得好好的，应该过。那份偷偷排序的，应该被拦住。 | That’s why I test my grader with two patches first. A different implementation that preserves the order should pass. The one that quietly sorts the tags should fail. |
| l12 | 现在给两个助手打分。咱们给它们各准备了十二份模拟补丁，用 Python 真的跑了测试。开头那两张成绩单，就是这么来的。 | Now we can score our two contenders. We prepared twelve simulated patches for each and ran actual Python tests on them. That’s where our opening scores came from. |

### s4 同分，排名却反过来（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l13 | 一共四道题，每题三次。横着看，每行是一道题。甲每道题至少对一次，乙有两道题三次全错。 | Four tasks, three attempts each. Read across each row. A got every task right at least once. B missed two tasks on all three attempts. |
| l14 | 假如有个可靠的办法，能从三份补丁里挑出正确的。甲四道题都有得挑，乙只有两道。甲赢。 | Suppose we can reliably pick a good patch whenever one exists. With A, we have one for all four tasks. With B, only two. A wins. |
| l15 | 换个问题。哪些题连跑三次，三次都对？甲一道也没有。乙有两道。这回乙赢。 | Now which tasks passed three times in a row? For A, none. For B, two. This time B wins. |
| l16 | 这就是论文里常说的两种指标，三次里至少成功一次，和三次全成功。要是用户只能试一次呢？这批记录里，两边都只过了一半。四道模拟题，可不够决定谁能上线。 | At least once versus every time. What if users only get one try? Across these runs both passed half the time. Four simulated tasks won’t tell us which agent to ship. |

### s5 顺着记录找原因（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l17 | 真测智能体的时候，补丁得让它自己写。每次都从同一份干净的代码开始，别把上一次的答案留在目录里。 | In a real evaluation, the agent writes its own patches. Start each run from the same clean checkout. Don’t leave the previous solution lying around. |
| l18 | 把它读了哪些文件、改了哪几行、跑了哪些测试，按顺序串起来，就是一条执行轨迹，英文叫 Trace。 | Which files did it read? What did it change? Which tests did it run? Put those events in order and you’ve got a trace. |
| l19 | 回看那份排序补丁。助手跑的样例过了。咱们另存的那条测试却没过。看见这两个结果，你会先改哪儿？ | Look back at the sorting patch. The example the agent ran passed. Our separate test failed. With those two results in hand, what would you change first? |
| l20 | 可以试着让助手在提交前，自己找个能推翻当前写法的例子。只改这一处，再让新旧两版各跑几遍。没测过，咱们就不知道这招管不管用。 | We could ask the agent to find a counterexample to its own fix before submitting it. Change just that instruction. Run both versions several times. Until we test it, we don’t know if it helps. |

### s6 明天从哪儿开始（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l21 | 要给自己的项目做评测，先翻几条真实的失败记录，去掉隐私信息。每条写一句，用户想要什么，实际又发生了什么。 | To build your first eval, pull a few real failures and remove private data. For each one, write down what the user wanted and what actually happened. |
| l22 | 把相似的错归到一起。挑一类值得先修的，做成能重跑的题。再加一道相反的，专门检查助手会不会多做一步。 | Group similar mistakes. Pick one worth fixing and turn it into a repeatable task. Add a contrasting case to catch the agent doing more than the user asked. |
| l23 | 比如，用户明确要求排序，它就该排。用户只要求去重、保留原顺序，它就不能排。把这两题放进回归测试，再留几道新题，上线前才打开。 | If the user asks for sorted tags, sort them. If they ask to remove duplicates and preserve order, don’t sort. Run both tests on every change. Save some fresh tasks for release day. |
| l24 | 下次有人说，三次里总能做对一次。先问他，剩下那两次，谁来替用户挑掉？ | Next time you hear, “It always gets one out of three right,” ask one question. Who’s going to filter out the other two for the user? |
