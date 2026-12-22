
### s1 你会选谁？（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 你要给团队选个编程助手。看这两份模拟成绩单，各跑了十二次，各过了六次。平手。 | You’re choosing a coding assistant for your team. Look at these simulated results. Twelve attempts each, six passes each. Looks like a tie. |
| l02 | 每题给你三份补丁。只要有一份能用，你就能挑出来，那我选甲。要是比哪家能在更多题上连过三次，我选乙。 | Give me three patches per task and a reliable way to pick a good one, and I’ll take A. But count only the tasks an agent got right all three times, and B wins. |
| l03 | 怎么会正好反过来？先看一份补丁。这个助手能自己读代码、改文件、跑测试。这样的 AI 助手叫智能体。 | How can that flip the ranking? Let’s look at one patch. Our assistant can read code, edit files and run tests on its own. That makes it an AI agent. |
| l04 | 给它一个能重跑的任务，记下它做了什么，再按用户的要求验收。这就是智能体评测，英文叫 Agent Eval。咱们从一个会骗人的绿勾说起。 | Give it a repeatable task, record what it does, and check the result against the user’s requirements. That’s an agent eval. Let’s start with a misleading green check mark. |

### s2 一个会骗人的绿勾（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l05 | 任务很简单。给标签去重，保留第一次出现的顺序。输入是 A、B、A，应该留下 A、B。 | Here’s the task. Remove duplicate tags. Keep them in the order they first appeared. For A, B, A, we want A, B. |
| l06 | 假设助手先去重，又按字母排序。它只跑了这条测试。绿勾。你会合并这份补丁吗？ | Suppose the agent removes duplicates, then sorts the tags alphabetically. It runs just that test. Green. Would you merge the patch? |
| l07 | 把输入换成 B、A、B。你要的是 B 在前，它却把 A 排到了前面。第一条测试里，两个顺序碰巧一样。 | Try B, A, B. We want B first, but the patch puts A first. In our original example, the two orders just happened to match. |
| l08 | 刚才，补丁写错了，测试却过了。那反过来呢？补丁明明写对了，测试会不会判它错？ | So a bad patch can pass. Can a good patch fail just because of the way the test was written? |

### s3 测试也会判错（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l09 | 还真有。OpenAI 复查一套编程评测时，发现一道题，要求用 Python 的类型提示来画图。 | It can. When OpenAI reviewed a coding benchmark, they found a task about using Python type hints to generate diagrams. |
| l10 | 题目没规定内部函数叫什么。可测试一上来就按名字导入这个函数。换个名字，功能做对了也可能连测试都跑不起来。 | The task never specified a name for an internal function. But the test imported it by name. Pick a different name and a working solution could fail before the test even runs. |
| l11 | 所以，打分程序写好了，我得先试试它。就拿刚才那道去重题来说，换个写法也能保留原来的顺序，那就该过。偷偷排了序的那份，就得拦住。 | So I test the code that scores the patches, too. Take our tag example. A different fix that keeps the original order should pass. The patch that sorts the tags should fail. |
| l12 | 现在给两个助手打分。我们给它们各准备了十二份模拟补丁。补丁是模拟的，测试我们真用 Python 跑了一遍。开头那两张成绩单，就是这么来的。 | Now we can score our two contenders. We prepared twelve simulated patches for each and ran actual Python tests on them. That’s where our opening scores came from. |

### s4 换个标准，谁赢？（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l13 | 一共四道题，每题三次。横着看，每行是一道题。甲每道题至少对一次，乙有两道题三次全错。 | Four tasks, three attempts each. Read across each row. A got every task right at least once. B missed two tasks on all three attempts. |
| l14 | 三份补丁里只要有一份通过测试，这道题就算过。这样算，甲过了四道，乙只过了两道。你要是每回都能挑出过关的那份，甲就更合适。 | Give the agent a point for each task where at least one patch passes. That’s four points for A and two for B. If we can reliably pick a passing patch, A wins. |
| l15 | 换个问题。哪些题连跑三次，三次都对？甲一道也没有。乙有两道。这回乙赢。 | Now which tasks passed three times in a row? For A, none. For B, two. This time B wins. |
| l16 | 刚才咱们先看三次里有没有一次能过，再看能不能三次全过。要是从各自的十二次里随便抽一次，两边通过的概率都是一半。 | So far we’ve looked at three tries per task. What if we pick just one of each agent’s twelve attempts at random? Either way, it’s fifty-fifty. |

### s5 顺着记录找原因（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l17 | 光凭四道模拟题，当然不能决定谁上线。真测的时候，要让智能体自己写补丁。每次都从同一份干净的代码开始，别留下上次的答案。 | Four simulated tasks can’t tell us which agent to ship. In a real eval, the agent writes the patches. Start every run from the same clean checkout, with no previous solutions. |
| l18 | 把它读了哪些文件、改了哪几行、跑了哪些测试，按顺序串起来，就是一条执行轨迹，英文叫 Trace。 | Which files did it read? What did it change? Which tests did it run? Put those events in order and you’ve got a trace. |
| l19 | 回到那份模拟的排序补丁。假设助手只跑了第一条样例，过了。咱们再测 B、A、B，就没过。你会先改哪儿？ | Remember our simulated patch that sorted the tags? Suppose the agent tried only the first example. It passed. Our B, A, B test failed. What would you change first? |
| l20 | 可以试着让助手在提交前，自己找个能推翻当前写法的例子。只改这一处，再让新旧两版各跑几遍。没测过，咱们就不知道这招管不管用。 | We could ask the agent to find a counterexample to its own fix before submitting it. Change just that instruction. Run both versions several times. Until we test it, we don’t know if it helps. |

### s6 明天从哪儿开始（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l21 | 要给自己的项目做评测，先翻几条真实的失败记录，去掉隐私信息。每条写一句，用户想要什么，实际又发生了什么。 | To build your first eval, pull a few real failures and remove private data. For each one, write down what the user wanted and what actually happened. |
| l22 | 把相似的错归到一起。挑一类值得先修的，做成能重跑的题。再把要求反过来出一道，看看助手会不会多做一步。 | Group similar mistakes. Pick one worth fixing and turn it into a task you can run again. Then change what the user asks for and see if the agent does too much. |
| l23 | 比如，用户明确要求排序，它就该排。用户只要求去重、保留原顺序，它就不能排。把这两题放进回归测试，再留几道新题，上线前才打开。 | If the user asks for sorted tags, sort them. If they ask to remove duplicates and preserve order, don’t sort. Run both tests on every change. Save some fresh tasks for release day. |
| l24 | 下次有人跟你说，这批题，每道都试了三次，每道都至少过了一次。你就问一句，谁来替用户挑出能用的那份？ | Next time someone says, “We gave it three tries on each task, and it got every one right at least once,” ask them this. Who picks a working patch for the user? |
