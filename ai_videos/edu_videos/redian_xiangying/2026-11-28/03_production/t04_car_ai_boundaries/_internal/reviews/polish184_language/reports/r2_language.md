# 双语短字幕语言专项复核 R2

**PASS，必改0。** 双语各30/30句已逐句复述并对照；中文84/84 cue、英文79/79 cue全部覆盖。初审43项问题（中文17句、英文26句）全部关闭。

审稿人：`/root/hotspot_language184`，沿用初审的Codex独立上下文，本人复核。读取范围限于新冻结`materials_r2`的两语voice/captions、bindings和本人上一轮语言审查记录；未读取其他职责材料、解释或评分。未修改活动字幕或旧报告。

本结论仅放行**语言与字幕语义分组**。**未听音频，未做ASR，未评价实际同步**；不能据此宣称发音、语速、声画对应已通过。最终字号、两行排版是否实际容纳、画面遮挡和屏幕可读性交给视觉review。文字自然的长句允许单条两行，但需在最终渲染中验证。

| 语言 | naturalness | logical_flow | no_ai_tone | 必改 | 结论 |
|---|---:|---:|---:|---:|---|
| 中文 | 3 | 3 | 3 | 0 | PASS |
| 英文 | 2 | 3 | 2 | 0 | PASS |

规则：各维0–3，每维>=2且必改=0。英文仍有报道式引导和限定较多的句子，但不影响理解；本轮的字幕边界已移到可自然衔接的语义组，不再有姓名、冠词、价格范围或孤词的机械截断。

## 冻结绑定与保真核验

`bindings.json`内4个输入散列均与实际文件相符。双语voice SHA与初审相同；两语每句全部spoken按原顺序拼回均逐字等于voice。43项完整spoken/display分组均精确采用初审建议；唯一性、30句顺序及84/79条数量已核对。

- `voice_zh.md`: `b6a8e8a8a21a1d28622b7652848d3782f0d3bf81c632aa6f623dae0a4b1ba6db`
- `voice_en.md`: `1181a38d6dbdeb2d978d41b52c5733b70baed74898eda9650a3f882a5c99eaf4`
- `captions_zh.json`: `f80f639812fa4c6954857fc24db5e9c4801e4a0b11fb705ea5e6ea61e99a29de`
- `captions_en.json`: `add66ff87c9d44c7ed33c8b1fd577fdddd93735f8a937fcf46d24cb0621ad405`
- `bindings.json`: `3c2c20843a342855e94186fd2196c86289e696e2eb8ea02a04d7c6517c3fc820`

## 全句复述与对照覆盖

以下每行覆盖两语对应原句的所有cue。中文和英文各自按本语原意复述，不假定两语逐字互译；本表的pass不涉及事实证据或同步。

| 原句 | 中文白话复述与复核 | English own-word restatement and recheck |
|---|---|---|
| l01 | 靳玉志在指定日期地点发布星驰辅助驾驶品牌。 **PASS**：日期地点一组；完整发布动作带出星驰，品牌名不再孤立。 | The date and location frame Jin Yuzhi’s introduction of Xingchi. **PASS**: Yinwang CEO Jin Yuzhi is intact; introduction and brand description no longer break noun phrases. |
| l02 | 两款AI激光版先预告，次日在车展补细节。 **PASS**：车型主题、版本回答和次日补充按自然停顿衔接。 | Two editions were previewed and later explained at the show. **PASS**: Deepal’s S07/L07 names and “the next day” are intact; the venue phrase follows a complete short clause. |
| l03 | 两车限时起价14.99万，部分家用车买家会考虑。 **PASS**：限时起价完整；“这个价位”与判断合在一起。 | The promotional starting price can matter to family buyers. **PASS**: Starting price and offer condition form one clause; buyer consequence follows naturally. |
| l04 | 买车人应问新增了什么选择。 **PASS**：转折词已合句；买车人视角与疑问顺接。 | Ask what choice the additional name creates. **PASS**: The question’s auxiliary and subject remain together; “family car” is intact. |
| l05 | 官方把星驰定位为辅助驾驶。 **PASS**：官方定位引导后接完整辅助驾驶判断。 | Xingchi is described as assisted driving. **PASS**: One complete positioning sentence. |
| l06 | ADS未来方向不等于今天的车已能自动驾驶。 **PASS**：品牌同位语与未来定位成一完整句，发展方向的限定清楚。 | Future ADS intent does not classify today’s cars as automated-driving vehicles. **PASS**: “in future” stays with its sentence; current cars and their classification stay in a complete sentence. |
| l07 | 共享资源不等于功能体验相同。 **PASS**：报道引导和内容合句；共享不等于同体验完整落地。 | Shared resources need not yield equal features or experiences. **PASS**: “computing resources” and the features/experiences predicate remain intact. |
| l08 | 本次只指两款指定版，并非全部旧车。 **PASS**：首搭引导和两款车型全名同条；旧车范围另作限制。 | Two editions are covered without a general old-car upgrade promise. **PASS**: Two complete sentences distinguish scope from absence of a blanket promise. |
| l09 | 十月已有泊车功能介绍，辅助能力并非此次才有。 **PASS**：而且已合句，既有泊车能力与并非首次的判断连贯。 | Some parking functions had already been described in October. **PASS**: “parking features” and “appeared overnight” stay intact in their respective sentences. |
| l10 | 房楠说交付可用辅助，制作方没做路测。 **PASS**：采访时间与房楠说同组；厂家说法及未路测声明各自清楚。 | Fang reports assistance at delivery, without road-testing by this production. **PASS**: Fang Nan is intact in the interview lead; assistance and availability form a complete reported clause. |
| l11 | 正式软件计划在2027年服务开通时推送。 **PASS**：软件主题、服务开通条件、推送动作按中文自然停顿相接。 | Formal software is planned for the 2027 service launch. **PASS**: The complete planning predicate precedes a complete “for the service’s launch” phrase; no dangling preposition. |
| l12 | 现有和未来分开，升级日期和新增功能尚不明。 **PASS**：现有与未来分开看；未公布日期与功能的判断完整。 | Current functions and future upgrades differ; exact additions remain unclear. **PASS**: “are separate” is no longer split; uncertainty is a separate complete sentence. |
| l13 | L07限时价14.99至15.99万。 **PASS**：L07版本名不拆，14.99万到15.99万元范围同条。 | L07’s offer spans 149,900–159,900 yuan. **PASS**: The edition, offer, and 149,900–159,900 range remain one complete sentence. |
| l14 | S07对应版限时价14.99至16.99万。 **PASS**：S07版本名不拆，14.99万到16.99万元范围同条；限时限定明确。 | S07’s offer spans 149,900–169,900 yuan for a limited time. **PASS**: The edition lead, entire 149,900–169,900 range, and limited-time qualifier are readable groups. |
| l15 | 房楠承诺已售版可免费远程升级并免订阅费。 **PASS**：报道引导与时间条件合组，免费升级和免订阅费顺接。 | Already-sold editions are described as getting a free wireless upgrade without subscription fees. **PASS**: Already-sold editions getting the 2027 upgrade form a complete main clause; method and free/no-fee modifiers follow together. |
| l16 | 同次采访也说未来会收费，需要一并听。 **PASS**：同次采访说以后收费成一句，“这半句话”与提醒合句。 | The same interview mentions charges later. **PASS**: “subscription charges” stays intact within the reported claim. |
| l17 | 细则未全，不代表承诺免订阅者一定要付钱。 **PASS**：免费资格、收费对象/项目/时机、细则未全按并列提问展开；后半句否定推论仍完整可接。 | Unknown fee details do not themselves revoke promised free access. **PASS**: Each list item is intact; “or when” is no longer a lone-word tail; free-access buyers and later payment stay together. |
| l18 | 2025年2月10日比亚迪已有较早发布。 **PASS**：回看引导、日期、比亚迪发布按自然停顿连接。 | BYD’s rollout was announced earlier in February 2025. **PASS**: “much earlier” stays together with the date phrase. |
| l19 | 首批21款，覆盖7万级到20万级。 **PASS**：21款与车型同组；7万级到20万级完整保留。 | Twenty-one models span the stated approximate price bands. **PASS**: “twenty-one models” and each price endpoint/range stay intact. |
| l20 | 家用车价位的辅助驾驶布局早于星驰首搭。 **PASS**：首搭之前的条件接已有布局，顺序清楚。 | Family-price assisted-driving announcements already existed. **PASS**: Announcing products forms a complete clause; “before Xingchi’s launch” stays together. |
| l21 | 比亚迪同名体系下也有不同版本和功能。 **PASS**：600/300/100同条，作为版本号；同名不等功能顺接。 | Numbered BYD versions do not have identical features. **PASS**: Numbered versions are separate complete list items; the shared-name qualification is a complete sentence. |
| l22 | 价格覆盖不足以比较能力或技术。 **PASS**：两场发布差异接价格不能说明能力/技术的两个判断。 | Price coverage cannot rank capabilities or technology across unlike launches. **PASS**: The dates/products coordination is intact; neither/nor clauses each retain their subject and predicate. |
| l23 | 本次明确星驰定位及两车约15万的限时起价。 **PASS**：回到本次的引导已合入定位；15万元左右及限时限定清楚。 | The launch establishes Xingchi’s role and first editions. **PASS**: “assisted-driving role” and “relevant to family buyers” are intact; editions are a complete coordinated item. |
| l24 | 判断新增功能要区分当前和2027年计划。 **PASS**：把字句的两个比较对象与核对动作同条，不再悬空。 | Separate current features from the 2027 plan to assess what is new. **PASS**: “available features” is intact; the comparison to the 2027 plan follows a complete short instruction. |
| l25 | 具体车款和版本才是比较依据。 **PASS**：选车引导与建议合句；标签不能证明相同能力的判断可顺读。 | Compare exact editions and their features. **PASS**: The condition precedes a complete instruction; “edition and its features” stays together. |
| l26 | 升级费用看适用权益，不能代填未公布条件。 **PASS**：费用取决于权益；未公布条件不能代填，两个判断清楚。 | Costs depend on eligibility and still-unpublished conditions. **PASS**: “those conditions” stays in the complete publishing sentence. |
| l27 | 换名字不能证明当下新增功能。 **PASS**：换名疑问、承认疑问、名字不足以证明功能，三段递进自然。 | A new name proves no added functions today. **PASS**: “you’ve gained” stays together as a complete reported clause after the proof lead. |
| l28 | 已经确认品牌发布、首批两车公布。 **PASS**：确认引导接品牌发布、首批两车公布；范围明确。 | Role and versions are known, but strongest technology and best value are not established. **PASS**: “which two versions” is intact; the best-deal/technology comparison has complete noun phrases. |
| l29 | 2027年超过10款是预计而非已交付。 **PASS**：预计与超过10款/2027年同组；预期与尚未交付同句。 | More than ten 2027 models is a forecast, not completed deliveries. **PASS**: “more than ten new Xingchi-equipped models” stays intact; forecast status is a complete sentence. |
| l30 | 后续看升级时间、内容和新车实际上市。 **PASS**：接下来就看已接升级观察项，再接新车上市项。 | Watch update arrival, additions, and announced cars reaching buyers. **PASS**: “what it adds” is a complete list item; upgrade arrival and cars reaching buyers are also complete items. |

## 原必改项闭合

中文17句：l01, l03, l04, l06, l07, l08, l09, l10, l12, l15, l16, l23, l24, l25, l27, l29, l30；英文26句：l01, l02, l04, l06, l07, l09, l10, l11, l12, l13, l14, l15, l16, l17, l18, l19, l20, l22, l23, l24, l25, l26, l27, l28, l29, l30。全部已逐句比较当前cue与初审完整分组，43/43关闭。详细旧issue ID与新cue ID绑定见`r2_language_record.json`的`closed_original_issues`。

中文数字再次核对：日期、2027年、S07/L07、14.99万元起、14.99万到15.99万元、14.99万到16.99万元、21款、7万级到20万级、600/300/100版本、15万元左右、超过10款均与本句旁白等义。编号仍作为版本号，价格范围和数量未跨cue被拆。英文Fang Nan、twenty-one models、完整价格范围及more than ten new Xingchi-equipped models均保持在同组。

姓名、版本名、数量和完整否定/限定保持清楚；“预计/尚未交付”“现有/将来升级”“免费权益/未明收费细则”可顺着字幕理解。没有新增必须修改的语言或分组问题。

报告绑定本次五个冻结文件SHA；若文字或分组再次变更，应对变更范围重新复核。
