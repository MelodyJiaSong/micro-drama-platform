---
worker_id: /root/spoken190
stage: text-review
role: validator
level: spoken-naturalness
work_unit_id: t04_car_ai_boundaries_three_review190_r1
status: complete
blockers: [ZH20, EN06, EN22]
confidence: high
---

# 独立二审：口语自然度

审查结论：**failed，三处局部必改**。大部分中英文旁白已经自然，不需要整篇重写。必改的是一处中文名词堆叠、两处英文书面硬译。此结论只针对文本口语自然度，不涉及选题、视觉、事实核验或音频表现；未听音频。

本人：`/root/spoken190`，Codex 独立上下文。只读派发的两份讲稿，未读他人报告、作者解释或旧审意见。没有调用外部服务，没有改源稿，没有写 follow-up。

材料 SHA-256：

| 材料 | SHA-256 |
|---|---|
| script.zh.md | 445f545cfebea2a14e04cd56b43f2205b5229c8dfdda91be258837e35d1f32ea |
| script.en.md | 16a186d8a48daeb3069202a859ee39019abaf6b3b61813cc7de4d9c120656c98 |

实际覆盖：中文 l01–l30，30/30；英文 l01–l30，30/30。按每个编号条目内部的所有句子检查，未跳过日期、价格、品牌名、限定语或结尾。

## 必改：最小直接替换

| 编号 | 原句证据与问题 | 直接替换 |
|---|---|---|
| ZH20 / 中文 l20 | “普通家用车价位的辅助驾驶布局就已经有了。”把价位、品类、功能、布局四层名词挤在一起，像行业简报。普通朋友会直接说谁早就公布过什么。 | 星驰公布首搭车型之前，就已经有厂商公布过普通家用车价位的辅助驾驶车型。 |
| EN06 / 英文 l06 | “That doesn't make today's ADS-equipped cars automated-driving vehicles.”用重复的分类名称解释分类名称，尤其结尾 automated-driving vehicles，听起来像术语硬译。 | ADS is meant to focus on automated driving in the future. That doesn't mean today's ADS-equipped cars can already drive themselves. |
| EN22 / 英文 l22 | “Price coverage alone tells us neither whether capabilities match nor whose technology is stronger.”抽象名词加 neither whether / nor whose 的书面结构，听一遍需要倒回去找比较对象。 | These announcements were made at different times and cover different cars. Comparing their price ranges won't tell us whether they can do the same things, or which has better technology. |

以上替换保留原有判断范围：早于星驰的公布；未来方向不能当成当前能力；不能由价格范围推断能力相当或技术优劣。没有改任何价格、范围或收费限定语。

## 建议：不阻断通过

| 位置 | 原因 | 可直接替换的选项 |
|---|---|---|
| 中文 l01 | 全日期加地点、公司、职务、人名、品牌，开场信息较密；属于新闻旁白可接受范围。这里只调整停顿，日期不删。 | 二〇二六年十一月二十六日，广州。引望首席执行官靳玉志在这里发布了新的辅助驾驶品牌，星驰。 |
| 中文 l13–l14 | 两次完整价格区间听起来长，但两车型上限不同，不能缩成“大约十五万”。保留数字，只调整第二句的入口更像接话。 | l14：S零七的AI激光版呢，是十四万九千九百到十六万九千九百元。两款车说的都是限时权益价。 |
| 中文 l17 | 必要问题一次列得多，再接否定限定，负荷偏大；意思仍能理解，不判必改。 | 免费升级覆盖哪天之前买的车？以后向谁收费、收什么、什么时候收？这些细则还没出全。但这不等于，前面承诺免订阅费的那些车主，以后就一定要交钱。 |
| 英文 l11 | formal Xingchi software rollout 偏公司公告用语，意思仍清楚。 | The official Xingchi software is planned to reach the cars when the service launches in twenty twenty-seven. |
| 英文 l15 | “wirelessly, free, without subscription fees”三个补充成分相连，略像翻译后的语序。 | Fang said AI LiDAR editions already sold would get the twenty twenty-seven upgrade over the air, at no cost and with no subscription fees. |
| 英文 l23 | “at prices relevant to family buyers”可懂但抽象，少了前文直接谈价格的口吻。 | Here, what's confirmed is Xingchi's assisted-driving role and its first two editions, both starting at around one hundred and fifty thousand yuan under limited-time offers. |
| 英文 l29 | “That's a forecast, not deliveries.”压缩成名词对照，略像标题，但短、清楚，不判必改。 | That's what the company expects; those cars haven't been delivered yet. |

建议项是编辑偏好，不能把未采纳建议当作必改未清零。英文 l23 的建议沿用中文对应句已有的“限时”“起价”“十五万元左右”，没有以约数替换 l13–l14 的完整区间。

## 值得保留

中文 l04 的买车人疑问、l12 的“眼下能用和将来升级”、l16 的“这半句话，也得一起听”、l25 的“都叫辅助驾驶，不代表都能做同样的事”，都像有人在把事讲明白。没有必要为了“更口语”硬加语气词或段子。

英文 l04、l08、l12、l16、l24–l27 都能顺着听下去。l17 的免费承诺限定很必要，不能为了短句把“不能据此判定将来收费”删掉。

中文 l30 和英文 l30 虽然都列三个后续观察点，但三个点都对应本题尚未落地的具体事项；不是“让我们拭目以待”式模板结尾，保留即可。l13–l14 的数字也不应粗略化：149,900–159,900 与 149,900–169,900 必须分别保留。

## 逐条覆盖

“朋友口吻起点”是先独立想出的说法方向，用来检验原句是否像人讲话，不是要求逐条替换。`保留`表示本轮未发现口语硬伤；`建议`不阻断；`必改`见上表。每个条目中的全部句子均已检查。

| 行 | 中文朋友口吻起点 | 中文判定 | 英文朋友口吻起点 | 英文判定 |
|---|---|---|---|---|
| l01 | 那天广州发布了一个新品牌，叫星驰。 | 建议 | A new assisted-driving brand was introduced in Guangzhou that day. | 保留 |
| l02 | 当晚先说了两款车，第二天再讲细节。 | 保留 | Two Deepal editions were previewed, with details the next day. | 保留 |
| l03 | 两款限时都从这个价起，家用买家会看。 | 保留 | Both start at this price under limited-time offers. | 保留 |
| l04 | 名字这么多，对买车的人到底多了什么？ | 保留 | What extra choice does this give a family-car buyer? | 保留 |
| l05 | 先看官方说它是干什么的。 | 保留 | The company calls this assisted driving. | 保留 |
| l06 | ADS说的是以后的方向，不能当成现在就能。 | 保留 | That's the future aim; today's cars can't be assumed to drive themselves. | 必改 |
| l07 | 资源会共享，但上车体验不一定相同。 | 保留 | They share resources, but the resulting features will differ. | 保留 |
| l08 | 说的是这两个版本，别当成老车全都有。 | 保留 | These two editions are covered, with no blanket older-car promise. | 保留 |
| l09 | 十月就介绍过泊车，不是现在突然全冒出来。 | 保留 | Some parking features were described back in October. | 保留 |
| l10 | 他说交付就能用；我们自己没测。 | 保留 | Fang said these features were available at delivery; we haven't tested them. | 保留 |
| l11 | 正式软件得等明年服务开通再推。 | 保留 | The software is planned to reach cars when the service launches. | 建议 |
| l12 | 现在能用的和以后升级的得分开。 | 保留 | Separate what's already available from what's planned. | 保留 |
| l13 | L零七这个版本，限时价从多少到多少。 | 建议 | Here's the exact limited-time range for the L07 edition. | 保留 |
| l14 | S零七的上限不同，两组都是限时价。 | 建议 | The S07 has a different upper price, also limited-time. | 保留 |
| l15 | 他还说已卖出的这些车明年免费升级、免订阅。 | 保留 | Those already sold would get the upgrade free, with no subscription fees. | 建议 |
| l16 | 同一次采访说了以后收费，这句也得听。 | 保留 | He also mentioned later subscription charges in that interview. | 保留 |
| l17 | 免费覆盖谁、以后怎么收还不全，别先替车主下结论。 | 建议 | We don't know all the conditions; don't assume promised-free buyers must pay. | 保留 |
| l18 | 往前看，去年二月比亚迪已经发过。 | 保留 | BYD made its announcement much earlier. | 保留 |
| l19 | 首批二十一款，价位从七万级到二十万级。 | 保留 | Twenty-one initial models covered roughly this price range. | 保留 |
| l20 | 星驰之前，已经有厂商公布普通价位的辅助车型。 | 必改 | Manufacturers had already announced assistance at family-car prices. | 保留 |
| l21 | 同一个名字也有不同版本，功能不一样。 | 保留 | Three named versions don't all have the same features. | 保留 |
| l22 | 时间车型不一样，光看价格比不出能力和技术。 | 保留 | Price ranges won't tell you if they do the same things or which is better. | 必改 |
| l23 | 回到这两款，限时起价都在十五万左右。 | 保留 | Back to these two family-car editions and Xingchi's role. | 建议 |
| l24 | 要看新增什么，就分开核对现在和明年的。 | 保留 | Keep today's features separate from the future plan. | 保留 |
| l25 | 真选车要看具体版，名字一样不等于功能一样。 | 保留 | Compare the actual edition and features, not just the label. | 保留 |
| l26 | 你花不花钱看权益，没公布的不能替它猜。 | 保留 | Upgrade costs depend on eligibility; the conditions still need publication. | 保留 |
| l27 | 是不是只是换名？名字确实证明不了加功能。 | 保留 | Could it just be a new name? The name alone doesn't prove new features. | 保留 |
| l28 | 目前确认的就是品牌和两款首搭。 | 保留 | We know the brand and first versions; this doesn't settle value or technology. | 保留 |
| l29 | 明年十多款是预计，不是车已经交了。 | 保留 | Those models are expected; they haven't been delivered yet. | 建议 |
| l30 | 接着看何时升级、加什么、哪些新车真上市。 | 保留 | Watch when the upgrade comes, what it adds, and which cars arrive. | 保留 |

复核要求：只需沿本链核对上述三项必改及实际改动条目的相邻衔接。新材料需重新取 SHA；本报告不能替改变后的讲稿自动盖章。
