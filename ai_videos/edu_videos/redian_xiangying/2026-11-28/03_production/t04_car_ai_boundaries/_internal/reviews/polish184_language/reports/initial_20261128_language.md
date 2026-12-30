# 双语短字幕语言专项初审（冻结初版）

结论：**FAIL**。43项必改分句问题（中文17句，英文26句）；完成中文30/30句、110/110 cue及英文30/30句、87/87 cue审读。英文当前多次在固定长度处硬切；中文数字显示无语义转换错误，但若干孤立短引导语影响连读。

审稿人：`/root/hotspot_language184`（Codex独立上下文，本人审读）。只读取指定的四份材料，未读取作者解释、内容证据、视觉意图、其他评分。没有修改活动caption文件。本报告、问题JSON及完整分组JSON为本轮新增冻结产物，不覆盖旧审查。

**未听音频**：未做发音、节奏或实际同步实听；未做ASR。start/end仅视为原句精确边界内的估计，本审查只评价文字顺序和分句自然度。合并建议需要重新分配cue时间，不能据本报告称同步通过。

| 语言 | naturalness | logical_flow | no_ai_tone | 必改 | 结论 |
|---|---:|---:|---:|---:|---|
| 中文 | 2 | 2 | 3 | 17 | FAIL |
| 英文 | 1 | 1 | 2 | 26 | FAIL |

三项各0–3，每维>=2且必改=0才pass。本轮不重写已经审定的旁白：每个建议spoken列表按顺序拼回，均与对应voice原文逐字相同（中文不加分隔，英文加一个空格）。短字幕可一条两行；不要同时堆相邻组。较长单句保留为一条，优先保护姓名、数量、价格范围和完整语法短语。

## 冻结输入 SHA256

- `voice_zh.md`: `b6a8e8a8a21a1d28622b7652848d3782f0d3bf81c632aa6f623dae0a4b1ba6db`
- `voice_en.md`: `1181a38d6dbdeb2d978d41b52c5733b70baed74898eda9650a3f882a5c99eaf4`
- `captions_zh.json`: `270647805e7fd8a1c773aace7be5d899161424078fd5878d19f94d2b27e014b0`
- `captions_en.json`: `a31f696c867a881fab0cc83fefa08017ea07395fec4f55b98a1e913d6358f36a`

## 逐句先复述后对照的覆盖记录

下表“复述”是本人先用白话说出的句意，再对照当前字幕检查；中文与英文分别覆盖，不假设两语逐字互译。OK表示本轮没有必须修改的字幕分组问题，不代表内容证据或同步已核验。

| 原句 | 中文白话复述 | 中文对照 | English own-word paraphrase | English comparison |
|---|---|---|---|---|
| l01 | 某日某地，靳玉志发布星驰辅助驾驶品牌。 | 必改：“在广州，”独立短卡，且品牌释义与“星驰。”被切断，品牌名单独仅两字；保留日期地点一组，发布动作及品牌名一组。 | Jin Yuzhi introduced Xingchi in Guangzhou on the stated date. | 必改：Yinwang / CEO职衔拆开，a new / assisted-driving brand也拆开。 |
| l02 | 先预告深蓝两款AI激光版，次日在车展补细节。 | OK：自然分句，名称/数量完整。 | Two Deepal AI LiDAR editions were previewed, with details the next day. | 必改：Deepal’s / S07所属车型名拆开，the / next day冠词与时间短语拆开。 |
| l03 | 两车限时起价14.99万，进入部分家用车买家的考虑范围。 | 必改：“这个价位，”孤立短主题卡；与后面的判断合成一条自然分句。 | Both promotional starting prices are 149,900 yuan, relevant to some family buyers. | OK: complete clauses; names and quantities intact. |
| l04 | 名字已经多，买车人要问增加了什么选择。 | 必改：“不过，”单独一张；与完整转折句合并。 | Ask what the additional brand name changes for car shoppers. | 必改：does / this助动词问句拆开，family / car?复合名词拆开且car孤词。 |
| l05 | 官方把星驰定位为辅助驾驶。 | OK：自然分句，名称/数量完整。 | Yinwang calls Xingchi assisted driving. | OK: complete clauses; names and quantities intact. |
| l06 | ADS的未来方向是自动驾驶，不能据此说现在已能自动驾驶。 | 必改：“另一个品牌，”与“华为的ADS，”连续两个悬空同位短片；合成完整定位句。 | Future ADS intent does not classify current cars as automated-driving vehicles. | 必改：in / future.介词短语拆开且future孤词；第二句主语车与其分类判断拆开。 |
| l07 | 共享技术资源不等于车辆实际功能体验相同。 | 必改：“官方说，”及“但这不意味着，”单独悬空；分别合入报道内容与否定判断。 | Shared resources can coexist with different features and experiences. | 必改：computing / resources名词短语拆开；后半句主语与will differ谓语拆开。 |
| l08 | 本次指定两款AI激光版，并非全部旧车。 | 必改：“这次首搭，”单独悬空；与紧接的车型定义合并，车型全名完整保留。 | The announcement concerns two editions, with no blanket old-car upgrade promise. | OK: complete clauses; names and quantities intact. |
| l09 | 十月已介绍泊车能力，所以并非这次才有辅助功能。 | 必改：“而且，”与“辅助能力，”单独短卡；分别合入后面的完整判断。 | Some parking functions were described in October, so assistance is not entirely new. | 必改：parking / features名词短语拆开；appeared / overnight把短副词单独一张。 |
| l10 | 房楠说交车可用部分辅助；制作方未路测。 | 必改：“房楠说，”单独短卡；与采访日期场合合并成有意义的报道引导。 | Fang Nan claims urban and parking assistance at delivery; these cars were not road-tested here. | 必改：Fang / Nan姓名拆开；assistance were / available把系词与表语拆开。 |
| l11 | 正式星驰软件计划等2027年服务开通再推送。 | OK：自然分句，名称/数量完整。 | Formal Xingchi software is planned for the 2027 service launch. | 必改：planned for / the service’s launch把介词留在上张，移到完整介词短语开头。 |
| l12 | 现有功能与未来升级分开看，日期和新增项仍不明。 | 必改：“所以，”独立，且“眼下能用和将来升级，／要分开看。”拆得过碎；两句各成一条。 | Separate current functions from future upgrades, whose date and additions are unclear. | 必改：are / separate.系词与孤立单词表语拆开。 |
| l13 | L07 AI激光版限时价14.99至15.99万。 | OK：自然分句，名称/数量完整。 | L07 promotional prices span 149,900–159,900 yuan. | 必改：ranges / from价格谓语搭配拆开；全句适合一条两行，范围完整显示。 |
| l14 | S07对应版限时价14.99至16.99万。 | OK：自然分句，名称/数量完整。 | S07 promotional prices span 149,900–169,900 yuan. | 必改：149,900 to / 169,900价格范围拆开。 |
| l15 | 房楠说已售AI激光版在2027年可免费远程升级且免订阅费。 | 必改：“房楠还说，”单独短卡；与时间条件合成报道引导。 | Fang describes a free wireless 2027 upgrade without subscription fees for already-sold editions. | 必改：would get / the ... upgrade把领取升级的动作宾语割开；升级完整主句一条，方式及费用限定一条。 |
| l16 | 同次采访也说以后收费，应一起看。 | 必改：采访场合、说话人、收费内容连切三张，随后“这半句话，／也得一起听。”再切；合成两句。 | The same interview also mentions later subscription charges. | 必改：subscription / charges固定名词短语拆开。 |
| l17 | 免费资格和未来收费细则未全，不等于先前免订阅者将来一定付钱。 | OK：自然分句，名称/数量完整。 | Cutoff, customers, services and timing remain unclear; free-access promises are not automatically revoked. | 必改：or / when.并列结构拆开，when孤词；承诺免费的人群与付费判断应完整连读。 |
| l18 | 更早在2025年2月10日，比亚迪发布天神之眼布局。 | OK：自然分句，名称/数量完整。 | BYD announced its earlier rollout on February 10, 2025. | 必改：much / earlier程度副词短语拆开。 |
| l19 | 首批21款，覆盖7万级到20万级。 | OK：自然分句，名称/数量完整。 | The initial 21 models span roughly 70,000 into the 200,000-yuan range. | 必改：twenty-one / models数量与名词拆开，the / two-hundred-thousand-yuan range冠词及价格范围拆开。 |
| l20 | 星驰首搭发布前，家用车价位已有辅助驾驶布局。 | OK：自然分句，名称/数量完整。 | Family-car-price assisted-driving announcements predate Xingchi. | 必改：announcing / assisted-driving products动作宾语拆开；before / Xingchi’s launch介词短语拆开。 |
| l21 | 比亚迪同名体系仍有600/300/100版本功能差异。 | OK：自然分句，名称/数量完整。 | BYD’s three numbered versions do not have identical functions. | OK: complete clauses; names and quantities intact. |
| l22 | 发布时间和车型范围不同，价格不能证明能力或技术高低。 | OK：自然分句，名称/数量完整。 | Different dates and products make price coverage insufficient to rank capabilities. | 必改：and / products.并列名词拆开且products孤词；neither whether / capabilities match从句悬空。 |
| l23 | 回到本次：星驰定位辅助，两车限时起价约15万。 | 必改：“说回这次发布：”独立引导卡；合入星驰定位判断。 | This launch establishes Xingchi’s role and two relevant editions. | 必改：assisted-driving / role修饰语与名词拆开；relevant / to family buyers搭配拆开。 |
| l24 | 查新增功能时要分清现在与2027年计划。 | 必改：“要把现在提供的辅助，／和2027年的升级计划分开核对。”把字句等待后半句才落地；把比较对象与动作放同条。 | Separate currently available functions from the 2027 plan to judge novelty. | 必改：available / features修饰语与名词拆开。 |
| l25 | 选车按具体车型版本比较，标签相同不代表能力相同。 | 必改：“真到选车时，”单独短引导；合入后面的选车建议。 | Compare exact editions and functions rather than only the shared category. | 必改：and / its features.并列宾语拆开并留尾巴短卡。 |
| l26 | 升级费用看个人适用权益，未公开条件不能代填。 | OK：自然分句，名称/数量完整。 | Upgrade costs depend on eligibility, and company conditions remain needed. | 必改：those / conditions.指示词与孤立名词拆开。 |
| l27 | 新名字不足以证明当下增加功能。 | 必改：“新名字本身，”短主题卡；与对该主题的完整判断合并。 | A new name alone proves no new functions today. | 必改：you’ve / gained助动词与实义动词拆开。 |
| l28 | 品牌发布与首批两款车公布是已知。 | OK：自然分句，名称/数量完整。 | The launch identifies role and first versions; it does not establish best value or strongest technology. | 必改：which / two versions关系词与数量名词短语拆开；the / best deal冠词与名词拆开。 |
| l29 | 2027年超过10款是预测，还没交付。 | 必改：“官方预计，”及“这是预期，”单独短引导；分别与预测内容及保留条件合并。 | More than ten 2027 models is a forecast, not completed deliveries. | 必改：more than ten new / Xingchi-equipped models数量、修饰语和被计数车型拆开。 |
| l30 | 后续看升级日期和内容、以及新车实际上市。 | 必改：“接下来就看，”单独引导；合入紧随的升级观察项。 | Watch actual update timing, additions and delivery of announced cars. | 必改：what it / adds从句主语与谓语拆开。 |

## 数字、名称与符号对照

中文已逐项对照：2026年11月26日、27日、2027年、2025年2月10日、S07/L07、14.99万元起、14.99万到15.99万元、14.99万到16.99万元、21款、7万级到20万级、600/300/100版本、15万元左右、超过10款，均保留原义。范围中的前一“万”及末尾“元”可共同作用于两个端点，当前写法无歧义。600/300/100在上下文是版本编号，不是车型数量；不应改成数量表达。姓名、品牌现有拼写未发现字幕相对旁白的文字偏差，但英文Fang / Nan分卡必须修。英文保留当前原文数字/年份形式；本轮不做发音判断。

## 直接可用的重分组

- `initial_20261128_replacement_groups.json`：两语每个受影响lXX的完整spoken/display字符串列表及原cue IDs。按整句替换分组，不能只替换一张而漏掉旧cue。
- `initial_20261128_issues.json`：43项必改问题、准确cue IDs、原文、替换分组、覆盖、评分与SHA。

所有英文受影响句：l01, l02, l04, l06, l07, l09, l10, l11, l12, l13, l14, l15, l16, l17, l18, l19, l20, l22, l23, l24, l25, l26, l27, l28, l29, l30。其余英文l03/l05/l08/l21本轮无必改。

所有中文受影响句：l01, l03, l04, l06, l07, l08, l09, l10, l12, l15, l16, l23, l24, l25, l27, l29, l30。其余中文句本轮无必改。

修后需由同一独立审稿上下文对新冻结字幕再审；本报告不自动给尚未生成的新字幕放行。
